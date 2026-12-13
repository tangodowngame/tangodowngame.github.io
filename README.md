# Tango Down website

The promotional site for Tango Down: plain HTML and CSS, no build step, no scripts, and nothing
loaded from anywhere else (no CDN, fonts, trackers or analytics). It is dressed as a 2000s fan
site on purpose. The colours are the game's nine brand tokens.

This repository is private and Pages is off. Nothing here is published until the owner says so.

## Preview locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/>. Serve from the repository root: `404.html` uses root-relative
paths, which is also what it needs on Pages.

## What is where

| Path | What |
|---|---|
| `index.html`, `about.html`, `media.html`, `roadmap.html`, `links.html`, `404.html` | The pages |
| `css/site.css` | The one stylesheet |
| `img/shot-*.png` | Interface captures from the game's offscreen `UiProof` (no window opened) |
| `img/*.svg` | The banner, the 88x31 buttons and the favicon, drawn by `tools/make-art.py` |
| `tools/art-src/` | The two small logos (Internet Explorer, GameSpy) embedded in the joke buttons |

`python3 tools/make-art.py` redraws the SVGs. The pages do not need it. The visitor counter is for
show (the number is typed into each page); the site counts nothing.

## Before it goes public

1. Fill in the two placeholders on `links.html` (the itch.io address, the contact). Search for `OWNER`.
2. Point the "itch.io page" button on `index.html` at the real page once it exists.
3. Decide whether the site should say the demo is open source (the game's essence file says it will be).
4. Update the "Last updated" line on each page when the content changes.

## Switching Pages on later

The repository name `tangodowngame.github.io` makes this an organisation site, served at
`https://tangodowngame.github.io/`.

1. Repository Settings, Pages: set the source to "Deploy from a branch", branch `main`, folder `/ (root)`.
   Pages on a private repository needs a paid GitHub plan, and the published site is public even
   when the repository stays private.
2. Wait for the first build, then open the address above and check every page.

### A custom domain

1. In Settings, Pages, enter the domain under "Custom domain". GitHub then adds a `CNAME` file to
   the repository (there is none yet; do not add one by hand before the DNS is ready).
2. At the DNS provider, point an apex domain at GitHub with four `A` records
   (`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`), or point a `www`
   host at `tangodowngame.github.io` with a `CNAME` record.
3. Once the certificate is issued, tick "Enforce HTTPS".
4. Optionally verify the domain under the organisation's Pages settings, so nobody else can claim it.

Copyright 2026 Bruce Taylor. All rights reserved.
