import contextlib
import gzip
import io
import re
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import backup_db as app


SCHEMA = """
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL
);
"""

LINE_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z ok \S+ \d+ users=\S+ kept=\d+ pruned=\d+$"
)


class MakeBackupTests(unittest.TestCase):
    def test_snapshot_is_consistent_and_self_contained(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "oneearth.db"
            out_dir = Path(td) / "backups"

            conn = sqlite3.connect(str(db_path))
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript(SCHEMA)
            conn.execute("INSERT INTO users (email) VALUES ('a@example.org')")
            conn.execute("INSERT INTO users (email) VALUES ('b@example.org')")
            conn.commit()

            # a second connection, an insert left uncommitted: the backup API
            # (unlike a plain file copy) must see only the two committed rows
            writer = sqlite3.connect(str(db_path), timeout=30)
            writer.execute("INSERT INTO users (email) VALUES ('c@example.org')")

            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = app.main(["--db", str(db_path), "--dir", str(out_dir)])
            self.assertEqual(code, 0)

            writer.rollback()
            writer.close()
            conn.close()

            line = stdout.getvalue().strip()
            self.assertRegex(line, LINE_RE)
            parts = line.split()

            gz_files = list(out_dir.glob("oneearth-*.db.gz"))
            self.assertEqual(len(gz_files), 1)
            gz_path = gz_files[0]

            self.assertEqual(parts[1], "ok")
            self.assertEqual(parts[2], gz_path.name)
            self.assertEqual(int(parts[3]), gz_path.stat().st_size)
            self.assertEqual(parts[4], "users=2")
            self.assertEqual(parts[5], "kept=1")
            self.assertEqual(parts[6], "pruned=0")

            self.assertEqual(gz_path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(out_dir.stat().st_mode & 0o777, 0o700)

            restored = Path(td) / "restored.db"
            with gzip.open(str(gz_path), "rb") as src, open(str(restored), "wb") as dst:
                dst.write(src.read())
            rconn = sqlite3.connect(str(restored))
            try:
                self.assertEqual(rconn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 2)
                self.assertEqual(rconn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                mode = rconn.execute("PRAGMA journal_mode").fetchone()[0]
                self.assertNotEqual(str(mode).lower(), "wal")
            finally:
                rconn.close()

            leftover = [p.name for p in out_dir.iterdir() if p.name.startswith(".")]
            self.assertEqual(leftover, [])

    def test_missing_users_table_reports_unknown(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "other.db"
            out_dir = Path(td) / "backups"
            conn = sqlite3.connect(str(db_path))
            conn.execute("CREATE TABLE widgets (id INTEGER PRIMARY KEY)")
            conn.commit()
            conn.close()

            path, users = app.make_backup(str(db_path), str(out_dir))
            self.assertIsNone(users)
            self.assertTrue(path.name.startswith("other-"))


class PruneTests(unittest.TestCase):
    @staticmethod
    def touch(dir_path, name):
        (Path(dir_path) / name).write_bytes(b"")

    @staticmethod
    def backup_name(stem, dt):
        return "%s-%s.db.gz" % (stem, app.stamp_str(dt))

    def test_pruning_rules(self):
        now = datetime(2026, 9, 1, tzinfo=timezone.utc)
        # kept: newest two (keep_min), everything under 30 days (keep_days),
        # and the earliest backup of each older month while under 400 days
        # (keep_monthly_days) — including the one at 380 days, explicitly
        # older than keep_days yet still inside the monthly window.
        ages_kept = [0, 5, 10, 40, 70, 100, 200, 380]
        # pruned: 65 is mid-month but not that month's earliest (70 is);
        # 420 is a monthly-first but older than keep_monthly_days.
        ages_pruned = [65, 420]

        with tempfile.TemporaryDirectory() as td:
            paths = {}
            for age in ages_kept + ages_pruned:
                stamp = now - timedelta(days=age)
                name = self.backup_name("acct", stamp)
                self.touch(td, name)
                paths[age] = Path(td) / name

            unparsable = ["acct-notastamp.db.gz", "acct-99999999T999999Z.db.gz"]
            for name in unparsable:
                self.touch(td, name)

            kept, pruned = app.prune(td, "acct", now, keep_days=30, keep_min=2, keep_monthly_days=400)

            self.assertEqual(set(p.name for p in kept), set(paths[a].name for a in ages_kept))
            self.assertEqual(set(p.name for p in pruned), set(paths[a].name for a in ages_pruned))
            self.assertEqual(len(kept), 8)
            self.assertEqual(len(pruned), 2)

            for age in ages_kept:
                self.assertTrue(paths[age].exists(), "age %d should survive" % age)
            for age in ages_pruned:
                self.assertFalse(paths[age].exists(), "age %d should be pruned" % age)
            for name in unparsable:
                self.assertTrue((Path(td) / name).exists(), "%s should be untouched" % name)

    def test_keep_min_survives_zero_keep_days(self):
        now = datetime(2026, 9, 1, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as td:
            ages = [0, 1, 2, 10, 50]
            paths = {}
            for age in ages:
                stamp = now - timedelta(days=age)
                name = self.backup_name("solo", stamp)
                self.touch(td, name)
                paths[age] = Path(td) / name

            kept, pruned = app.prune(td, "solo", now, keep_days=0, keep_min=3, keep_monthly_days=0)

            self.assertEqual(set(p.name for p in kept), set(paths[a].name for a in (0, 1, 2)))
            self.assertEqual(set(p.name for p in pruned), set(paths[a].name for a in (10, 50)))
            self.assertEqual(len(kept), 3)
            self.assertEqual(len(pruned), 2)


class VerifyTests(unittest.TestCase):
    def test_verify_ok_then_corrupted(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "oneearth.db"
            out_dir = Path(td) / "backups"
            conn = sqlite3.connect(str(db_path))
            conn.executescript(SCHEMA)
            conn.execute("INSERT INTO users (email) VALUES ('a@example.org')")
            conn.commit()
            conn.close()

            gz_path, users = app.make_backup(str(db_path), str(out_dir))
            self.assertEqual(users, 1)

            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = app.main(["--verify", str(gz_path)])
            self.assertEqual(code, 0)
            out = stdout.getvalue()
            self.assertTrue(out.startswith("ok %s" % gz_path))
            self.assertIn("users 1", out)

            corrupt = Path(td) / "corrupt.db.gz"
            corrupt.write_bytes(gz_path.read_bytes()[:20])  # truncated mid-stream

            stdout2, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout2), contextlib.redirect_stderr(stderr):
                code2 = app.main(["--verify", str(corrupt)])
            self.assertEqual(code2, 1)
            self.assertIn("error:", stderr.getvalue())

    def test_verify_plain_db_needs_no_gunzip(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "plain.db"
            conn = sqlite3.connect(str(db_path))
            conn.executescript(SCHEMA)
            conn.execute("INSERT INTO users (email) VALUES ('a@example.org')")
            conn.execute("INSERT INTO users (email) VALUES ('b@example.org')")
            conn.commit()
            conn.close()

            tables = app.verify(str(db_path))
            self.assertEqual(tables, [("users", 2)])


class FailureTests(unittest.TestCase):
    def test_missing_source_exits_1_and_leaves_nothing_behind(self):
        with tempfile.TemporaryDirectory() as td:
            missing_db = Path(td) / "nope.db"
            out_dir = Path(td) / "backups"   # deliberately not created

            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = app.main(["--db", str(missing_db), "--dir", str(out_dir)])

            self.assertEqual(code, 1)
            self.assertIn("error:", stderr.getvalue())
            self.assertEqual(stdout.getvalue(), "")
            # the source check happens before the directory is ever touched
            self.assertFalse(out_dir.exists())

    def test_missing_db_flag_exits_1(self):
        with tempfile.TemporaryDirectory() as td:
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = app.main(["--dir", td])
            self.assertEqual(code, 1)
            self.assertIn("error:", stderr.getvalue())
            self.assertEqual(list(Path(td).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
