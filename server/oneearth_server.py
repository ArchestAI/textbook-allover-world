#!/usr/bin/env python3
"""One Earth — accounts, roles, supporter downloads, and the published hide list.

A single-file, dependency-free backend (Python 3.9+, standard library only)
that sits behind the site's nginx. nginx keeps serving the static pages in
viz/; it proxies /api/ and /hidden.js here. For local work the server also
serves viz/ itself.

    python3 server/oneearth_server.py serve                 # http://127.0.0.1:8788
    python3 server/oneearth_server.py create-admin you@example.org
    python3 server/oneearth_server.py set-role someone@example.org donor
    python3 server/oneearth_server.py list-users
    python3 server/oneearth_server.py build-bundles         # pre-build the download zips

Roles
    member  — anyone who signs up; a profile, nothing more
    donor   — granted by a signed Stripe webhook after an account-linked
              donation (an administrator can still grant it manually);
              may download the material bundles (dataset, mined layers,
              site data — never textbook scans, PDFs or full text, which
              are not in the repository and remain their publishers')
    admin   — everything donors can do, plus user management and
              publishing the hide list directly from the admin bar

Environment
    ONE_EARTH_DB              sqlite file (default server/oneearth.db)
    ONE_EARTH_BUNDLE_DIR      where zips are cached (default server/bundles)
    ONE_EARTH_SECURE_COOKIES  1 when served over https (sets the Secure flag)
    ONE_EARTH_SIGNUP          "off" to close self-service sign-up
    ONE_EARTH_TRUST_PROXY     1 to read the client IP from X-Forwarded-For
    ONE_EARTH_STRIPE_WEBHOOK_SECRET  Stripe endpoint secret (whsec_...)
    ONE_EARTH_STRIPE_ONE_TIME_LINK   one-time Payment Link (public URL)
    ONE_EARTH_STRIPE_MONTHLY_LINK    monthly Payment Link (public URL)

Security notes
    · passwords: PBKDF2-HMAC-SHA256, 600 000 rounds, per-user 16-byte salt
    · sessions: 32-byte random token in an HttpOnly, SameSite=Lax cookie;
      only its SHA-256 is stored; 30-day expiry, renewed on use
    · CSRF: every state-changing request must carry the X-One-Earth header
      (browsers never add custom headers cross-site without CORS consent)
      and, when an Origin header is present, it must match the Host
    · login: 10 failures per e-mail or per address in 15 minutes, then wait
"""
import argparse
import getpass
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import zipfile
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlencode, urlsplit

ROOT = Path(__file__).resolve().parent.parent
VIZ = ROOT / "viz"
DB_PATH = Path(os.environ.get("ONE_EARTH_DB", str(ROOT / "server" / "oneearth.db")))
BUNDLE_DIR = Path(os.environ.get("ONE_EARTH_BUNDLE_DIR", str(ROOT / "server" / "bundles")))
SECURE_COOKIES = os.environ.get("ONE_EARTH_SECURE_COOKIES", "") in ("1", "true", "yes")
SIGNUP_OPEN = os.environ.get("ONE_EARTH_SIGNUP", "open").lower() != "off"
TRUST_PROXY = os.environ.get("ONE_EARTH_TRUST_PROXY", "") in ("1", "true", "yes")
STRIPE_WEBHOOK_SECRET = os.environ.get("ONE_EARTH_STRIPE_WEBHOOK_SECRET", "").strip()
STRIPE_LINKS = {
    "once": os.environ.get(
        "ONE_EARTH_STRIPE_ONE_TIME_LINK",
        "https://donate.stripe.com/3cIdRa5s9gE068x2A16kg08",
    ).strip(),
    "monthly": os.environ.get(
        "ONE_EARTH_STRIPE_MONTHLY_LINK",
        "https://donate.stripe.com/bJe8wQcUBfzWbsR6Qh6kg09",
    ).strip(),
}

ROLES = ("member", "donor", "admin")
SESSION_DAYS = 30
COOKIE = "oe_session"
MAX_BODY = 256 * 1024
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# ---------------------------------------------------------------------------
# The downloadable material. Two guards keep textbook scans, PDFs, page caches
# and full texts out even when they sit on disk (data/sources/ holds them
# locally; they are gitignored): only files git tracks are eligible when the
# checkout is a repository, and in every case only these data suffixes.
# ---------------------------------------------------------------------------
TEXT_SUFFIXES = {".json", ".md", ".csv", ".yaml", ".yml"}
SKIP_DIRS = {"raw", "work", "__pycache__", ".git", "drafts"}
BUNDLES = {
    "one-earth-dataset": {
        "title": "The dataset",
        "note": "Every per-country extraction as verified, the alignment-key registry, "
                "the schema and theme vocabulary, and the source manifests (citations "
                "only — no textbook text). CC BY 4.0; quotations remain their publishers'.",
        "include": ["data/extracted", "data/countries.json", "data/global-events.json",
                    "data/sources", "data/eval", "schema", "LICENSE-DATA.md",
                    "docs/RIGHTS.md", "docs/METHODOLOGY.md", "docs/sources.md"],
    },
    "one-earth-mined": {
        "title": "The mined layers",
        "note": "Figures, places and stance registries derived from the corpus — "
                "the analysis behind the values, figures and atlas pages.",
        "include": ["data/mined/figures.json", "data/mined/places.json",
                    "data/mined/stance", "docs/MINING.md"],
    },
    "one-earth-site-data": {
        "title": "The site's data",
        "note": "data.json exactly as the pages load it, plus the translation "
                "overlays for Chinese, Japanese, French and Spanish.",
        "include": ["viz/data.json", "viz/i18n/zh.json", "viz/i18n/ja.json",
                    "viz/i18n/fr.json", "viz/i18n/es.json", "LICENSE-DATA.md"],
    },
}
BUNDLE_README = """One Earth — material bundle: {title}

{note}

What is here is the project's own work: extracted records, registries,
translations and documentation. It is licensed CC BY 4.0 (see LICENSE-DATA.md).
Short textbook quotations inside the records remain the copyright of their
publishers and are reproduced under the quotation right with full citation —
keep the citations attached if you redistribute.

Textbook scans, PDFs and full texts are deliberately not included and are not
distributed by the project in any form.

Built {built} from the repository state at that moment.
"""


def now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


# ---------------------------------------------------------------------------
# database
# ---------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL DEFAULT '',
  pw_hash BLOB NOT NULL,
  salt BLOB NOT NULL,
  role TEXT NOT NULL DEFAULT 'member',
  created TEXT NOT NULL,
  last_login TEXT,
  donor_since TEXT,
  donor_note TEXT NOT NULL DEFAULT '',
  thanks_kind TEXT NOT NULL DEFAULT 'name',
  thanks_note TEXT NOT NULL DEFAULT '',
  thanks_set TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created TEXT NOT NULL,
  expires TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
CREATE TABLE IF NOT EXISTS hidden (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  body TEXT NOT NULL,
  updated TEXT NOT NULL,
  updated_by TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS downloads (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL,
  bundle TEXT NOT NULL,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS support_checkout_refs (
  reference TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK (kind IN ('once', 'monthly')),
  created TEXT NOT NULL,
  completed TEXT,
  stripe_session_id TEXT
);
CREATE INDEX IF NOT EXISTS support_checkout_refs_user ON support_checkout_refs(user_id);
CREATE TABLE IF NOT EXISTS stripe_events (
  event_id TEXT PRIMARY KEY,
  event_type TEXT NOT NULL,
  received TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS support_payments (
  event_id TEXT PRIMARY KEY REFERENCES stripe_events(event_id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  reference TEXT NOT NULL REFERENCES support_checkout_refs(reference),
  kind TEXT NOT NULL,
  stripe_session_id TEXT NOT NULL,
  amount_total INTEGER,
  currency TEXT,
  paid_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS support_payments_user ON support_payments(user_id);
"""
# columns added after a table first shipped: CREATE TABLE IF NOT EXISTS leaves an
# existing table alone, so each one is added to a live database when missing
MIGRATIONS = (
    ("users", "thanks_kind", "TEXT NOT NULL DEFAULT 'name'"),
    ("users", "thanks_note", "TEXT NOT NULL DEFAULT ''"),
    ("users", "thanks_set", "TEXT"),
)
THANKS_KINDS = ("name", "classroom", "organization", "anonymous")


@contextmanager
def db():
    """One connection per request: committed on success, rolled back on error, always closed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)
        for table, column, decl in MIGRATIONS:
            have = [r[1] for r in conn.execute("PRAGMA table_info(%s)" % table)]
            if column not in have:
                conn.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table, column, decl))


PBKDF2_ROUNDS = 600000   # OWASP's 2023 figure for PBKDF2-HMAC-SHA256


def hash_password(password, salt):
    # PBKDF2 rather than scrypt: available in every CPython build, whatever OpenSSL it links
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ROUNDS, dklen=32)


def check_password(password, salt, pw_hash):
    return hmac.compare_digest(hash_password(password, salt), pw_hash)


def public_user(row):
    if row is None:
        return None
    return {
        "id": row["id"], "email": row["email"], "name": row["name"], "role": row["role"],
        "created": row["created"], "donor_since": row["donor_since"],
        "thanks_kind": row["thanks_kind"], "thanks_note": row["thanks_note"], "thanks_set": row["thanks_set"],
    }


def create_user(conn, email, name, password, role="member"):
    salt = secrets.token_bytes(16)
    conn.execute(
        "INSERT INTO users (email, name, pw_hash, salt, role, created, donor_since) VALUES (?,?,?,?,?,?,?)",
        (email, name, hash_password(password, salt), salt, role, iso(now()),
         iso(now()) if role == "donor" else None),
    )
    return conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()


# ---------------------------------------------------------------------------
# the acknowledgments page: each supporter decides how — or whether — to appear
# ---------------------------------------------------------------------------
def set_thanks(conn, user_id, body):
    """Store how a supporter wants to be thanked; returns an error message, or None."""
    kind = str(body.get("kind") or "").strip().lower()
    if kind not in THANKS_KINDS:
        return "choose how you would like to appear"
    note = " ".join(str(body.get("note") or "").split())[:200]
    name = str(body.get("name") or "").strip()[:80]
    if not name:
        row = conn.execute("SELECT name FROM users WHERE id = ?", (user_id,)).fetchone()
        name = (row["name"] if row else "") or ""
    if kind != "anonymous" and not name:
        return "give the name to thank you by — or choose Anonymous"
    conn.execute(
        "UPDATE users SET thanks_kind = ?, thanks_note = ?, thanks_set = ?, name = ? WHERE id = ?",
        (kind, note, iso(now()), name, user_id),
    )
    return None


def supporters_payload(conn):
    """Confirmed supporters who chose how to appear — never anyone who has not
    said so, and never an e-mail or an id — plus how many stay unnamed."""
    rows = conn.execute(
        "SELECT name, thanks_kind, thanks_note, thanks_set, donor_since FROM users "
        "WHERE role = 'donor' OR id IN (SELECT user_id FROM support_payments) "
        "ORDER BY COALESCE(donor_since, created), id"
    ).fetchall()
    listed, unnamed = [], 0
    for r in rows:
        if r["thanks_set"] and r["thanks_kind"] != "anonymous" and r["name"]:
            listed.append({"name": r["name"], "kind": r["thanks_kind"], "note": r["thanks_note"],
                           "since": (r["donor_since"] or "")[:10]})
        else:
            unnamed += 1
    return {"supporters": listed, "anonymous": unnamed, "count": len(rows)}


# ---------------------------------------------------------------------------
# Stripe support: signed, single-use references connect a hosted Payment Link
# checkout to the account that started it. No Stripe secret API key is needed;
# the endpoint secret verifies the raw webhook body before any role changes.
# ---------------------------------------------------------------------------
STRIPE_TOLERANCE_SECONDS = 5 * 60


def stripe_signature_ok(raw, header, secret, at=None):
    """Verify Stripe's t=...,v1=... signature without a third-party SDK."""
    if not raw or not header or not secret:
        return False
    fields = {}
    for item in header.split(","):
        if "=" not in item:
            continue
        key, value = item.strip().split("=", 1)
        fields.setdefault(key, []).append(value)
    try:
        timestamp = int(fields.get("t", [""])[0])
    except (TypeError, ValueError):
        return False
    current = int(time.time() if at is None else at)
    if abs(current - timestamp) > STRIPE_TOLERANCE_SECONDS:
        return False
    expected = hmac.new(
        secret.encode("utf-8"), str(timestamp).encode("ascii") + b"." + raw, hashlib.sha256
    ).hexdigest()
    return any(hmac.compare_digest(expected, signature) for signature in fields.get("v1", []))


def apply_stripe_event(conn, event):
    """Idempotently turn a paid, account-bound Checkout Session into support."""
    event_id = str(event.get("id") or "")
    event_type = str(event.get("type") or "")
    if not event_id or not event_type:
        raise ValueError("Stripe event is missing an id or type")
    if conn.execute("SELECT 1 FROM stripe_events WHERE event_id = ?", (event_id,)).fetchone():
        return {"received": True, "duplicate": True}
    conn.execute(
        "INSERT INTO stripe_events (event_id, event_type, received) VALUES (?,?,?)",
        (event_id, event_type, iso(now())),
    )

    supported = ("checkout.session.completed", "checkout.session.async_payment_succeeded")
    if event_type not in supported:
        return {"received": True, "ignored": True}
    session = (event.get("data") or {}).get("object") or {}
    if not isinstance(session, dict):
        raise ValueError("Stripe event has no Checkout Session")
    # A completed event may precede a delayed payment. Its later
    # async_payment_succeeded event will carry payment_status=paid.
    if str(session.get("payment_status") or "") != "paid":
        return {"received": True, "awaiting_payment": True}

    reference = str(session.get("client_reference_id") or "")
    ref = conn.execute(
        "SELECT * FROM support_checkout_refs WHERE reference = ?", (reference,)
    ).fetchone()
    if ref is None:
        return {"received": True, "unmatched": True}
    if ref["completed"]:
        return {"received": True, "duplicate": True}
    expected_mode = "subscription" if ref["kind"] == "monthly" else "payment"
    if session.get("mode") != expected_mode:
        return {"received": True, "mode_mismatch": True}

    session_id = str(session.get("id") or "")
    if not session_id:
        raise ValueError("Stripe Checkout Session is missing an id")
    paid_at = iso(now())
    conn.execute(
        "UPDATE support_checkout_refs SET completed = ?, stripe_session_id = ? WHERE reference = ?",
        (paid_at, session_id, reference),
    )
    conn.execute(
        "INSERT INTO support_payments "
        "(event_id, user_id, reference, kind, stripe_session_id, amount_total, currency, paid_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (event_id, ref["user_id"], reference, ref["kind"], session_id,
         session.get("amount_total"), str(session.get("currency") or "").lower() or None, paid_at),
    )
    note = "Stripe %s · %s" % ("monthly" if ref["kind"] == "monthly" else "one-time", session_id)
    conn.execute(
        "UPDATE users SET "
        "role = CASE WHEN role = 'member' THEN 'donor' ELSE role END, "
        "donor_since = COALESCE(donor_since, ?), "
        "donor_note = CASE WHEN donor_note = '' THEN ? ELSE donor_note END "
        "WHERE id = ?",
        (paid_at, note[:500], ref["user_id"]),
    )
    return {"received": True, "supporter": True}


# ---------------------------------------------------------------------------
# login throttling (in memory; resets on restart, which is fine)
# ---------------------------------------------------------------------------
_attempts = {}
_attempts_lock = threading.Lock()
ATTEMPT_LIMIT, ATTEMPT_WINDOW = 10, 15 * 60


def throttled(*keys):
    cutoff = time.time() - ATTEMPT_WINDOW
    with _attempts_lock:
        for k in keys:
            recent = [t for t in _attempts.get(k, []) if t > cutoff]
            _attempts[k] = recent
            if len(recent) >= ATTEMPT_LIMIT:
                return True
    return False


def note_failure(*keys):
    t = time.time()
    with _attempts_lock:
        for k in keys:
            _attempts.setdefault(k, []).append(t)
        if len(_attempts) > 5000:   # forget addresses and e-mails whose window has passed
            cutoff = t - ATTEMPT_WINDOW
            for k in [k for k, v in _attempts.items() if not v or v[-1] < cutoff]:
                del _attempts[k]


def clear_failures(*keys):
    with _attempts_lock:
        for k in keys:
            _attempts.pop(k, None)


# ---------------------------------------------------------------------------
# bundles
# ---------------------------------------------------------------------------
_bundle_lock = threading.Lock()
_tracked_cache = {"at": 0.0, "files": None}


def tracked_files():
    """The set of repository-relative paths git tracks, or None outside a checkout."""
    if time.time() - _tracked_cache["at"] < 60 and _tracked_cache["files"] is not None:
        return _tracked_cache["files"]
    try:
        import subprocess
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, timeout=30)
        if out.returncode != 0:
            return None
        files = set(x.decode("utf-8", "replace") for x in out.stdout.split(b"\0") if x)
    except Exception:
        return None
    _tracked_cache["at"], _tracked_cache["files"] = time.time(), files
    return files


def bundle_files(name):
    """Every file the bundle carries, as (archive name, path) — tracked, data-suffixed only."""
    tracked = tracked_files()
    out = []

    def eligible(f):
        rel = f.relative_to(ROOT).as_posix()
        if f.suffix.lower() not in TEXT_SUFFIXES:
            return False
        if any(part in SKIP_DIRS for part in f.relative_to(ROOT).parts):
            return False
        return tracked is None or rel in tracked

    for rel in BUNDLES[name]["include"]:
        p = ROOT / rel
        if p.is_file():
            if eligible(p):
                out.append((rel, p))
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and eligible(f):
                    out.append((f.relative_to(ROOT).as_posix(), f))
    return out


def bundle_stamp(files):
    h = hashlib.sha256()
    for rel, p in files:
        st = p.stat()
        h.update(("%s:%d:%d\n" % (rel, st.st_size, int(st.st_mtime))).encode())
    return h.hexdigest()[:16]


def bundle_path(name, build=True):
    """The cached zip for the current repository state, building it if asked."""
    files = bundle_files(name)
    if not files:
        return None
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    target = BUNDLE_DIR / ("%s-%s.zip" % (name, bundle_stamp(files)))
    if target.exists():
        return target
    if not build:
        return None
    with _bundle_lock:
        if target.exists():
            return target
        tmp = target.with_suffix(".part")
        with zipfile.ZipFile(str(tmp), "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            b = BUNDLES[name]
            z.writestr("%s/README.txt" % name, BUNDLE_README.format(title=b["title"], note=b["note"], built=iso(now())))
            for rel, p in files:
                z.write(str(p), "%s/%s" % (name, rel))
        os.replace(str(tmp), str(target))
        for old in BUNDLE_DIR.glob("%s-*.zip" % name):
            if old != target:
                try:
                    old.unlink()
                except OSError:
                    pass
    return target


def bundle_listing(build=False):
    out = []
    for name, b in BUNDLES.items():
        files = bundle_files(name)
        p = bundle_path(name, build=build)
        out.append({
            "name": name, "title": b["title"], "note": b["note"], "files": len(files),
            "size": p.stat().st_size if p else None,
            "built": iso(datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)) if p else None,
        })
    return out


# ---------------------------------------------------------------------------
# hidden list
# ---------------------------------------------------------------------------
def hidden_row(conn):
    return conn.execute("SELECT body, updated, updated_by FROM hidden WHERE id = 1").fetchone()


def validate_hidden(body):
    if not isinstance(body, dict):
        raise ValueError("expected an object")

    def strs(key):
        v = body.get(key, [])
        if not isinstance(v, list) or len(v) > 20000:
            raise ValueError("%s must be a list" % key)
        out = []
        for x in v:
            if not isinstance(x, str) or not x or len(x) > 200:
                raise ValueError("%s entries must be short strings" % key)
            if x not in out:
                out.append(x)
        return sorted(out)

    counts = body.get("counts") or {}
    if not isinstance(counts, dict):
        raise ValueError("counts must be an object")
    clean_counts = {}
    for k in ("events", "quotes", "threads"):
        v = counts.get(k, 0)
        if not isinstance(v, int) or v < 0 or v > 1000000:
            raise ValueError("counts.%s must be a non-negative integer" % k)
        clean_counts[k] = v
    return {"version": 1, "updated": iso(now()), "counts": clean_counts,
            "events": strs("events"), "threads": strs("threads")}


# ---------------------------------------------------------------------------
# the request handler
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "OneEarth/1"
    protocol_version = "HTTP/1.1"
    static_root = None  # set by serve()

    # -- plumbing ----------------------------------------------------------
    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (iso(now()), fmt % args))

    def client_ip(self):
        if TRUST_PROXY:
            fwd = self.headers.get("X-Forwarded-For", "")
            if fwd:
                return fwd.split(",")[0].strip()
        return self.client_address[0]

    def send_bytes(self, status, body, ctype, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, obj, status=HTTPStatus.OK, extra=None):
        headers = {"Cache-Control": "no-store"}
        headers.update(extra or {})
        self.send_bytes(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                        "application/json; charset=utf-8", headers)

    def fail(self, status, message):
        self.send_json({"error": message}, status)

    def read_body(self):
        """Consume the request body exactly once per request. Every POST/PUT drains
        it before dispatch — on a keep-alive connection an unread body would
        otherwise be parsed as the start of the next request line (route()
        forgets the cache between requests)."""
        if hasattr(self, "_body"):
            return self._body
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self._body = None
            raise ValueError("body too large")
        self._body = self.rfile.read(length) if length else b""
        return self._body

    def read_json(self):
        raw = self.read_body()
        if not raw:
            return {}
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        return data

    def cookies(self):
        out = {}
        for part in self.headers.get("Cookie", "").split(";"):
            if "=" in part:
                k, v = part.strip().split("=", 1)
                out[k] = v
        return out

    def set_session_cookie(self, token, clear=False):
        attrs = ["%s=%s" % (COOKIE, "" if clear else token), "Path=/", "HttpOnly", "SameSite=Lax",
                 "Max-Age=%d" % (0 if clear else SESSION_DAYS * 86400)]
        if SECURE_COOKIES:
            attrs.append("Secure")
        return {"Set-Cookie": "; ".join(attrs)}

    def current_user(self, conn):
        token = self.cookies().get(COOKIE)
        if not token:
            return None
        th = hashlib.sha256(token.encode()).hexdigest()
        row = conn.execute(
            "SELECT u.*, s.expires AS s_expires FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?",
            (th,)).fetchone()
        if row is None:
            return None
        if row["s_expires"] < iso(now()):
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (th,))
            return None
        # sliding renewal, at most once a day
        renew = iso(now() + timedelta(days=SESSION_DAYS))
        if row["s_expires"] < iso(now() + timedelta(days=SESSION_DAYS - 1)):
            conn.execute("UPDATE sessions SET expires = ? WHERE token_hash = ?", (renew, th))
        return row

    def start_session(self, conn, user_id):
        token = secrets.token_urlsafe(32)
        conn.execute("INSERT INTO sessions (token_hash, user_id, created, expires) VALUES (?,?,?,?)",
                     (hashlib.sha256(token.encode()).hexdigest(), user_id, iso(now()),
                      iso(now() + timedelta(days=SESSION_DAYS))))
        conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (iso(now()), user_id))
        return token

    def csrf_ok(self):
        if self.headers.get("X-One-Earth") is None:
            return False
        origin = self.headers.get("Origin")
        if origin:
            host = self.headers.get("Host", "")
            return urlsplit(origin).netloc.lower() == host.lower()
        return True

    # -- dispatch ----------------------------------------------------------
    def do_GET(self):
        self.route("GET")

    def do_HEAD(self):
        self.route("HEAD")

    def do_POST(self):
        self.route("POST")

    def do_PUT(self):
        self.route("PUT")

    def route(self, method):
        # One handler serves every request on a keep-alive connection, so the
        # cached body must not outlive the request that carried it: a second
        # POST would otherwise reuse the first one's body and leave its own
        # in the socket, to be parsed as the next request line (a 501).
        self.__dict__.pop("_body", None)
        path = urlsplit(self.path).path
        try:
            if method in ("POST", "PUT"):
                try:
                    self.read_body()
                except ValueError as e:
                    self.close_connection = True
                    return self.fail(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, str(e))
            if path.startswith("/api/"):
                # Stripe cannot send our browser CSRF header; this one exact
                # endpoint authenticates the raw request with Stripe's HMAC.
                is_stripe_webhook = path == "/api/stripe/webhook" and method == "POST"
                if method in ("POST", "PUT") and not is_stripe_webhook and not self.csrf_ok():
                    return self.fail(HTTPStatus.FORBIDDEN, "cross-site request refused")
                return self.api(method, path)
            if path == "/hidden.js" and method in ("GET", "HEAD"):
                return self.serve_hidden_js()
            if self.static_root and method in ("GET", "HEAD"):
                return self.serve_static(path)
            self.fail(HTTPStatus.NOT_FOUND, "not found")
        except ValueError as e:
            self.fail(HTTPStatus.BAD_REQUEST, str(e))
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # never leak a traceback to the client
            self.log_message("error on %s %s: %r", method, path, e)
            try:
                self.fail(HTTPStatus.INTERNAL_SERVER_ERROR, "server error")
            except Exception:
                pass

    def api(self, method, path):
        parts = path[len("/api/"):].strip("/").split("/")
        head = parts[0] if parts else ""
        with db() as conn:
            user = self.current_user(conn)
            if head == "stripe" and method == "POST" and parts[1:] == ["webhook"]:
                return self.stripe_webhook(conn)
            if head == "me" and method in ("GET", "HEAD"):
                return self.send_json(self.me_payload(user))
            if head == "signup" and method == "POST":
                return self.signup(conn)
            if head == "login" and method == "POST":
                return self.login(conn)
            if head == "logout" and method == "POST":
                return self.logout(conn)
            if head == "password" and method == "POST":
                return self.change_password(conn, user)
            if head == "name" and method == "POST":
                return self.change_name(conn, user)
            if head == "thanks" and method == "POST":
                return self.change_thanks(conn, user)
            if head == "supporters" and method in ("GET", "HEAD"):
                return self.send_json(supporters_payload(conn))
            if head == "support" and method == "POST" and parts[1:] == ["checkout"]:
                return self.support_checkout(conn, user)
            if head == "materials" and method in ("GET", "HEAD"):
                if len(parts) == 1:
                    return self.materials(user)
                return self.download(conn, user, parts[1])
            if head == "admin":
                if user is None or user["role"] != "admin":
                    return self.fail(HTTPStatus.FORBIDDEN, "administrators only")
                sub = parts[1] if len(parts) > 1 else ""
                if sub == "users" and method == "GET" and len(parts) == 2:
                    return self.admin_users(conn)
                if sub == "users" and method == "POST" and len(parts) == 3:
                    return self.admin_update_user(conn, user, parts[2])
                if sub == "hidden" and method == "GET":
                    return self.admin_hidden_get(conn)
                if sub == "hidden" and method == "PUT":
                    return self.admin_hidden_put(conn, user)
                if sub == "downloads" and method == "GET":
                    return self.admin_downloads(conn)
        self.fail(HTTPStatus.NOT_FOUND, "no such endpoint")

    # -- accounts ----------------------------------------------------------
    def me_payload(self, user):
        role = user["role"] if user is not None else None
        return {
            "user": public_user(user),
            "features": {
                "signup": SIGNUP_OPEN,
                "downloads": role in ("donor", "admin"),
                "admin": role == "admin",
            },
        }

    def signup(self, conn):
        if not SIGNUP_OPEN:
            return self.fail(HTTPStatus.FORBIDDEN, "sign-up is closed at the moment")
        body = self.read_json()
        email = str(body.get("email", "")).strip().lower()
        name = str(body.get("name", "")).strip()[:80]
        password = str(body.get("password", ""))
        if not EMAIL_RE.match(email) or len(email) > 200:
            return self.fail(HTTPStatus.BAD_REQUEST, "that does not look like an e-mail address")
        if len(password) < 8:
            return self.fail(HTTPStatus.BAD_REQUEST, "use a password of at least 8 characters")
        if throttled("signup:" + self.client_ip()):
            return self.fail(HTTPStatus.TOO_MANY_REQUESTS, "too many attempts — try again later")
        if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            note_failure("signup:" + self.client_ip())
            return self.fail(HTTPStatus.CONFLICT, "an account with that e-mail already exists — sign in instead")
        row = create_user(conn, email, name or email.split("@")[0], password)
        token = self.start_session(conn, row["id"])
        self.log_message("signup %s", email)
        return self.send_json(self.me_payload(row), HTTPStatus.CREATED, self.set_session_cookie(token))

    def login(self, conn):
        body = self.read_json()
        email = str(body.get("email", "")).strip().lower()
        password = str(body.get("password", ""))
        keys = ("login:" + self.client_ip(), "login:" + email)
        if throttled(*keys):
            return self.fail(HTTPStatus.TOO_MANY_REQUESTS, "too many attempts — wait fifteen minutes")
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is None or not check_password(password, row["salt"], row["pw_hash"]):
            note_failure(*keys)
            return self.fail(HTTPStatus.UNAUTHORIZED, "e-mail or password is not right")
        clear_failures(*keys)
        token = self.start_session(conn, row["id"])
        self.log_message("login %s", email)
        return self.send_json(self.me_payload(row), HTTPStatus.OK, self.set_session_cookie(token))

    def logout(self, conn):
        token = self.cookies().get(COOKIE)
        if token:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (hashlib.sha256(token.encode()).hexdigest(),))
        return self.send_json({"user": None}, HTTPStatus.OK, self.set_session_cookie("", clear=True))

    def change_password(self, conn, user):
        if user is None:
            return self.fail(HTTPStatus.UNAUTHORIZED, "sign in first")
        body = self.read_json()
        current, new = str(body.get("current", "")), str(body.get("new", ""))
        if not check_password(current, user["salt"], user["pw_hash"]):
            return self.fail(HTTPStatus.UNAUTHORIZED, "the current password is not right")
        if len(new) < 8:
            return self.fail(HTTPStatus.BAD_REQUEST, "use a password of at least 8 characters")
        salt = secrets.token_bytes(16)
        conn.execute("UPDATE users SET pw_hash = ?, salt = ? WHERE id = ?", (hash_password(new, salt), salt, user["id"]))
        # every other session ends; this one is re-issued
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
        token = self.start_session(conn, user["id"])
        return self.send_json({"ok": True}, HTTPStatus.OK, self.set_session_cookie(token))

    def change_name(self, conn, user):
        """The name the acknowledgments page thanks a supporter by — theirs to set."""
        if user is None:
            return self.fail(HTTPStatus.UNAUTHORIZED, "sign in first")
        name = str(self.read_json().get("name", "")).strip()[:80]
        if not name:
            return self.fail(HTTPStatus.BAD_REQUEST, "give a name — or write “Anonymous”")
        conn.execute("UPDATE users SET name = ? WHERE id = ?", (name, user["id"]))
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
        return self.send_json(self.me_payload(row))

    def change_thanks(self, conn, user):
        """How the acknowledgments page thanks a supporter — by name, as a classroom
        or an organization, with a line of their own, or not at all."""
        if user is None:
            return self.fail(HTTPStatus.UNAUTHORIZED, "sign in first")
        err = set_thanks(conn, user["id"], self.read_json())
        if err:
            return self.fail(HTTPStatus.BAD_REQUEST, err)
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
        return self.send_json(self.me_payload(row))

    # -- support -----------------------------------------------------------
    def support_checkout(self, conn, user):
        """Make a short-lived, single-use account reference and attach it to a
        Stripe-hosted Payment Link. The account e-mail is locked in Checkout so
        the receipt and the signed-in identity stay together."""
        if user is None:
            return self.fail(HTTPStatus.UNAUTHORIZED, "sign in before giving so we can connect it to your account")
        if not STRIPE_WEBHOOK_SECRET:
            return self.fail(HTTPStatus.SERVICE_UNAVAILABLE, "support confirmation is not configured yet")
        kind = str(self.read_json().get("kind") or "")
        link = STRIPE_LINKS.get(kind)
        if not link:
            return self.fail(HTTPStatus.SERVICE_UNAVAILABLE, "that support option is not available")
        cutoff = iso(now() - timedelta(days=7))
        conn.execute("DELETE FROM support_checkout_refs WHERE completed IS NULL AND created < ?", (cutoff,))
        reference = "oe_" + secrets.token_urlsafe(24)
        conn.execute(
            "INSERT INTO support_checkout_refs (reference, user_id, kind, created) VALUES (?,?,?,?)",
            (reference, user["id"], kind, iso(now())),
        )
        query = urlencode({
            "client_reference_id": reference,
            "locked_prefilled_email": user["email"],
        })
        return self.send_json({"url": link + ("&" if "?" in link else "?") + query})

    def stripe_webhook(self, conn):
        if not STRIPE_WEBHOOK_SECRET:
            return self.fail(HTTPStatus.SERVICE_UNAVAILABLE, "Stripe webhook is not configured")
        raw = self.read_body()
        if not stripe_signature_ok(raw, self.headers.get("Stripe-Signature", ""), STRIPE_WEBHOOK_SECRET):
            return self.fail(HTTPStatus.BAD_REQUEST, "invalid Stripe signature")
        try:
            event = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self.fail(HTTPStatus.BAD_REQUEST, "invalid Stripe event")
        if not isinstance(event, dict):
            return self.fail(HTTPStatus.BAD_REQUEST, "invalid Stripe event")
        result = apply_stripe_event(conn, event)
        if result.get("supporter"):
            session = ((event.get("data") or {}).get("object") or {})
            self.log_message("Stripe support connected: %s", session.get("id", "unknown session"))
        return self.send_json(result)

    # -- materials ---------------------------------------------------------
    def materials(self, user):
        allowed = user is not None and user["role"] in ("donor", "admin")
        payload = {"allowed": allowed, "bundles": bundle_listing(build=False) if allowed else
                   [{"name": n, "title": b["title"], "note": b["note"]} for n, b in BUNDLES.items()]}
        if not allowed:
            payload["reason"] = ("sign in to see whether your account can download" if user is None
                                 else "downloads open to supporters once a donation is confirmed")
        return self.send_json(payload)

    def download(self, conn, user, name):
        if user is None:
            return self.fail(HTTPStatus.UNAUTHORIZED, "sign in first")
        if user["role"] not in ("donor", "admin"):
            return self.fail(HTTPStatus.FORBIDDEN, "downloads are open to supporters once a donation is confirmed")
        name = name[:-4] if name.endswith(".zip") else name
        if name not in BUNDLES:
            return self.fail(HTTPStatus.NOT_FOUND, "no such bundle")
        path = bundle_path(name, build=True)
        if path is None:
            return self.fail(HTTPStatus.NOT_FOUND, "the bundle has nothing to include on this server")
        conn.execute("INSERT INTO downloads (user_id, bundle, at) VALUES (?,?,?)", (user["id"], name, iso(now())))
        conn.commit()   # release the write lock before streaming: a slow download must not block sign-ins
        size = path.stat().st_size
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", 'attachment; filename="%s.zip"' % name)
        self.send_header("Cache-Control", "private, no-store")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(str(path), "rb") as f:
            while True:
                chunk = f.read(256 * 1024)
                if not chunk:
                    break
                self.wfile.write(chunk)
        self.log_message("download %s by %s", name, user["email"])

    # -- administration ----------------------------------------------------
    def admin_users(self, conn):
        rows = conn.execute(
            "SELECT u.*, (SELECT COUNT(*) FROM downloads d WHERE d.user_id = u.id) AS downloads "
            "FROM users u ORDER BY u.created DESC").fetchall()
        return self.send_json({"users": [dict(public_user(r), last_login=r["last_login"],
                                              donor_note=r["donor_note"], downloads=r["downloads"]) for r in rows]})

    def admin_update_user(self, conn, admin, uid):
        try:
            uid = int(uid)
        except ValueError:
            return self.fail(HTTPStatus.BAD_REQUEST, "bad user id")
        row = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        if row is None:
            return self.fail(HTTPStatus.NOT_FOUND, "no such user")
        body = self.read_json()
        if "role" in body:
            role = str(body["role"])
            if role not in ROLES:
                return self.fail(HTTPStatus.BAD_REQUEST, "role must be one of member, donor, admin")
            if uid == admin["id"] and role != "admin":
                return self.fail(HTTPStatus.BAD_REQUEST, "you cannot remove your own administrator role")
            conn.execute("UPDATE users SET role = ? WHERE id = ?", (role, uid))
            if role == "donor" and not row["donor_since"]:
                conn.execute("UPDATE users SET donor_since = ? WHERE id = ?", (iso(now()), uid))
            if row["role"] == "admin" and role != "admin":
                # a demoted administrator signs in again with the new rights
                conn.execute("DELETE FROM sessions WHERE user_id = ?", (uid,))
        if "donor_note" in body:
            conn.execute("UPDATE users SET donor_note = ? WHERE id = ?", (str(body["donor_note"])[:500], uid))
        if "name" in body:
            conn.execute("UPDATE users SET name = ? WHERE id = ?", (str(body["name"]).strip()[:80], uid))
        row = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        self.log_message("admin %s updated user %s -> %s", admin["email"], row["email"], row["role"])
        return self.send_json({"user": dict(public_user(row), donor_note=row["donor_note"], last_login=row["last_login"])})

    def admin_downloads(self, conn):
        rows = conn.execute(
            "SELECT d.at, d.bundle, u.email FROM downloads d JOIN users u ON u.id = d.user_id "
            "ORDER BY d.at DESC LIMIT 200").fetchall()
        return self.send_json({"downloads": [dict(r) for r in rows]})

    def admin_hidden_get(self, conn):
        row = hidden_row(conn)
        if row is None:
            return self.send_json({"source": "file", "body": load_static_hidden(), "updated": None, "updated_by": None})
        return self.send_json({"source": "server", "body": json.loads(row["body"]),
                               "updated": row["updated"], "updated_by": row["updated_by"]})

    def admin_hidden_put(self, conn, admin):
        clean = validate_hidden(self.read_json())
        conn.execute("INSERT OR REPLACE INTO hidden (id, body, updated, updated_by) VALUES (1, ?, ?, ?)",
                     (json.dumps(clean, ensure_ascii=False), clean["updated"], admin["email"]))
        self.log_message("admin %s published hide list: %d events, %d threads",
                         admin["email"], len(clean["events"]), len(clean["threads"]))
        return self.send_json({"ok": True, "body": clean})

    # -- hidden.js and static files ---------------------------------------
    def serve_hidden_js(self):
        with db() as conn:
            row = hidden_row(conn)
        if row is None:
            body = (VIZ / "hidden.js").read_bytes() if (VIZ / "hidden.js").exists() else b"window.OE_HIDDEN = {};\n"
        else:
            body = ("// One Earth — the published hide list, served from the accounts server.\n"
                    "window.OE_HIDDEN = %s;\n" % json.dumps(json.loads(row["body"]), ensure_ascii=False, indent=2)).encode("utf-8")
        self.send_bytes(HTTPStatus.OK, body, "text/javascript; charset=utf-8", {"Cache-Control": "no-cache"})

    def serve_static(self, path):
        rel = unquote(path).lstrip("/") or "index.html"
        target = (self.static_root / rel).resolve()
        if self.static_root not in target.parents and target != self.static_root:
            return self.fail(HTTPStatus.NOT_FOUND, "not found")
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            return self.fail(HTTPStatus.NOT_FOUND, "not found")
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if target.suffix == ".js":
            ctype = "text/javascript"
        if ctype.startswith("text/") or ctype in ("application/json", "image/svg+xml"):
            ctype += "; charset=utf-8"
        size = target.stat().st_size
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(str(target), "rb") as f:
            while True:
                chunk = f.read(256 * 1024)
                if not chunk:
                    break
                self.wfile.write(chunk)


def load_static_hidden():
    p = VIZ / "hidden.js"
    if not p.exists():
        return {"version": 1, "events": [], "threads": [], "counts": {}}
    raw = p.read_text(encoding="utf-8")
    start = raw.index("{")
    return json.loads(raw[start:].rstrip().rstrip(";"))


# ---------------------------------------------------------------------------
# command line
# ---------------------------------------------------------------------------
def cmd_serve(args):
    init_db()
    Handler.static_root = VIZ.resolve() if not args.no_static else None
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True
    print("One Earth accounts server on http://%s:%d  (db: %s%s)" % (
        args.host, args.port, DB_PATH, "" if Handler.static_root else ", api only"))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


def read_password(args):
    env = getattr(args, "password_env", None)
    if env:
        pw = os.environ.get(env, "")
        if not pw:
            sys.exit("environment variable %s is empty" % env)
        return pw
    pw = getpass.getpass("Password: ")
    if pw != getpass.getpass("Again: "):
        sys.exit("passwords differ")
    return pw


def cmd_create_admin(args):
    init_db()
    email = args.email.strip().lower()
    if not EMAIL_RE.match(email):
        sys.exit("not an e-mail address")
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is not None:
            conn.execute("UPDATE users SET role = 'admin' WHERE id = ?", (row["id"],))
            print("%s already existed — now an administrator" % email)
            return
        pw = read_password(args)
        if len(pw) < 8:
            sys.exit("use at least 8 characters")
        create_user(conn, email, args.name or email.split("@")[0], pw, role="admin")
    print("administrator %s created" % email)


def cmd_set_role(args):
    init_db()
    if args.role not in ROLES:
        sys.exit("role must be one of %s" % ", ".join(ROLES))
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (args.email.strip().lower(),)).fetchone()
        if row is None:
            sys.exit("no such user")
        conn.execute("UPDATE users SET role = ?, donor_since = COALESCE(donor_since, ?) WHERE id = ?",
                     (args.role, iso(now()) if args.role == "donor" else None, row["id"]))
    print("%s -> %s" % (row["email"], args.role))


def cmd_list_users(args):
    init_db()
    with db() as conn:
        rows = conn.execute("SELECT email, name, role, created, last_login FROM users ORDER BY created").fetchall()
    if not rows:
        print("no users yet")
    for r in rows:
        print("%-8s %-36s %-24s created %s  last login %s" % (r["role"], r["email"], r["name"], r["created"], r["last_login"] or "—"))


def cmd_build_bundles(args):
    for b in bundle_listing(build=True):
        print("%-24s %5d files  %8.1f MB  %s" % (b["name"], b["files"], (b["size"] or 0) / 1e6, b["built"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("serve", help="run the server")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8788)
    s.add_argument("--no-static", action="store_true", help="API only (nginx serves viz/)")
    s.set_defaults(fn=cmd_serve)
    s = sub.add_parser("create-admin", help="create (or promote) an administrator")
    s.add_argument("email")
    s.add_argument("--name", default="")
    s.add_argument("--password-env", help="read the password from this environment variable instead of prompting")
    s.set_defaults(fn=cmd_create_admin)
    s = sub.add_parser("set-role", help="change a user's role")
    s.add_argument("email")
    s.add_argument("role")
    s.set_defaults(fn=cmd_set_role)
    s = sub.add_parser("list-users", help="list accounts")
    s.set_defaults(fn=cmd_list_users)
    s = sub.add_parser("build-bundles", help="build the download zips now")
    s.set_defaults(fn=cmd_build_bundles)
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 1
    return args.fn(args) or 0


if __name__ == "__main__":
    sys.exit(main())
