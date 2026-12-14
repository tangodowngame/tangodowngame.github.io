#!/usr/bin/env python3
"""Draws the itch.io page banner: the logo and the name on the site's dark ground, fading into
the squad stacked up on the estancia's door at dusk.

Run from the repository root: python3 tools/itch-banner.py
Writes img/itch-banner.png (960 by 320; itch.io shows banners up to 960 wide). The lettering,
logo and palette come from tools/make-art.py; tools/ItchBanner.java (JBang) lays them over the
screenshot, because headless Chrome is blocked on the owner's Mac.
"""
import importlib.util
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOT = ROOT / "img" / "shot-stack-dusk.jpg"   # 1600 by 900
OUT = ROOT / "img" / "itch-banner.png"
W, H = 960, 320
# The part of the shot with the stack and the door, scaled to the banner's height and drawn
# against the right edge; the left third is the dark ground the name sits on.
CROP = (480, 230, 1120, 560)            # x, y, width, height in the shot
DEST_X = W - round(CROP[2] * H / CROP[3])

spec = importlib.util.spec_from_file_location("make_art", ROOT / "tools" / "make-art.py")
art = importlib.util.module_from_spec(spec)
spec.loader.exec_module(art)

# Hex, because JSVG does not read oklch(); these are the brand tokens as make-art.py gives them.
BG, FG, MUTED, BORDER, ACCENT, CHROME = "#030E11", "#E3F0F2", "#8AA4A9", "#1A6670", "#F0B939", "#59BEC9"


def overlay():
  b = [
    '<defs><linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">'
    f'<stop offset="0" stop-color="{BG}" stop-opacity="1"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="floor" x1="0" x2="0" y1="0" y2="1">'
    f'<stop offset="0.6" stop-color="{BG}" stop-opacity="0"/>'
    f'<stop offset="1" stop-color="{BG}" stop-opacity="0.55"/></linearGradient></defs>',
    f'<rect width="{DEST_X}" height="{H}" fill="{BG}"/>',
    f'<rect x="{DEST_X}" width="150" height="{H}" fill="url(#fade)"/>',
    f'<rect width="{W}" height="{H}" fill="url(#floor)"/>',
  ]
  # the site banner's graticule, still, under the lettering only
  dots = "".join(f"M{x} {y}h2v2h-2z" for x in range(8, DEST_X, 16) for y in range(8, H, 16))
  b.append(f'<path fill="{BORDER}" opacity="0.45" d="{dots}"/>')
  b.append(f'<g transform="translate(30 26) scale({100 / 256})">{art.logo_body(ACCENT)}</g>')
  b.append(art.text("TANGO", 30, 146, 7, FG))
  b.append(art.text("DOWN", 30, 204, 7, FG))
  b.append(f'<rect x="30" y="264" width="{art.text_width("TANGO", 7)}" height="2" fill="{BORDER}"/>')
  b.append(art.text("TACTICAL SHOOTER - DEMO", 30, 278, 2, MUTED))
  # scanlines and the bevelled edge, as on the site banner
  lines = "".join(f"M0 {y}h{W}v1h-{W}z" for y in range(0, H, 3))
  b.append(f'<path fill="{BG}" opacity="0.18" d="{lines}"/>')
  b.append(f'<rect width="{W}" height="2" fill="{CHROME}" opacity="0.5"/>'
           f'<rect y="{H - 2}" width="{W}" height="2" fill="{BG}"/>')
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
          + "".join(b) + "</svg>\n")


def main():
  with tempfile.TemporaryDirectory() as tmp:
    svg = pathlib.Path(tmp) / "overlay.svg"
    svg.write_text(overlay(), encoding="utf-8")
    subprocess.run(["jbang", "--quiet", str(ROOT / "tools" / "ItchBanner.java"), str(SHOT), str(svg),
                    str(OUT), str(W), str(H), *map(str, CROP), str(DEST_X)], check=True)
  print(f"wrote {OUT.relative_to(ROOT)} ({W} by {H})")


if __name__ == "__main__":
  main()
