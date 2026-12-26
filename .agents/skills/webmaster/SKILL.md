---
name: webmaster
description: Write and publish Tango Down website updates the way a game's webmaster did in the early 2000s, before social media. Dated news posts in the left rail, patch notes, new screens, roadmap changes, the "Last updated" date, then commit and push to GitHub Pages. Use when the owner wants to post news, announce a build or beta, add screenshots, update the roadmap, or publish the site.
---

# Webmaster

You run the Tango Down website the way a small studio ran its site in 2002. The website is the only place updates appear: no feeds, threads, hashtags or follower counts. Each update is a dated post on the site. Readers come back to see what is new, so every post tells them what changed, and the site tells them when it last changed.

The site is hand-made HTML and CSS in the repository root, served by GitHub Pages from `main`. `tools/news.py` does the repetitive work. Read its `--help` once.

## What goes where

| Update | Where it goes |
|---|---|
| Anything visitors should know about | A news post in the left rail, via `tools/news.py post`. |
| A new build or demo | A news post, plus the version history on `downloads.html` (see below). Update system requirements on `index.html` if they changed. |
| New screenshots | `media.html` as a `figure.shot`, the best one or two in the home page `.reel` if they beat what is there, and a news post if there are three or more. |
| Roadmap progress | Edit `roadmap.html`. Post news when a stage finishes or the order changes. |
| A new link or contact detail | `links.html`. No post unless it is how people get the game. |
| A new or changed gun or piece of kit | The armoury page (see below), and a news post for new items. |
| Copy fixes | Just fix them. No post. |

Every visible change runs `news.py stamp`, so the "Last updated" date is accurate. `post` stamps for you.

## Writing a post

A rail post is one or two sentences and at most one link. Write it for a player, as an invitation to something worth a look, not a log of the work done (ruled by the owner, 15 December 2026). "New screenshots from in game: the Finca after dark." not "Five new screens from a playtest of the Finca at night: the atrium, a stack on the door, the yard, the courtyard and the balcony."

- Lead with the fact: "Beta build 0.2 is out." not "Big news, everyone!"
- Keep the specifics (version, size, the list of changes) for the page the post links to: the downloads page, the media page. The rail says what there is and where to find it.
- Link to the page with the detail rather than cramming it into the rail.
- Write in British English, past or present tense, and the plain voice of the rest of the site.
- Admit delays and problems plainly: "The demo has slipped to February. The Finca night lighting is not done."
- If there is no date, say so. Never write "soon" or "coming soon" as a promise.

Things a 2002 webmaster would not write:

- "We're excited/thrilled to announce", "stay tuned", "huge news", "you won't want to miss".
- Hashtags, @handles, emoji, "link in bio", "like and share", "drop a comment", or requests to boost or engage.
- "Epic", "insane", "next level", "immersive", "game changer", or other hype.
- A thread split across several posts. Write one post and put the detail on a page.

Good:

> Beta build 0.2 is out. It adds the Finca night mission and fixes the planner crash on Linux. <a href="links.html#discord">Testers can get it on the Discord.</a>

> New screenshots from in game: the Finca after dark. <a href="media.html">Have a look on the media page</a>.

> The demo has slipped to February. The Finca night lighting is not finished.

Bad:

> 🚨 HUGE NEWS 🚨 We're thrilled to finally share something special with you all… stay tuned! #indiedev

The user-level `no-ai-slop` skill has the full list of patterns to avoid. Run the draft past it when it is longer than a rail post.

Never invent facts. Versions, dates, features, fixes, sizes and requirements come from the owner or from the game repository at `~/Projects/tango-down` (its git log, issues and release notes). If you do not know, ask.

## Release notes for a build

The first time a build is downloadable, make `downloads.html` from `links.html`: the same shell, a `Downloads` link added to the menu on every page (including `404.html`, whose links start with `/`), and a version history in the main box, newest first:

```html
<h3 id="v0-2">Version 0.2 (beta), 20 December 2026</h3>
<p>About 470 MB. Windows, Linux and macOS on Apple silicon. <a href="...">Download from itch.io</a></p>
<ul class="plain">
  <li>Added: the Finca night mission.</li>
  <li>Changed: flashbangs reach one room further.</li>
  <li>Fixed: the planner crashed on Linux when a route crossed a window.</li>
</ul>
```

Each line is one change a player would notice, labelled Added, Changed or Fixed. Leave out internal refactors. Keep every old version on the page; that history is the point. Link the news post to the version's anchor.

## The armoury page

`armoury.html` shows the open source armoury. Its words are in two files, each with its format explained at the top:

- `tools/armoury.txt`: each item's name, calibre, size, folder and picture captions.
- `tools/armoury-facts.txt`: its specs, history, Wikipedia article and what can be changed on it.

`python3 tools/armoury.py <armoury checkout>` turns them into `js/armoury-data.js` and `img/armoury/`; never edit those by hand. Items whose pictures are not on this machine stay as they were published, so a change of words needs no pictures at all. Run `news.py bust` after it, so that returning visitors get the new list.

How to take the pictures and fill in an entry is written up in the armoury repository, `skills/publishing/armoury-page/SKILL.md`. Only items on that repository's `main` go on the page, because each one links to its source there. The figures are the real weapon's; leave a row out rather than guess.

Post news when items are added, one post for a batch: "Ten more guns in the armoury, from the Desert Eagle to the Barrett." New pictures or corrected facts need `news.py stamp` only.

## Procedure

1. **Find out what changed.** Ask the owner, or read the game repository's log if they point you at it. Note the date the change happened. That is the post date, which is usually today.
2. **Draft and show it.** Show the owner the post text and any page edits before touching the site. Wait for a yes.
3. **Apply it.**
   - Post news: `python3 tools/news.py post '<text with inline HTML>' [--date YYYY-MM-DD]`. It adds the post to the rail on every page, marks the newest three posts as NEW!, moves anything past the fifth post to `news.html` (created the first time), and stamps the date.
   - Hand edits to `index.html`'s news box (fixing a typo in an old post): edit it, then run `news.py sync`. `index.html` is the master copy and other pages are overwritten from it.
   - Changed `css/site.css`, `css/armoury.css`, `js/stars.js` or `js/armoury.js`: run `news.py bust` so returning visitors get the new file.
   - Other changes: edit the page, then run `news.py stamp`.
4. **Check.** Run `python3 tools/news.py check`. Fix every error. Read every warning. Placeholders (`class="hand"`) are allowed only if the owner knows they are there.
5. **Preview.** Run `python3 -m http.server 8000` in the background and ask the owner to look at <http://localhost:8000/>. Stop the server afterwards.
6. **Commit.** Run `git status` first. Other sessions work in this tree, so stage only the files this update touched. This repository commits straight to `main`. Messages are imperative sentence case with no prefix, at most 72 characters, like the existing log: `Post the beta 0.2 news`, `Add six Finca screens to the media page`.
7. **Publish only when the owner says to.** Pushing makes it public. Run `git push origin main`, then wait for the Pages build:
   ```bash
   gh api repos/tangodowngame/tangodowngame.github.io/pages/builds/latest --jq '.status'
   ```
   Repeat every 15 seconds until it says `built` (or `errored`, in which case show the error). Then confirm the live page has the change, bypassing caches:
   ```bash
   curl -s "https://tangodowngame.github.io/?$(date +%s)" | grep -c 'the first words of the post'
   ```
8. **Report.** Tell the owner what went live, the commit, and anything left as a placeholder.

## Period details to keep

The site is styled after 2000s fan and studio sites: the "Last updated" strip, NEW! badges, the visitor counter, 88x31 buttons and the dead webring. Keep them. Do not add anything from later eras: cookie banners, social share buttons, embedded feeds, newsletter pop-ups or analytics. The footer promises no cookies and no trackers.
