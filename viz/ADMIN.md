# Administrator mode — hiding events, nodes and threads

The site is static, so "administrator" is a curation mode in the browser plus a
small published file. Nothing is deleted from the corpus: a hidden record is
simply not shown on any page (timeline, tellings, values, figures, atlas, quiz,
the featured duet and the headline counts all respect the list).

## Sign in

Two ways, depending on how the site is deployed:

- **With the accounts server** (`server/README.md`): sign in on
  `account.html` with an administrator account. The admin bar switches on
  by itself on every page, and **Publish to site** sends the hide list to
  the server — no export, no commit. Administrators also manage accounts
  there (mark supporters, promote administrators).
- **Static only**: open any page with `?admin=1`, e.g. `index.html?admin=1`,
  and enter the shared password. The session is remembered in this browser
  until **Sign out**.

Set or change the password (writes `viz/admin-config.js`, a salted SHA-256 —
never the password itself):

```
python3 viz/tools/set_admin_password.py
```

This is a UI gate, not a security boundary: `data.json` is public and anyone
can read the page source. What actually reaches visitors is only what is
committed to `viz/hidden.js`, so the repository is the real access control.

## Hiding

With admin mode on, a bar sits at the bottom of every page and these controls
appear:

| Where | Click | Choices |
| --- | --- | --- |
| Timeline · event dot | the dot | Open this event · **Hide this event only** · **Hide this event and its N linked nodes** (every telling of the same thread) · Hide the thread "…" only |
| Timeline · open event panel | toolbar under the rule | the same choices; each linked-node card has its own **⊘ hide node** |
| Timeline · thread chip | the chip | Light on timeline · **Hide this thread only** (tellings stay, unlinked) · **Hide this thread and all its N tellings** |
| Tellings · thread card / thread page | ⊘ corner / toolbar | the two thread choices |
| Tellings · one telling | **⊘ hide this telling** | the event choices |

Vocabulary: an *event* is one telling (a dot); its *linked nodes* are the other
tellings in the same shared thread; a *thread* is the shared moment or spirit
that links them.

**Show hidden** keeps hidden records on screen, marked in red, so they can be
unhidden in place. **Hidden items…** lists everything hidden (with the diff
against the published list) and offers Unhide. With an administrator account
the same list, with titles, sits on `account.html` under *Hidden content*,
together with **Publish to site** and **Discard draft**.

## Publishing

Edits live in a local draft on this browser (`localStorage`); the bar says how
many changes are unpublished. To publish for every visitor:

- with an administrator account: **Publish to site** in the bar. The server
  then serves `/hidden.js` from its database (the committed file is the
  fallback until the first publish);
- static only:
  1. **Export hidden.js** (or **Copy**) from the bar.
  2. Save it as `viz/hidden.js`, replacing the old one.
  3. Commit and deploy.

After the reload the draft matches the published list and the bar shows
"published". **Discard draft** returns to the published list.

`hidden.js` format:

```js
window.OE_HIDDEN = {
  "version": 1,
  "updated": "2026-08-29T02:51:36.843Z",
  "counts": { "events": 2, "quotes": 2, "threads": 1 },   // used to correct the first-paint counts
  "events": ["cn-byzantium-russia-mongols", "gr-fall-of-constantinople"],
  "threads": ["wwi"]
};
```

## Files

- `viz/hidden.js` — the published list (committed).
- `viz/admin-config.js` — password hash (committed; regenerate with the tool).
- `viz/admin.js` — the admin layer; loaded by `site.js` only for a signed-in
  administrator or on `?admin=1`.
- `viz/site.js` — applies the list to `WORLD_CORE` (first paint) and to the
  corpus after it loads (`applyHiddenWorld`); loads the admin layer for an
  administrator account.
- `viz/account.html` + `server/oneearth_server.py` — accounts, roles,
  supporter downloads, server-side publishing (see `server/README.md`).
