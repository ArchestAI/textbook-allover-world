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
| donor (shown as *supporter*) | an administrator, once a donation is confirmed (`account.html` → Accounts, or `set-role`) | download the material bundles |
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
`ONE_EARTH_SIGNUP=off` to close sign-up.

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
# the tiered corpus only — every one of these URLs carries ?v=<build hash>.
# Not /i18n/ui-*.js (the UI strings) nor data.json: those are unhashed and
# must revalidate like the pages, or returning visitors keep stale copies.
location ~* ^/(data/|i18n/[a-z]{2}/).+\.json$ {
    gzip_static on;
    gzip on; gzip_types application/json;
    add_header Cache-Control "public, max-age=31536000, immutable";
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
| `GET /api/materials` | anyone | the bundle list; `allowed` says whether this account may download |
| `GET /api/materials/<name>.zip` | donor, admin | the zip (logged) |
| `GET /api/admin/users` | admin | every account |
| `POST /api/admin/users/<id>` | admin | `{role?, donor_note?, name?}` (you cannot drop your own admin role) |
| `GET /api/admin/downloads` | admin | the last 200 downloads |
| `GET /api/admin/hidden` · `PUT` | admin | the published hide list; PUT takes the admin bar's payload |

Passwords: PBKDF2-HMAC-SHA256, 600 000 rounds, 16-byte salt per user. Sessions: 32-byte
random token in an `HttpOnly; SameSite=Lax` cookie, SHA-256 stored, 30 days,
renewed on use.
