#!/usr/bin/env python3
"""Build private, IP-free visit tables from nginx combined access logs.

Raw IP addresses are read only while a line is processed. The detailed report
contains a day-scoped HMAC identifier, so visits can be counted within one day
but cannot be linked across dates. Keep ONE_EARTH_ANALYTICS_SECRET private and
do not publish the generated CSV files.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import hmac
import ipaddress
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINE_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<target>\S+) (?P<protocol>HTTP/\S+)" '
    r'(?P<status>\d{3}) \S+ "(?P<referrer>[^"]*)" "(?P<agent>[^"]*)"'
)
BOT_RE = re.compile(
    r"bot|crawler|spider|slurp|headless|preview|facebookexternalhit|"
    r"bingpreview|curl/|wget/|python-requests|uptime|monitor",
    re.IGNORECASE,
)
PAGE_EXTENSIONS = {"", ".html", ".htm"}


def open_log(path: Path):
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open("r", encoding="utf-8", errors="replace")


def normalized_page(target: str) -> str | None:
    try:
        path = unquote(urlsplit(target).path)
    except ValueError:
        return None
    if not path.startswith("/") or "\x00" in path:
        return None
    suffix = Path(path).suffix.lower()
    if suffix not in PAGE_EXTENSIONS:
        return None
    if path.endswith("/"):
        path += "index.html"
    return path or "/index.html"


def referrer_host(value: str) -> str:
    if not value or value == "-":
        return ""
    try:
        return (urlsplit(value).hostname or "").lower()
    except ValueError:
        return ""


def visitor_for_day(secret: bytes, day: str, raw_ip: str) -> str | None:
    try:
        clean_ip = ipaddress.ip_address(raw_ip).compressed
    except ValueError:
        return None
    digest = hmac.new(secret, (day + "\0" + clean_ip).encode(), hashlib.sha256)
    return digest.hexdigest()[:16]


def parse_line(line: str, secret: bytes):
    match = LINE_RE.match(line)
    if not match:
        return None
    row = match.groupdict()
    if row["method"] not in {"GET", "HEAD"} or row["status"] not in {"200", "304"}:
        return None
    if BOT_RE.search(row["agent"]):
        return None
    page = normalized_page(row["target"])
    if page is None:
        return None
    try:
        moment = datetime.strptime(row["time"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    minute = moment.replace(second=0, microsecond=0)
    day = moment.date().isoformat()
    visitor = visitor_for_day(secret, day, row["ip"])
    if visitor is None:
        return None
    return {
        "timestamp_minute": minute.isoformat(),
        "visitor_day_id": visitor,
        "path": page,
        "referrer_host": referrer_host(row["referrer"]),
    }


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path, help="nginx combined log files (.gz accepted)")
    parser.add_argument("--visits-out", type=Path, default=Path("private/analytics/visits.csv"))
    parser.add_argument("--summary-out", type=Path, default=Path("private/analytics/daily.csv"))
    args = parser.parse_args()

    secret_text = os.environ.get("ONE_EARTH_ANALYTICS_SECRET", "")
    if len(secret_text) < 32:
        parser.error("ONE_EARTH_ANALYTICS_SECRET must contain at least 32 characters")
    secret = secret_text.encode("utf-8")

    visits = []
    rejected = 0
    for path in args.logs:
        with open_log(path) as handle:
            for line in handle:
                visit = parse_line(line, secret)
                if visit is None:
                    rejected += 1
                else:
                    visits.append(visit)
    visits.sort(key=lambda row: (row["timestamp_minute"], row["path"]))

    grouped: dict[tuple[str, str], dict[str, object]] = defaultdict(
        lambda: {"pageviews": 0, "visitors": set()}
    )
    for visit in visits:
        day = str(visit["timestamp_minute"])[:10]
        for key in ((day, str(visit["path"])), (day, "* all pages")):
            grouped[key]["pageviews"] = int(grouped[key]["pageviews"]) + 1
            grouped[key]["visitors"].add(visit["visitor_day_id"])
    summary = [
        {
            "date": day,
            "path": path,
            "pageviews": values["pageviews"],
            "estimated_unique_visitors": len(values["visitors"]),
        }
        for (day, path), values in sorted(grouped.items())
    ]

    write_csv(args.visits_out, ["timestamp_minute", "visitor_day_id", "path", "referrer_host"], visits)
    write_csv(args.summary_out, ["date", "path", "pageviews", "estimated_unique_visitors"], summary)
    print(f"wrote {len(visits)} page visits; ignored {rejected} non-page, bot, or malformed requests")
    print(f"detail: {args.visits_out}")
    print(f"daily:  {args.summary_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
