# Themes

The default look — **Parchment**, warm paper with a bronze accent — is not a
theme file: it is the block at the end of `viz/site.css`, applied whenever
`<html>` carries no `data-theme`. The original dark palette stays underneath
as the base.

- `data-theme="dark"` switches the Parchment block off and shows the dark
  palette. No stylesheet is loaded.
- Any other name loads `viz/themes/<name>.css` on top of the **dark** base
  (that is what the files here were designed against). Shipped: `gallery`
  (white cube, neutral greys, bronze) and `porcelain` (cool white, slate ink,
  lapis accent) — reachable with `?theme=gallery` / `?theme=porcelain`, not
  offered in the Appearance setting.

Choosing: the Appearance panel on `account.html` (Light / Dark), or
`?theme=<name>` on any page. The choice is remembered per browser
(`localStorage` `oe-theme`); `?theme=` or `?theme=parchment` returns to the
default. `site.js` owns the loader (`setTheme`, `getTheme`).

Adding a theme: one CSS file that overrides `:root` (every variable, plus
`--lane-<CC>` for the 13 lane colours, which `site.js` reads) and every
hardcoded colour a page assumes — `grep -nE '#[0-9a-fA-F]{3,6}\b|rgba?\(' viz/site.css viz/*.html`
lists them. Check contrast (ink ≥ 7:1, dim ≥ 4.5, faint ≥ 3.5, accent-as-text
≥ 4.5, each lane ≥ 3:1 on `--bg`).
