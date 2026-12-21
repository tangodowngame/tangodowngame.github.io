#!/usr/bin/env python3
"""Exports the Tango Down logo as PNG and JPEG files for profile pictures, stores and press.

Run from the repository root after tools/make-art.py: python3 tools/export-logos.py

The logo is drawn by make-art.py; this script only renders it at larger sizes, using headless
Google Chrome, because nothing else on the machine draws SVG reliably. Files go to img/logo/:

  logo-<size>.png             amber logo, transparent background
  logo-contrast-<size>.png    dark logo, transparent background, for light pages
  logo-on-dark-<size>.png/jpg amber logo on the site's dark ground, square, for profile pictures
  logo-on-light-<size>.png/jpg dark logo on white, square

The squares leave a margin round the sight so sites that crop profile pictures to a circle
do not cut off the ticks.
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = pathlib.Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
SIZES = (512, 1024, 2048)
MARGIN = 0.12      # share of the square left clear on each side for the ground variants
JPEG_QUALITY = 92
WHITE = '#FFFFFF'

spec = importlib.util.spec_from_file_location('make_art', ROOT / 'tools' / 'make-art.py')
art = importlib.util.module_from_spec(spec)
spec.loader.exec_module(art)


def logo(ink, ground=None):
    """An SVG of the logo filling a 256 square, with an optional solid square ground and margin."""
    if ground is None:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="100%" height="100%">'
                f'{art.logo_body(ink)}</svg>')
    scale = 1 - 2 * MARGIN
    offset = 256 * MARGIN
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="100%" height="100%">'
            f'<rect width="256" height="256" fill="{ground}"/>'
            f'<g transform="translate({offset} {offset}) scale({scale})">{art.logo_body(ink)}</g></svg>')


def render(svg, size, out, work):
    page = work / f'{out.stem}.html'
    page.write_text('<!doctype html><html><head><style>html,body{margin:0;background:transparent;overflow:hidden}'
                    f'svg{{display:block;width:{size}px;height:{size}px}}</style></head><body>{svg}</body></html>')
    subprocess.run([str(CHROME), '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--force-device-scale-factor=1', '--default-background-color=00000000',
                    f'--window-size={size},{size}', f'--screenshot={out}', page.as_uri()],
                   check=True, capture_output=True)


def to_jpeg(png):
    jpg = png.with_suffix('.jpg')
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(JPEG_QUALITY), str(png),
                    '--out', str(jpg)], check=True, capture_output=True)


def main():
    if not CHROME.exists():
        sys.exit(f'export-logos.py: needs Google Chrome at {CHROME}')
    out = ROOT / 'img' / 'logo'
    out.mkdir(parents=True, exist_ok=True)
    sets = {
        'logo': (logo(art.LOGO_AMBER), False),
        'logo-contrast': (logo(art.LOGO_DARK), False),
        'logo-on-dark': (logo(art.LOGO_AMBER, art.LOGO_BG), True),
        'logo-on-light': (logo(art.LOGO_DARK, WHITE), True),
    }
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        for name, (svg, jpeg) in sets.items():
            for size in SIZES:
                png = out / f'{name}-{size}.png'
                render(svg, size, png, work)
                if jpeg:
                    to_jpeg(png)
                print(f'export-logos.py: {png.relative_to(ROOT)}' + (' and .jpg' if jpeg else ''))


if __name__ == '__main__':
    main()
