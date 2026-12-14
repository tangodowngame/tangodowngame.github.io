#!/usr/bin/env python3
"""Keeps the site's news, "Last updated" stamp and cache versions in step across every page.

Run from the repository root:

  python3 tools/news.py post "Beta build 0.2 is out. <a href=\"links.html#discord\">Get it on the Discord</a>."
  python3 tools/news.py stamp            # set "Last updated" to today on every page
  python3 tools/news.py sync             # copy the home page's news box to every page
  python3 tools/news.py bust             # bump ?v=N on the CSS and JS links
  python3 tools/news.py check            # look for anything wrong before publishing

The news box in the left rail is copied onto every page. index.html holds the master copy;
`post` adds to it and `sync` copies it out. The rail shows the newest five posts. Older posts
move to news.html, which is made from the home page the first time it is needed, and the rail
gets an "Older news" link. Posts from the last fourteen days carry a blinking NEW!.
"""
import argparse
import datetime as dt
import html.parser
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIDEBAR_POSTS = 5
NEW_DAYS = 14

RAIL = re.compile(
    r'(<div class="box side-extra">\s*<h2>News</h2>\s*<div class="box-body">\n)(.*?)(\s*</div>\s*</div>\s*</aside>)',
    re.S)
MAIN = re.compile(r'(<main id="content">)(.*?)(</main>)', re.S)
ITEM = re.compile(r'<li>(.*?)</li>', re.S)
TIME = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})">[^<]*</time>(?:\s*<span class="new">NEW!</span>)?\s*', re.S)
STAMP = re.compile(r'(Last updated: <strong>)[^<]*(</strong>)')
VERSION = re.compile(r'((?:css/site\.css|js/stars\.js)\?v=)(\d+)')
LOCAL_HREF = re.compile(r'href="(?!https?:|/|#|mailto:)([^"]*)"')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
HYPE = ['excited', 'thrilled', 'stay tuned', 'game changer', 'game-changer', 'epic', 'insane', 'next level',
        'next-level', 'revolutionary', 'immersive', 'like and share', 'smash that', 'drop a comment', 'link in bio',
        'delve', 'leverage', 'elevate', 'unleash', 'journey', 'we can\'t wait', 'huge news', 'big news']


def pages():
    return sorted(p for p in ROOT.glob('*.html'))


def human(day):
    return f'{day.day} {day:%B %Y}'


def parse_date(text):
    return dt.date.fromisoformat(text) if text else dt.date.today()


def read_posts(list_html):
    """Returns [(date, body)] from the inside of a <ul class="news">, in page order."""
    posts = []
    for item in ITEM.findall(list_html):
        if '<li' in item:
            sys.exit('news.py: a post holds a nested list; keep rail posts to a sentence or two')
        m = TIME.search(item)
        if not m:
            sys.exit(f'news.py: a post has no <time datetime="YYYY-MM-DD">: {item.strip()[:80]}')
        body = ' '.join(line.strip() for line in item[m.end():].strip().splitlines())
        posts.append((dt.date.fromisoformat(m.group(1)), body))
    return posts


def render(posts, today, badge, indent):
    pad = ' ' * indent
    out = [f'{pad}<ul class="news">']
    for day, body in posts:
        new = ' <span class="new">NEW!</span>' if badge and (today - day).days < NEW_DAYS else ''
        out += [f'{pad}  <li>',
                f'{pad}    <time datetime="{day.isoformat()}">{human(day)}</time>{new}',
                f'{pad}    {body}',
                f'{pad}  </li>']
    out.append(f'{pad}</ul>')
    return '\n'.join(out)


def rail_of(text, path):
    m = RAIL.search(text)
    if not m:
        sys.exit(f'news.py: no news box found in {path.name}')
    return m


def absolute(fragment):
    return LOCAL_HREF.sub(lambda m: f'href="/{m.group(1)}"', fragment)


def master_posts():
    index = ROOT / 'index.html'
    text = index.read_text()
    inner = rail_of(text, index).group(2)
    ul = re.search(r'<ul class="news">(.*?)</ul>', inner, re.S)
    return read_posts(ul.group(1) if ul else '')


def archive_posts():
    path = ROOT / 'news.html'
    if not path.exists():
        return []
    main = MAIN.search(path.read_text()).group(2)
    ul = re.search(r'<ul class="news">(.*?)</ul>', main, re.S)
    return read_posts(ul.group(1) if ul else '')


def write_archive(posts):
    path = ROOT / 'news.html'
    if path.exists():
        text = path.read_text()
    else:
        text = (ROOT / 'index.html').read_text()
        text = re.sub(r'<title>.*?</title>', '<title>News archive | Tango Down</title>', text)
        text = re.sub(r'<meta name="description" content="[^"]*">',
                      '<meta name="description" content="Older news from the Tango Down site.">', text)
        text = text.replace(' aria-current="page"', '')
    body = ('\n    <div class="box">\n      <h1>News archive</h1>\n      <div class="box-body">\n'
            '        <p class="lead">Older news, newest first.</p>\n'
            f'{render(posts, dt.date.min, False, 8)}\n'
            '      </div>\n    </div>\n\n  ')
    text = MAIN.sub(lambda m: m.group(1) + body + m.group(3), text)
    path.write_text(text)


def sync(today, posts=None):
    posts = sorted(posts if posts is not None else master_posts(), key=lambda p: p[0], reverse=True)
    rail, overflow = posts[:SIDEBAR_POSTS], posts[SIDEBAR_POSTS:]
    if overflow:
        old = archive_posts()
        seen = set(old)
        write_archive(sorted([p for p in overflow if p not in seen] + old, key=lambda p: p[0], reverse=True))
    box = render(rail, today, True, 8)
    if (ROOT / 'news.html').exists():
        box += '\n        <p class="note"><a href="news.html">Older news</a></p>'
    for path in pages():
        text = path.read_text()
        fragment = absolute(box) if path.name == '404.html' else box
        m = rail_of(text, path)
        path.write_text(text[:m.start(2)] + fragment + text[m.start(3):])
    print(f'news.py: {len(rail)} posts in the rail on {len(pages())} pages, {len(overflow)} moved to the archive')


def stamp(today):
    for path in pages():
        text = path.read_text()
        path.write_text(STAMP.sub(lambda m: m.group(1) + human(today) + m.group(2), text))
    print(f'news.py: Last updated set to {human(today)}')


def bust():
    found = [int(v) for p in pages() for _, v in VERSION.findall(p.read_text())]
    if not found:
        sys.exit('news.py: no ?v= cache versions found')
    version = max(found) + 1
    for path in pages():
        path.write_text(VERSION.sub(lambda m: f'{m.group(1)}{version}', path.read_text()))
    print(f'news.py: CSS and JS links now ?v={version}')


class Checker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.refs, self.ids, self.text = [], [], [], set(), []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if attrs.get(key):
                self.refs.append(attrs[key])
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append(f'line {self.getpos()[0]}: </{tag}> does not close '
                               f'{"<" + self.stack[-1][0] + ">" if self.stack else "anything"}')
            return
        self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


def check():
    errors, warnings, ids, refs, rails, stamps = [], [], {}, [], {}, {}
    for path in pages():
        text = path.read_text()
        c = Checker()
        c.feed(text)
        errors += [f'{path.name} {e}' for e in c.errors]
        errors += [f'{path.name}: <{t}> from line {n} is never closed' for t, n in c.stack]
        ids[path.name] = c.ids
        refs += [(path, r) for r in c.refs]
        m = RAIL.search(text)
        if m:
            rails[path.name] = m.group(2).replace('href="/', 'href="')
        else:
            errors.append(f'{path.name}: no news box')
        s = STAMP.search(text)
        stamps[path.name] = s.group(0) if s else None
        if 'class="hand"' in text:
            warnings.append(f'{path.name}: a placeholder (class="hand") is still on the page')
        visible = ' '.join(c.text).lower()
        for word in HYPE:
            if re.search(r'\b' + re.escape(word) + r'\b', visible):
                warnings.append(f'{path.name}: "{word}" reads like hype; say what happened instead')
    for name, rail in rails.items():
        if rail != rails.get('index.html'):
            errors.append(f'{name}: news box differs from index.html; run news.py sync')
    if len(set(stamps.values())) > 1:
        errors.append('Last updated differs between pages; run news.py stamp')
    try:
        posts = master_posts()
        if [p[0] for p in posts] != sorted((p[0] for p in posts), reverse=True):
            errors.append('index.html: news is not newest first; run news.py sync')
        if posts and stamps.get('index.html'):
            stamped = re.sub(r'<[^>]+>', '', stamps['index.html']).split(': ')[1]
            if posts[0][0] > dt.datetime.strptime(stamped, '%d %B %Y').date():
                errors.append('the newest post is later than Last updated; run news.py stamp')
    except SystemExit as e:
        errors.append(str(e))
    versions = {v for p in pages() for _, v in VERSION.findall(p.read_text())}
    if len(versions) > 1:
        errors.append(f'pages load different cache versions {sorted(versions)}; run news.py bust')
    for path, ref in refs:
        if re.match(r'(https?:|mailto:|data:)', ref) or ref.startswith('#') and ref[1:] in ids[path.name]:
            continue
        target, _, frag = ref.partition('#')
        target = target.split('?')[0]
        if not target:
            errors.append(f'{path.name}: #{frag} has no matching id')
            continue
        file = ROOT / target.lstrip('/')
        if not file.exists():
            errors.append(f'{path.name}: {ref} does not exist')
        elif frag and file.suffix == '.html' and frag not in ids.get(file.name, set()):
            errors.append(f'{path.name}: {ref} points at a missing id')
    for w in warnings:
        print(f'warning: {w}')
    for e in errors:
        print(f'error: {e}')
    print(f'news.py: checked {len(pages())} pages, {len(errors)} errors, {len(warnings)} warnings')
    return 1 if errors else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('post', help='add a news post to the top of the rail, then stamp and sync')
    p.add_argument('html', help='the post, one or two sentences; inline HTML such as links is fine')
    p.add_argument('--date', help='YYYY-MM-DD, default today')
    for name, text in (('sync', 'copy the home page news box to every page'),
                       ('stamp', 'set Last updated on every page')):
        s = sub.add_parser(name, help=text)
        s.add_argument('--date', help='YYYY-MM-DD, default today')
    sub.add_parser('bust', help='bump the ?v= cache version on CSS and JS links')
    sub.add_parser('check', help='look for broken links, drift between pages and hype words')
    args = ap.parse_args()

    if args.cmd == 'post':
        day = parse_date(args.date)
        body = args.html.strip()
        if not body.startswith('<p>'):
            body = f'<p>{body}</p>'
        sync(day, [(day, body)] + master_posts())
        stamp(day)
    elif args.cmd == 'sync':
        sync(parse_date(args.date))
    elif args.cmd == 'stamp':
        stamp(parse_date(args.date))
    elif args.cmd == 'bust':
        bust()
    else:
        sys.exit(check())


if __name__ == '__main__':
    main()
