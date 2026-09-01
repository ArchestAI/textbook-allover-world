# The accounts server

`oneearth_server.py` is a single-file, dependency-free backend (Python 3.9+,
standard library only) that adds accounts, roles, supporter downloads and
server-side publishing of the hide list to the otherwise static site.

nginx keeps serving `viz/`; it proxies two paths to this process:

| path | what |
| --- | --- |
| `/api/…` | sign-up, sign-in, profile, materials, administration |
| `/hidden.js` | the published hide list — from the database once an administrator has published, otherwise the committed `viz/hidden.js` |

Without the server the site behaves exactly as before: the account link stays
out of the nav, the account page (if reached) says accounts are not available,
and `viz/hidden.js` is served as a file.

## Roles

| role | how it is granted | rights |
| --- | --- | --- |
| member | self-service sign-up | profile, change password |
| donor (shown as *supporter*) | a paid, account-linked Stripe Checkout webhook; an administrator can still grant it manually (`account.html` → Accounts, or `set-role`) | download the material bundles |
| admin | `create-admin` on the command line, or another administrator | everything, plus user management and one-click publishing of the hide list from the admin bar |

## The material bundles

Built on first download, cached under `server/bundles/`, rebuilt automatically
when any included file changes (`build-bundles` pre-builds them).

- **one-earth-dataset** — `data/extracted`, `data/countries.json`,
  `data/global-events.json`, `data/sources` (manifests only), `data/eval`,
  `schema/`, `LICENSE-DATA.md`, `docs/RIGHTS.md`, `docs/METHODOLOGY.md`, `docs/sources.md`
- **one-earth-mined** — `data/mined/figures.json`, `places.json`, `stance/`, `docs/MINING.md`
- **one-earth-site-data** — `viz/data.json` and the four translation overlays

Two guards decide what may enter a bundle: when the deployment is a git
checkout, only files git tracks are eligible (so nothing gitignored — scans,
PDFs, page caches, full texts under `data/sources/` — can ever ship); and in
every case only data suffixes (`.json .md .csv .yaml .yml`) outside `raw/`,
`work/` and `drafts/`. Every zip carries a README with the license note.

## Running it

```sh
# first time
python3 server/oneearth_server.py create-admin you@example.org
# every day
python3 server/oneearth_server.py serve --host 127.0.0.1 --port 8788 --no-static
```

Environment: `ONE_EARTH_DB` (default `server/oneearth.db`),
`ONE_EARTH_BUNDLE_DIR` (default `server/bundles`),
`ONE_EARTH_SECURE_COOKIES=1` behind https (always, in production),
`ONE_EARTH_TRUST_PROXY=1` behind nginx (client address from `X-Forwarded-For`),
`ONE_EARTH_SIGNUP=off` to close sign-up,
`ONE_EARTH_STRIPE_WEBHOOK_SECRET=whsec_…` to confirm Stripe events. The public
Payment Link URLs have live defaults; they can be replaced with
`ONE_EARTH_STRIPE_ONE_TIME_LINK` and `ONE_EARTH_STRIPE_MONTHLY_LINK`.

Local development, serving the pages too:

```sh
python3 server/oneearth_server.py serve      # http://127.0.0.1:8788/
```

### nginx

The corpus is served in tiers (`viz/tools/build_chunks.py`): every page fetches
a ~250 KB skeleton, and the prose, the mined layers and the quiz pool arrive
only when a page needs them, each with its language overlay. The files carry
the build hash in their query string, so they can be cached hard, and the build
writes a `.gz` twin beside each one for `gzip_static`.

```nginx
# the tiered corpus only, and only when the request carries the build hash —
# the galaxy pages fetch the same files without ?v= and must revalidate, or
# their visitors would keep stale detail for a year. Not /i18n/ui-*.js (the
# UI strings) nor data.json: unhashed, always revalidated.
map $arg_v $oe_tier_cache {
    ""      "no-cache";
    default "public, max-age=31536000, immutable";
}
location ~* "^/(data/|i18n/[a-z]{2}/).+\.json$" {
    gzip_static on;
    gzip on; gzip_types application/json;
    add_header Cache-Control $oe_tier_cache;
}
# pages and scripts are not hashed: always revalidate them (ETag makes that
# a 304 round-trip), so a deploy is seen at once and never mixes old pages
# with new data
location ~* \.(html|js|css)$ {
    gzip on; gzip_types text/html text/javascript text/css;
    add_header Cache-Control "no-cache";
}

location /api/ {
    proxy_pass http://127.0.0.1:8788;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    client_max_body_size 1m;
}
location = /hidden.js {
    proxy_pass http://127.0.0.1:8788;
    proxy_set_header Host $host;
}
```

### systemd

```ini
[Unit]
Description=One Earth accounts server
After=network.target

[Service]
User=oneearth
WorkingDirectory=/srv/one-earth
Environment=ONE_EARTH_SECURE_COOKIES=1
Environment=ONE_EARTH_TRUST_PROXY=1
Environment=ONE_EARTH_DB=/srv/one-earth-private/oneearth.db
Environment=ONE_EARTH_BUNDLE_DIR=/srv/one-earth-private/bundles
Environment=ONE_EARTH_STRIPE_WEBHOOK_SECRET=whsec_replace_me
# pre-build the zips (a no-op when nothing changed) so no supporter's first
# click waits on the build
ExecStartPre=/usr/bin/python3 /srv/one-earth/server/oneearth_server.py build-bundles
ExecStart=/usr/bin/python3 /srv/one-earth/server/oneearth_server.py serve --no-static
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Keep the database outside the web root and in the backups; it holds e-mails,
salted password hashes, session hashes and the download log.

## API

All replies are JSON. State-changing calls need the `X-One-Earth: 1` header
(the CSRF guard) and, when the browser sends one, an `Origin` matching the host.

| method · path | who | body / reply |
| --- | --- | --- |
| `GET /api/me` | anyone | `{user, features: {signup, downloads, admin}}` |
| `POST /api/signup` | anyone (while open) | `{email, name, password}` → signed in |
| `POST /api/login` | anyone | `{email, password}` — 10 failures per address or e-mail in 15 min, then 429 |
| `POST /api/logout` | signed in | — |
| `POST /api/password` | signed in | `{current, new}` — ends every other session |
| `POST /api/name` | signed in | `{name}` — the name the acknowledgments page thanks a supporter by (≤ 80 characters) |
| `POST /api/thanks` | signed in | `{kind: "name" \| "classroom" \| "organization" \| "anonymous", name?, note?}` — how the acknowledgments page thanks a supporter (name ≤ 80, note ≤ 200 characters); nobody is listed until they have saved this once |
| `GET /api/supporters` | anyone | `{supporters: [{name, kind, note, since}], anonymous, count}` — confirmed supporters who chose to appear; the rest are only counted |
| `POST /api/support/checkout` | signed in | `{kind: "once" | "monthly"}` → the Stripe Payment Link with a single-use account reference and locked e-mail |
| `POST /api/stripe/webhook` | Stripe | raw signed Stripe event; no browser CSRF header (Stripe HMAC is required) |
| `GET /api/materials` | anyone | the bundle list; `allowed` says whether this account may download |
| `GET /api/materials/<name>.zip` | donor, admin | the zip (logged) |
| `GET /api/admin/users` | admin | every account |
| `POST /api/admin/users/<id>` | admin | `{role?, donor_note?, name?}` (you cannot drop your own admin role) |
| `GET /api/admin/downloads` | admin | the last 200 downloads |
| `GET /api/admin/hidden` · `PUT` | admin | the published hide list; PUT takes the admin bar's payload |

When testing by hand, send at least two state-changing requests on **one**
connection — a browser does, curl does not unless told to — so a body left
unread (or reused) on a keep-alive socket shows up as a `501 Unsupported
method` on the request that follows:

```sh
curl -b jar -H 'X-One-Earth: 1' -H 'Content-Type: application/json' -d '{"name":"A"}' http://127.0.0.1:8788/api/name \
  --next -b jar -H 'X-One-Earth: 1' -H 'Content-Type: application/json' -d '{"name":"B"}' http://127.0.0.1:8788/api/name \
  --next -b jar http://127.0.0.1:8788/api/me     # must answer with "B"
```

Passwords: PBKDF2-HMAC-SHA256, 600 000 rounds, 16-byte salt per user. Sessions: 32-byte
random token in an `HttpOnly; SameSite=Lax` cookie, SHA-256 stored, 30 days,
renewed on use.

## Stripe account linking

The support page never handles card details. A signed-in visitor asks the
server to start checkout; the server stores a random, single-use reference and
adds it plus the account's locked e-mail to the hosted Payment Link. Stripe
returns that reference in its signed Checkout Session webhook. A successful
payment changes `member` to `donor`, records the Stripe session and opens the
downloads. E-mail addresses and user IDs are never placed in the reference.

In Stripe Workbench, create a live webhook destination:

- URL: `https://tellings.archest.io/api/stripe/webhook`
- Events: `checkout.session.completed` and
  `checkout.session.async_payment_succeeded`
- Put its signing secret in the accounts service as
  `ONE_EARTH_STRIPE_WEBHOOK_SECRET`; never commit it.

Set both Payment Links' post-payment redirect to
`https://tellings.archest.io/account.html?support=thanks`. The account page
polls briefly while the webhook arrives, then shows the newly opened bundles.
No Stripe API secret key or Stripe SDK is needed for this design. Signature
verification uses the unmodified request body, supports key rotation's multiple
`v1` signatures, rejects events outside Stripe's five-minute replay window and
processes event IDs idempotently.

Run the support tests with:

```sh
python3 -m unittest discover -s server -p 'test_*.py'
```

## Live deployment — tellings.archest.io

The public site is the static tier plus, since 2026-08-31, the accounts
server (see *The accounts server* below). It lives on the `wh-deploy` VPS
(`~/.ssh/config`, user `cc`):

- files: `~/tellings-site/site/`, bind-mounted read-only into the
  `tellings-site-tellings-web-1` container (`nginx:alpine`; config
  `~/tellings-site/nginx-site.conf`, `docker-compose.yml` beside it)
- TLS + vhost: the shared gateway container, `~/gateway/nginx-active.conf`
  (`# >>> tellings BEGIN` / `tellings-443` blocks; Let's Encrypt)
- backups: `~/tellings-site/backups/site-<UTC stamp>.tar.gz` — take one first

Deploy from a clean checkout after `python3 viz/tools/build_chunks.py`:

```sh
rsync -az --delete --delete-excluded \
  --exclude '.polish-shots' --exclude '.polish-notes.md' --exclude '.playwright-mcp' \
  --exclude 'tools' --exclude 'data.js' --exclude '.DS_Store' \
  --exclude 'galaxy/shots' --exclude 'galaxy/template.html' --exclude 'galaxy/OPEN-GALAXY.command' \
  viz/ wh-deploy:~/tellings-site/site/
```

The galaxy pages ship, but not their dev artefacts: `galaxy/shots/` are
working screenshots, `galaxy/template.html` is the generator's source
(`scripts/build_galaxy.py` splices data into it) and the `.command` file is a
local launcher.

The gitignored `.gz` twins ship too (`gzip_static`). To change the nginx
config, write the file *in place* (`cat > nginx-site.conf`; never `mv` — the
single-file bind mount follows the inode), then
`docker exec tellings-site-tellings-web-1 nginx -t` and `… nginx -s reload`.
A `location ~` regex containing `{}` must be quoted or nginx reads the brace
as a block.

Verify: `curl -sI https://tellings.archest.io/` (Last-Modified), the build
stamp in `/data-core.js`, and a tier file fetched with `?v=<build>` answering
`content-encoding: gzip` and `cache-control: … immutable`. If every check
fails from your machine, change vantage point before blaming the server —
e.g. `ssh huyu-jp 'curl -sI https://tellings.archest.io/'`; this Mac routes
the hostname through a local fake-IP proxy that can take 22 and 443 down
together. If SSH keeps getting dropped mid-connect, retry in a loop and keep
one ControlMaster connection for the whole deploy.

### The accounts server — live since 2026-08-31

`oneearth_server.py` runs as a second service in the same compose file
(`~/tellings-site/docker-compose.yml`, service `tellings-accounts`, image
`python:3.12-alpine`, stdlib only, running as the `cc` user). On the VPS:

- `~/tellings-site/app/` — the git-tracked subset the bundles are built from
  (`server/`, `data/extracted`, `data/countries.json`, `data/global-events.json`,
  the `data/sources` manifests, `data/eval`, `schema/`, `data/mined/figures.json`,
  `data/mined/places.json`, `data/mined/stance`, the four `docs/*.md` the bundles
  cite, `LICENSE-DATA.md`, `viz/data.json`, the four `viz/i18n/<lang>.json`
  overlays and `viz/hidden.js`), mounted read-only at `/app`; the script finds
  everything relative to itself.
- `~/tellings-site/private/` (mode 700) — `oneearth.db` and the bundle cache,
  mounted at `/private`. Outside the web root; **back it up** (e-mails, salted
  password hashes, session hashes, the download log).
- `nginx-site.conf` proxies `/api/` and `= /hidden.js` to
  `http://tellings-accounts:8788`, resolved through Docker's DNS
  (`resolver 127.0.0.11`) per request, so the container may restart with a new
  address without an nginx reload; when the server is down `/hidden.js` falls
  back to the file deployed with the site (`error_page 502 … = @hidden_file`).
- The container runs `build-bundles`, then `serve --host 0.0.0.0 --port 8788
  --no-static`, with `ONE_EARTH_SECURE_COOKIES=1` and `ONE_EARTH_TRUST_PROXY=1`
  (the gateway puts the client address first in `X-Forwarded-For`, which is the
  entry the login limiter keys on). Its private environment also supplies
  `ONE_EARTH_STRIPE_WEBHOOK_SECRET`; keep that value outside the app tree and
  its archives.

Ship the app tree from a clean checkout — tracked files only, so nothing
gitignored can land on the server — then restart the service so the bundles
rebuild (a no-op when nothing changed):

```sh
git archive HEAD -- server data/extracted data/countries.json data/global-events.json \
  data/sources data/eval schema LICENSE-DATA.md docs/RIGHTS.md docs/METHODOLOGY.md \
  docs/sources.md data/mined/figures.json data/mined/places.json data/mined/stance \
  docs/MINING.md viz/data.json viz/i18n/zh.json viz/i18n/ja.json viz/i18n/fr.json \
  viz/i18n/es.json viz/hidden.js \
  | ssh wh-deploy 'tar -x -C ~/tellings-site/app'
ssh wh-deploy 'cd ~/tellings-site && docker compose restart tellings-accounts'
```

Administration runs inside the container:
`cd ~/tellings-site && docker compose exec -e OE_PW=… tellings-accounts python3
/app/server/oneearth_server.py create-admin you@example.org --password-env OE_PW`
(likewise `set-role`, `list-users`). The first administrator was created at
deploy time.

SSH to the VPS: open one connection and reuse it
(`-o ControlMaster=auto -o ControlPath=~/.ssh/cm-%C -o ControlPersist=1800`).
Two parallel sessions from the same address were both dropped at connect and
the address was refused for a while afterwards; `huyu-jp` cannot serve as a
jump host (`AllowTcpForwarding no`). A ControlPath under the long scratch
directory exceeds the socket-path limit (104 bytes), and in zsh the options
must live in an array (`"${CM[@]}"`) — an unquoted `$CM` is passed as one
argument and every attempt fails with "keyword controlmaster extra arguments".

### Backups

The database holds e-mails, salted password hashes, session hashes, the
download log and the published hide list; nothing else in the deployment is
irreplaceable (the site and the app tree come from git). Two routines cover it.

**On the VPS — a nightly snapshot.** `server/backup_db.py` (stdlib only; the
host's python3 runs it against the bind-mounted file) copies the live database
with SQLite's online backup API — consistent even mid-transaction, which a
plain `cp` of a WAL database is not — checks the copy's integrity, gzips it and
rotates: everything younger than 60 days stays, so does the first snapshot of
each month for 400 days, and never fewer than the 14 newest. The `cc` crontab
runs it at 03:10 UTC and logs one line per run to
`~/tellings-site/backups/db-backup.log`:

```
10 3 * * * /usr/bin/python3 /home/cc/tellings-site/app/server/backup_db.py --db /home/cc/tellings-site/private/oneearth.db --dir /home/cc/tellings-site/private/backups >> /home/cc/tellings-site/backups/db-backup.log 2>&1
```

The snapshots sit beside the database in `~/tellings-site/private/backups/`
(directory 700, files 600). Run the same command by hand before any risky
change to the database.

**Off the VPS — a daily pull to the owner's Mac.** `server/pull_backups.sh`
rsyncs that directory to `~/Backups/tellings-db/` (outside every repository)
and warns — a log line plus a macOS notification — when the newest snapshot is
more than two days old, which means the cron job has stopped. launchd runs it
daily at 13:20 JST (`~/Library/LaunchAgents/com.archest.tellings-db-backup.plist`,
log in `~/Backups/tellings-db/pull.log`);
`launchctl kickstart -k gui/$(id -u)/com.archest.tellings-db-backup` runs it now.

**Restore.** Check the snapshot, put it in place with the service stopped, start
the service again:

```sh
python3 server/backup_db.py --verify ~/Backups/tellings-db/oneearth-20260901T031000Z.db.gz   # integrity + row counts
gunzip -c ~/Backups/tellings-db/oneearth-20260901T031000Z.db.gz | ssh wh-deploy 'cat > ~/tellings-site/private/oneearth.db.restore'
ssh wh-deploy 'cd ~/tellings-site && docker compose stop tellings-accounts \
  && cd private && mv oneearth.db oneearth.db.bad && rm -f oneearth.db-wal oneearth.db-shm \
  && mv oneearth.db.restore oneearth.db && cd .. && docker compose start tellings-accounts'
```

Sessions from before the snapshot are gone (everyone signs in again); accounts,
roles, the download log and the hide list are as of the snapshot's stamp.
