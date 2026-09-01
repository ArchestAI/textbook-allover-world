# One Earth — working in this repository

Read `docs/PLAYBOOK.md` first (the method) and skim `docs/FIELD-NOTES.md` (the ledger of
hard-won lessons — append a dated entry when you learn one; never rewrite it).

## Several agents, one repository

- **Own checkout per agent.** Never work in another session's working tree — its uncommitted
  files are its work in progress, and two editors in one tree clobber each other. Make a
  worktree and a branch in one move:
  `git worktree add ../textbook-<topic> -b <topic>/<short-name> origin/main`
  (if `git status` shows changes you did not make, you are in the wrong tree).
- **Branch from the integration tip; never commit to it.** The integration branch is `main`.
  While `feature/admin-accounts-tiered-loading` is still unmerged it carries the live site —
  base on whichever is newer (`git log --oneline -1 origin/main origin/feature/admin-accounts-tiered-loading`).
- **The owner's main session merges**, after review, the checks below and a deploy check.
  Hand off by pushing your branch (`gh pr create` is fine — the origin is private) with one
  paragraph: what changed, what you ran, what you deliberately did not do.
- **Before hand-off:** `git fetch && git rebase origin/<integration branch>`; regenerate
  every generated file you affected (table below); run the checks; leave no screenshots
  or scratch files in the tree.
- **Never deploy, never SSH to the VPS (`wh-deploy`).** Only the main session does; two SSH
  sessions from one address get both dropped (`server/README.md` → SSH lessons). Never push
  `main`, never force-push a shared branch, never rewrite pushed history.

## Generated files — regenerate, never hand-edit

| you changed | run | and commit with it |
| --- | --- | --- |
| `data/extracted/**`, `data/global-events.json`, `data/countries.json` | `python3 scripts/build_viz_data.py` then `python3 viz/tools/build_chunks.py` | `viz/data.json`, `viz/data/**`, `viz/data-core.js` |
| `viz/tools/ui-strings/<lang>.json` (UI copy) | `python3 viz/tools/build_ui_i18n.py` | `viz/i18n/ui-<lang>.js` |
| `viz/galaxy/template.html` | `python3 scripts/build_galaxy.py` | `viz/galaxy/*.html` |

Checks before hand-off: `node --check` on every JS file you touched;
`python3 -m unittest discover -s server -p 'test_*.py'` whenever `server/` changed;
open the page you changed in a browser (Playwright is available) — Parchment is the default
theme, check dark (`data-theme="dark"`) too.

## House rules that are easy to miss

- **UI copy is never translated inline.** Add the English `T('…')` / `t('…')` key (English is
  the fallback), then run a dedicated translator pass per language with the owner's brief —
  *clear, precise, local, web-use-cool, a little humour, never word for word*; register zh 你 ·
  ja です・ます · fr vous · es tú; match the neighbouring keys in `viz/tools/ui-strings/<lang>.json` —
  write the strings there and rebuild. The owner reads the Chinese.
- Commit messages: `area: what changed`, imperative, lowercase area (`galaxy:`, `periods:`,
  `server:`, `viz:`), one topic per commit.
- The data is the product: never change an event's text without its source pointer; the
  mined layers have their own parity checks (`docs/MINING.md`).
- Secrets never enter the repo: the Stripe webhook secret, admin passwords, `oneearth.db`
  and its backups all live outside it.
