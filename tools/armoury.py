#!/usr/bin/env python3
"""Make the armoury page's pictures and its data file from tools/armoury.txt and armoury-facts.txt.

  python3 tools/armoury.py ARMOURY [PROOFS]

ARMOURY is a checkout of the armoury repository. PROOFS holds a folder of review pictures for each gun
(PROOFS/<id>/hero.jpg and so on), made there by tools/proof.py; it is ARMOURY/out/proofs unless given.
The picture called screenshot is the screenshot.png beside the item's build.

Writes img/armoury/<id>/<picture>.jpg (1200 px wide), a small copy of each for the grid and the picture
strip, and js/armoury-data.js. A picture with no source here stays as it was published, so one gun can be
updated without the pictures of all the others; it stops if a picture has neither. Pictures no item uses
any more are removed. Needs macOS, for sips.
"""
import concurrent.futures as cf
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'img' / 'armoury'
KINDS = {'pistols': 'Pistols', 'smgs': 'Submachine guns', 'rifles': 'Rifles', 'marksman': 'Marksman rifles',
         'lmgs': 'Machine guns', 'shotguns': 'Shotguns', 'launchers': 'Launchers', 'grenades': 'Grenades',
         'equipment': 'Equipment', 'armour': 'Armour'}
VIEWS = [('hero', 'Left, from the front'), ('right_hero', 'Right, from the front'),
         ('left', 'Left side'), ('right', 'Right side')]
SIZES = {'': (1200, 65), '-small': (440, 60)}   # suffix: longest side in pixels, JPEG quality


def read(text):
    for block in re.split(r'^# ', text, flags=re.M)[1:]:
        head, *lines = [line.strip() for line in block.strip().splitlines()]
        ident, kind, name, calibre, length, triangles, folder = [f.strip() for f in head.split('|')]
        if kind not in KINDS:
            sys.exit(f'armoury.py: {ident}: no kind called {kind}')
        pics = [('screenshot', name)] if 'only' in lines else [] if 'listed' in lines else list(VIEWS)
        words = []
        for line in lines:
            m = re.match(r'([a-z0-9_/]+): (.+)$', line)
            if m:
                pics.append(m.groups())
            elif line and line not in ('only', 'listed'):
                words.append(line)
        yield dict(id=ident, kind=kind, name=name, calibre=calibre, length=length, triangles=triangles,
                   folder=folder, about=' '.join(words)), pics


def facts(text):
    """The table, history and options of each item, by id."""
    found = {}
    for block in re.split(r'^# ', text, flags=re.M)[1:]:
        ident, *lines = block.strip().splitlines()
        if ident in found:
            sys.exit(f'armoury.py: {ident} is in armoury-facts.txt twice')
        real, fits, prose, article = [], [], [], ''
        for line in lines:
            m = re.match(r'([A-Z][A-Za-z ]{2,20}): (.+)$', line)
            if not m:
                prose.append(line)
            elif m[1] == 'Article':
                article = m[2]
            elif m[1] == 'Fit':
                part, choices = m[2].split(' | ')
                fits.append((part, [re.match(r'(.+?)(?: \(([a-z0-9_/]+)\))?$', c.strip()).groups() for c in choices.split(';')]))
            else:
                real.append(m.groups())
        history = [' '.join(p.split('\n')) for p in re.split(r'\n\s*\n', '\n'.join(prose).strip()) if p]
        found[ident] = dict(real=real, fits=fits, history=history, article=article)
    return found


def shrink(job):
    source, target, size, quality = job
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['sips', '-Z', str(size), '-s', 'format', 'jpeg', '-s', 'formatOptions', str(quality), str(source), '--out', str(target)],
                   check=True, stdout=subprocess.DEVNULL)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    armoury = pathlib.Path(sys.argv[1])
    proofs = pathlib.Path(sys.argv[2]) if len(sys.argv) == 3 else armoury / 'out' / 'proofs'
    items, jobs, wanted, kept = [], [], set(), 0
    more = facts((ROOT / 'tools' / 'armoury-facts.txt').read_text())
    for item, pics in read((ROOT / 'tools' / 'armoury.txt').read_text()):
        item['pics'] = [[name.replace('/', '-'), say] for name, say in pics]
        item.update(more.pop(item['id'], {}))
        names = [name for name, _ in pics]
        for part, choices in item.get('fits', []):
            for n, (say, name) in enumerate(choices):
                if name and name not in names:
                    sys.exit(f'armoury.py: {item["id"]}: {part}: {name} is not one of its pictures')
                choices[n] = [say, names.index(name)] if name else [say]
        for name in names:
            # "m16a4/hero" is a picture from another folder: a version of the gun with a build of its own.
            folder, _, file = name.rpartition('/')
            source = armoury / item['folder'] / 'screenshot.png' if name == 'screenshot' else proofs / (folder or item['id']) / f'{file}.jpg'
            stem = OUT / item['id'] / name.replace('/', '-')
            targets = [(stem.with_name(stem.name + suffix + '.jpg'), *size) for suffix, size in SIZES.items()]
            wanted |= {target[0] for target in targets}
            if source.exists():
                jobs += [(source, *target) for target in targets]
            elif all(target[0].exists() for target in targets):
                kept += 1
            else:
                sys.exit(f'armoury.py: {item["id"]}: no picture at {source}')
        items.append(item)
    if more:
        sys.exit(f'armoury.py: armoury-facts.txt has items armoury.txt does not: {", ".join(more)}')
    with cf.ThreadPoolExecutor(4) as pool:
        list(pool.map(shrink, jobs))
    for old in set(OUT.glob('*/*.jpg')) - wanted:
        old.unlink()
    data = json.dumps({'kinds': KINDS, 'items': items}, ensure_ascii=False, indent=1)
    (ROOT / 'js' / 'armoury-data.js').write_text(
        f'/* Written by tools/armoury.py from tools/armoury.txt and tools/armoury-facts.txt. Edit those, not this. */\nwindow.ARMOURY = {data}\n')
    size = sum(p.stat().st_size for p in wanted) / 1e6
    print(f'armoury.py: {len(items)} items, {len(wanted) // len(SIZES)} pictures, {size:.1f} MB; {kept} kept as published')


if __name__ == '__main__':
    main()
