# Privacy-first visitor reporting

One Earth does not require an account. A web server still receives an IP address
to answer every request, and a standard nginx access log normally records it.
Raw IP addresses are not reliable identities: many people share an address and
the same person can change addresses. They should therefore be treated as
sensitive operational data, not as a list of people.

The repository includes `scripts/build_visit_report.py`, which converts standard
nginx combined logs into two private CSV tables:

- `visits.csv`: minute, day-scoped visitor code, page, and referrer domain;
- `daily.csv`: page views and estimated unique visitors by date and page.

The script reads each IP only long enough to create an HMAC identifier that is
different on every date. It does not copy raw IP addresses, full referrer URLs,
cookies, or user-agent strings into the report. Generated reports and secrets
live under `private/analytics/`, which is gitignored and must never be published
with `viz/`.

## Server setup

1. Confirm the site's nginx virtual host and its access-log path. The default
   `combined` format is supported.
2. Keep raw access logs for no more than seven days unless a documented security
   need requires longer. Configure the host's log rotation accordingly.
3. Create a random analytics secret of at least 32 characters in a root-readable
   environment file. Do not put it in the repository or shell history.
4. Run the report nightly after log rotation, for example from a restricted
   systemd service:

   ```text
   /path/to/repo/scripts/build_visit_report.py \
     /var/log/nginx/one-earth-access.log \
     /var/log/nginx/one-earth-access.log.1 \
     --visits-out /srv/one-earth-private/analytics/visits.csv \
     --summary-out /srv/one-earth-private/analytics/daily.csv
   ```

5. Delete report rows after 90 days, or aggregate them and then remove the
   detailed table. Restrict both CSV files to the operator account.
6. Publish `viz/privacy.html` before enabling the job, and keep its retention and
   purpose statements synchronized with the actual server configuration.

## What this answers

The daily table answers how many page views and approximate unique visitors the
site receives, without login or a browser cookie. It does not establish a human
identity. If a future feature genuinely needs names or persistent profiles, it
requires a separate, explicit opt-in design and a new privacy review.
