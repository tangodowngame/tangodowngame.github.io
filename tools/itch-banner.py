#!/usr/bin/env python3
"""Draws the itch.io page art from the squad stacked up on the estancia's door at dusk:

  img/itch-banner.png  960 by 320, the page banner: logo and name on the dark ground,
                       fading into the shot (itch.io shows banners up to 960 wide)
  img/itch-cover.png   630 by 500, the cover itch.io links the game with: the shot full
                       bleed, the logo and name across a darkened foot (minimum 315 by 250)

Run from the repository root: python3 tools/itch-banner.py
The lettering, logo and palette come from tools/make-art.py; tools/ItchBanner.java (JBang) lays
them over the screenshot, because headless Chrome is blocked on the owner's Mac.
"""
import importlib.util
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOT = ROOT / "img" / "shot-stack-dusk.jpg"   # 1600 by 900

spec = importlib.util.spec_from_file_location("make_art", ROOT / "tools" / "make-art.py")
art = importlib.util.module_from_spec(spec)
spec.loader.exec_module(art)

# Hex, because JSVG does not read oklch(); these are the brand tokens as make-art.py gives them.
BG, FG, MUTED, BORDER, ACCENT, CHROME = "#030E11", "#E3F0F2", "#8AA4A9", "#1A6670", "#F0B939", "#59BEC9"


def finish(w, h, body):
  """Scanlines and the bevelled edge, as on the site banner, round an overlay's body."""
  lines = "".join(f"M0 {y}h{w}v1h-{w}z" for y in range(0, h, 3))
  body.append(f'<path fill="{BG}" opacity="0.18" d="{lines}"/>')
  body.append(f'<rect width="{w}" height="2" fill="{CHROME}" opacity="0.5"/>'
              f'<rect y="{h - 2}" width="{w}" height="2" fill="{BG}"/>')
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
          + "".join(body) + "</svg>\n")


def banner(w, h, dest_x):
  b = [
    '<defs><linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">'
    f'<stop offset="0" stop-color="{BG}" stop-opacity="1"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="floor" x1="0" x2="0" y1="0" y2="1">'
    f'<stop offset="0.6" stop-color="{BG}" stop-opacity="0"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0.55"/></linearGradient></defs>',
    f'<rect width="{dest_x}" height="{h}" fill="{BG}"/>',
    f'<rect x="{dest_x}" width="150" height="{h}" fill="url(#fade)"/>',
    f'<rect width="{w}" height="{h}" fill="url(#floor)"/>',
  ]
  # the site banner's graticule, still, under the lettering only
  dots = "".join(f"M{x} {y}h2v2h-2z" for x in range(8, dest_x, 16) for y in range(8, h, 16))
  b.append(f'<path fill="{BORDER}" opacity="0.45" d="{dots}"/>')
  b.append(f'<g transform="translate(30 26) scale({100 / 256})">{art.logo_body(ACCENT)}</g>')
  b.append(art.text("TANGO", 30, 146, 7, FG))
  b.append(art.text("DOWN", 30, 204, 7, FG))
  b.append(f'<rect x="30" y="264" width="{art.text_width("TANGO", 7)}" height="2" fill="{BORDER}"/>')
  b.append(art.text("TACTICAL SHOOTER - DEMO", 30, 278, 2, MUTED))
  return finish(w, h, b)


def cover(w, h, _dest_x):
  # Read at half size in itch's listings, so the name is big and sits on a dark foot.
  logo, scale = 104, 6
  name_w = art.text_width("TANGO DOWN", scale)
  left = (w - (logo + 18 + name_w)) // 2
  top = h - 128
  b = [
    '<defs><linearGradient id="foot" x1="0" x2="0" y1="0" y2="1">'
    f'<stop offset="0" stop-color="{BG}" stop-opacity="0"/>'
    f'<stop offset="0.45" stop-color="{BG}" stop-opacity="0.82"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0.96"/></linearGradient></defs>',
    f'<rect y="{h - 200}" width="{w}" height="200" fill="url(#foot)"/>',
  ]
  b.append(f'<g transform="translate({left} {top}) scale({logo / 256})">{art.logo_body(ACCENT)}</g>')
  name_x = left + logo + 18
  b.append(art.text("TANGO DOWN", name_x, top + (logo - 7 * scale) // 2 - 8, scale, FG))
  b.append(f'<rect x="{name_x}" y="{top + 72}" width="{name_w}" height="2" fill="{BORDER}"/>')
  b.append(art.text("TACTICAL SHOOTER - DEMO", name_x, top + 84, 2, MUTED))
  return finish(w, h, b)


def thumbnail(w, h, _dest_x):
  """The stack on the left, the name over the darkened door on the right, read at phone size."""
  margin, scale = 64, 14
  b = [
    '<defs><linearGradient id="door" x1="0" x2="1" y1="0" y2="0">'
    f'<stop offset="0" stop-color="{BG}" stop-opacity="0"/>'
    f'<stop offset="0.45" stop-color="{BG}" stop-opacity="0.78"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0.9"/></linearGradient></defs>',
    f'<rect x="{w - 560}" width="560" height="{h}" fill="url(#door)"/>',
  ]
  right = w - margin
  logo = 150
  b.append(f'<g transform="translate({right - logo} {margin}) scale({logo / 256})">{art.logo_body(ACCENT)}</g>')
  for word, y in (("TANGO", 268), ("DOWN", 384)):
    b.append(art.text(word, right - art.text_width(word, scale), y, scale, FG))
  tag = "TACTICAL SHOOTER - DEMO"
  tag_w = art.text_width(tag, 3)
  b.append(f'<rect x="{right - tag_w}" y="{502}" width="{tag_w}" height="3" fill="{BORDER}"/>')
  b.append(art.text(tag, right - tag_w, 520, 3, MUTED))
  return finish(w, h, b)


# name, size, crop of the shot (x, y, width, height), overlay
ART = [
  ("itch-banner.png", (960, 320), (480, 230, 1120, 560), banner),
  ("itch-cover.png", (630, 500), (560, 150, 945, 750), cover),
  ("youtube-thumbnail.png", (1280, 720), (0, 0, 1600, 900), thumbnail),
]


def main():
  with tempfile.TemporaryDirectory() as tmp:
    for name, (w, h), crop, draw in ART:
      dest_x = w - round(crop[2] * h / crop[3])
      svg = pathlib.Path(tmp) / f"{name}.svg"
      svg.write_text(draw(w, h, dest_x), encoding="utf-8")
      out = ROOT / "img" / name
      subprocess.run(["jbang", "--quiet", str(ROOT / "tools" / "ItchBanner.java"), str(SHOT), str(svg),
                      str(out), str(w), str(h), *map(str, crop), str(dest_x)], check=True)
      print(f"wrote {out.relative_to(ROOT)} ({w} by {h})")


if __name__ == "__main__":
  main()
