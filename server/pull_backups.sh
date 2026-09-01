#!/bin/sh
# One Earth — pull the accounts database backups off the VPS.
#
# The server-side cron job (server/README.md → "Backups") snapshots
# ~/tellings-site/private/oneearth.db into ~/tellings-site/private/backups/
# every night; this script, run daily by launchd on the owner's Mac, copies
# that directory here so a lost VPS does not mean lost accounts — and warns
# (log line + macOS notification) when the newest backup is more than two
# days old, which means the cron job has stopped.
#
#   TELLINGS_BACKUP_DIR   where the copies go   (default ~/Backups/tellings-db)
#   TELLINGS_HOST         the ssh host alias     (default wh-deploy)
set -u
DEST="${TELLINGS_BACKUP_DIR:-$HOME/Backups/tellings-db}"
HOST="${TELLINGS_HOST:-wh-deploy}"
SRC="tellings-site/private/backups/"
# one connection, reused if a deploy session already holds one (parallel
# sessions to this host get dropped); BatchMode so a missing key fails fast
SSH="ssh -o BatchMode=yes -o ConnectTimeout=25 -o ControlMaster=auto -o ControlPath=$HOME/.ssh/cm-%C -o ControlPersist=60"

stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
warn() {
  echo "$(stamp) WARNING: $1"
  command -v osascript >/dev/null 2>&1 && osascript -e "display notification \"$1\" with title \"One Earth backups\"" >/dev/null 2>&1
}

mkdir -p "$DEST" && chmod 700 "$DEST"
ok=0
for attempt in 1 2 3 4; do
  if rsync -az --timeout=120 -e "$SSH" "$HOST:$SRC" "$DEST/" 2>&1; then ok=1; break; fi
  echo "$(stamp) rsync attempt $attempt failed"
  [ "$attempt" -lt 4 ] && sleep 45
done
[ "$ok" -eq 1 ] || warn "could not reach $HOST — the local copy was not refreshed"

# freshness: rsync keeps the server's mtimes, so a young file means the cron job ran
count=$(find "$DEST" -name '*.db.gz' | wc -l | tr -d ' ')
fresh=$(find "$DEST" -name '*.db.gz' -mmin -2880 | wc -l | tr -d ' ')
newest=$(ls -1 "$DEST"/*.db.gz 2>/dev/null | sort | tail -1)
if [ "$fresh" -eq 0 ]; then
  warn "newest database backup is older than two days (${newest:-none}) — check the cron job on $HOST"
  exit 1
fi
echo "$(stamp) ok $count backups here, newest $(basename "$newest")"
