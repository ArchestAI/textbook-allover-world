#!/usr/bin/env python3
"""One Earth — SQLite backup, rotation and verification for the accounts database.

A standalone, dependency-free companion to oneearth_server.py (Python 3.9+,
standard library only — it does not import that module, or anything else
from the repository, so it keeps working wherever it is copied). It is
meant to run outside the container that writes the database, typically as a
host cron job against the bind-mounted file, so it never assumes a git
checkout or viz/ sit next to it.

    python3 server/backup_db.py --db PATH --dir DIR [--keep-days 60] [--keep-min 14] [--keep-monthly-days 400]
    python3 server/backup_db.py --verify FILE        # FILE is a .db.gz produced here, or a plain .db

A backup never copies the file with shutil: PATH may be open, mid-write, in
WAL mode, in another process, at the moment cron fires. sqlite3.Connection's
online backup API takes a consistent snapshot at the page level while a
writer keeps going, which a plain file copy cannot promise — a copy could
land mid-transaction, or mid-checkpoint, and simply be broken. The copy is
integrity-checked, switched out of WAL journal mode so the archived file
needs no -wal/-shm sidecars to be read back on its own, gzipped, and only
then moved into place under its final name — a reader, or a rerun, never
sees a half-written file, and every temporary file this run made is gone by
the time it exits, whether it succeeded or not.

Rotation (prune()) keeps the newest few backups outright, everything within
a short daily window, and one long-lived checkpoint — the earliest backup —
per calendar month, and deletes the rest. --verify re-opens a backup (or any
plain .db) on its own, so a snapshot can be proven to restore before the day
it is actually needed to.
"""
import argparse
import gzip
import os
import re
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STAMP_FMT = "%Y%m%dT%H%M%SZ"
BACKUP_SUFFIX = ".db.gz"


def utcnow():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def stamp_str(dt):
    """Render an aware UTC datetime as the stamp used in backup filenames."""
    return dt.strftime(STAMP_FMT)


def parse_stamp(s):
    return datetime.strptime(s, STAMP_FMT).replace(tzinfo=timezone.utc)


def stem_of(db_path):
    """The archive stem for a database path: its filename with a trailing .db removed."""
    name = Path(db_path).name
    return name[:-3] if name.endswith(".db") else Path(db_path).stem


# ---------------------------------------------------------------------------
# making a backup
# ---------------------------------------------------------------------------
def _backup_via_api(src_path, dst_path):
    """A consistent, page-level copy — safe against a concurrent writer, unlike shutil.copy."""
    src = sqlite3.connect(str(src_path), timeout=30)
    try:
        dst = sqlite3.connect(str(dst_path), timeout=30)
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()


def _require_ok_integrity(conn):
    rows = conn.execute("PRAGMA integrity_check").fetchall()
    if len(rows) != 1 or rows[0][0] != "ok":
        detail = "; ".join(str(r[0]) for r in rows) if rows else "no result"
        raise ValueError("integrity check failed: %s" % detail)


def _finalize_copy(dst_path):
    """Check the copy, drop its WAL flag so it stands alone, and count the users table."""
    conn = sqlite3.connect(str(dst_path), timeout=30)
    try:
        _require_ok_integrity(conn)
        # the copied pages carry the source's WAL header flag even though no
        # -wal file came with them; switching journal mode rewrites it so a
        # later reader does not go looking for a sidecar that will never exist.
        # The pragma reports back the mode it actually landed on — WAL-to-other
        # needs an exclusive lock, so confirm it, rather than silently
        # archiving a copy that still claims to be WAL.
        mode = conn.execute("PRAGMA journal_mode = DELETE").fetchone()
        if mode is None or str(mode[0]).lower() != "delete":
            raise ValueError("could not switch the copy off WAL journal mode: %s" % (mode[0] if mode else "no result"))
        try:
            users = conn.execute("SELECT count(*) FROM users").fetchone()[0]
        except sqlite3.OperationalError as e:
            if "no such table" not in str(e):
                raise
            users = None
        conn.commit()
        return users
    finally:
        conn.close()


def _gzip_file(src_path, tmp_gz_path, final_path):
    with open(str(tmp_gz_path), "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as gz:
            with open(str(src_path), "rb") as f:
                while True:
                    chunk = f.read(1024 * 1024)
                    if not chunk:
                        break
                    gz.write(chunk)
        raw.flush()
        os.fsync(raw.fileno())
    os.replace(str(tmp_gz_path), str(final_path))


def make_backup(db_path, out_dir, now=None):
    """Back up db_path into out_dir as a verified, gzip-compressed snapshot.

    Returns (path, users): path is the finished <stem>-<stamp>.db.gz, and
    users is the row count of its users table (None if that table does not
    exist — tolerated so this tool works against any sqlite file, not only
    ones that already have that table).
    """
    src_path = Path(db_path)
    if not src_path.is_file():
        raise FileNotFoundError("no such database: %s" % src_path)

    out = Path(out_dir)
    if not out.exists():
        out.mkdir(parents=True, exist_ok=True)
        out.chmod(0o700)

    stamp = stamp_str(now if now is not None else utcnow())
    stem = stem_of(src_path)
    tmp_db = out / (".%s-%s.db.tmp" % (stem, stamp))
    tmp_gz = out / (".%s-%s.db.gz.tmp" % (stem, stamp))
    final_gz = out / ("%s-%s%s" % (stem, stamp, BACKUP_SUFFIX))

    try:
        _backup_via_api(src_path, tmp_db)
        users = _finalize_copy(tmp_db)
        _gzip_file(tmp_db, tmp_gz, final_gz)
        final_gz.chmod(0o600)
    finally:
        # whatever went wrong, and however far this run got, no dot-file outlives it —
        # including -wal/-shm, which opening tmp_db as a connection can leave behind
        # even after PRAGMA journal_mode = DELETE, since that switch only guarantees
        # the *database*'s header stops claiming WAL, not that every sidecar the
        # connection created while it still did is gone the moment it closes
        for p in (tmp_db, Path(str(tmp_db) + "-wal"), Path(str(tmp_db) + "-shm"), tmp_gz):
            try:
                p.unlink()
            except FileNotFoundError:
                pass
    return final_gz, users


# ---------------------------------------------------------------------------
# rotation
# ---------------------------------------------------------------------------
def _candidate_files(dir_path, stem):
    """(path, stamp) for every <stem>-<stamp>.db.gz in dir_path whose stamp parses.
    Anything else — another stem, a different suffix, a stamp that does not
    parse — is not this function's business and is left exactly alone."""
    pattern = re.compile(r"^%s-(\d{8}T\d{6}Z)\.db\.gz$" % re.escape(stem))
    out = []
    for p in Path(dir_path).iterdir():
        if not p.is_file():
            continue
        m = pattern.match(p.name)
        if not m:
            continue
        try:
            stamp = parse_stamp(m.group(1))
        except ValueError:
            continue
        out.append((p, stamp))
    return out


def prune(dir_path, stem, now, keep_days, keep_min, keep_monthly_days):
    """Delete rotated-out backups for stem in dir_path; return (kept, pruned) as lists of Path.

    A backup survives if any of: it is among the keep_min newest; it is
    younger than keep_days; or it is the earliest backup of its calendar
    month and younger than keep_monthly_days (one long-lived checkpoint per
    month). Everything else is deleted.
    """
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    candidates = _candidate_files(dir_path, stem)
    candidates.sort(key=lambda pair: pair[1], reverse=True)  # newest first

    earliest_by_month = {}
    for p, stamp in candidates:
        key = (stamp.year, stamp.month)
        if key not in earliest_by_month or stamp < earliest_by_month[key][1]:
            earliest_by_month[key] = (p, stamp)
    monthly_first = set(p for p, _ in earliest_by_month.values())

    kept, pruned = [], []
    for index, (p, stamp) in enumerate(candidates):
        age_days = (now - stamp).days
        survives = (
            index < keep_min
            or age_days < keep_days
            or (p in monthly_first and age_days < keep_monthly_days)
        )
        if survives:
            kept.append(p)
        else:
            p.unlink()
            pruned.append(p)
    return kept, pruned


# ---------------------------------------------------------------------------
# verification
# ---------------------------------------------------------------------------
def _quote_ident(name):
    return '"' + name.replace('"', '""') + '"'


def verify(path):
    """Integrity-check path — gunzipping first if it ends in .gz — and return
    [(table, rowcount), ...] for every user table, alphabetically. Raises on
    any problem; a gunzipped temp file, if one was made, is always removed."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError("no such file: %s" % path)

    tmp_name = None
    target = path
    try:
        if path.suffix == ".gz":
            fd, tmp_name = tempfile.mkstemp(suffix=".db", prefix=".backup-verify-")
            with os.fdopen(fd, "wb") as out_f, gzip.open(str(path), "rb") as in_f:
                while True:
                    chunk = in_f.read(1024 * 1024)
                    if not chunk:
                        break
                    out_f.write(chunk)
            target = Path(tmp_name)

        conn = sqlite3.connect(str(target), timeout=30)
        try:
            _require_ok_integrity(conn)
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
            return [(t[0], conn.execute("SELECT COUNT(*) FROM %s" % _quote_ident(t[0])).fetchone()[0])
                    for t in tables]
        finally:
            conn.close()
    finally:
        if tmp_name is not None:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass


# ---------------------------------------------------------------------------
# command line
# ---------------------------------------------------------------------------
def cmd_backup(args):
    run_now = utcnow()
    try:
        path, users = make_backup(args.db, args.dir, now=run_now)
        kept, pruned = prune(Path(args.dir), stem_of(args.db), run_now,
                             args.keep_days, args.keep_min, args.keep_monthly_days)
    except Exception as e:
        sys.stderr.write("%s error: %s\n" % (iso(utcnow()), e))
        return 1
    size = path.stat().st_size
    print("%s ok %s %d users=%s kept=%d pruned=%d" % (
        iso(run_now), path.name, size, users if users is not None else "?", len(kept), len(pruned)))
    return 0


def cmd_verify(file_arg):
    try:
        tables = verify(file_arg)
    except Exception as e:
        sys.stderr.write("error: %s\n" % e)
        return 1
    print("ok %s" % file_arg)
    for table, count in tables:
        print("  %s %d" % (table, count))
    return 0


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--db", help="path to the source sqlite database")
    ap.add_argument("--dir", help="directory to write backups into (created, mode 0700, if missing)")
    ap.add_argument("--keep-days", type=int, default=60,
                    help="keep every backup younger than this many days (default 60)")
    ap.add_argument("--keep-min", type=int, default=14,
                    help="always keep at least this many of the newest backups (default 14)")
    ap.add_argument("--keep-monthly-days", type=int, default=400,
                    help="keep one checkpoint — the earliest backup — of each calendar month up to "
                         "this many days old (default 400)")
    ap.add_argument("--verify", metavar="FILE",
                    help="verify FILE (a .db.gz this tool produced, or a plain .db) instead of making a backup")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.verify:
        return cmd_verify(args.verify)
    if not args.db or not args.dir:
        sys.stderr.write("%s error: --db and --dir are required (or use --verify FILE)\n" % iso(utcnow()))
        return 1
    return cmd_backup(args)


if __name__ == "__main__":
    sys.exit(main())
