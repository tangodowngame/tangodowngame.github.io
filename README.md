# Tango Down website

The website for Tango Down, a tactical shooter. Plain HTML and CSS, no build step.

Live at <https://tangodowngame.github.io/>.

## Run locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/>.

## Post news

`tools/news.py` adds news posts, keeps the news box and "Last updated" date the same on every page, and checks the site before you push. Run `python3 tools/news.py --help`. The webmaster skill in `.agents/skills/webmaster/` covers how to write and publish updates.

All rights reserved.
