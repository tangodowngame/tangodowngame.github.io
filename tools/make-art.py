#!/usr/bin/env python3
"""Draws the site's pixel artwork (banner, 88x31 buttons, favicon) as small SVG files.

Run from the repository root: python3 tools/make-art.py
Everything is built from rectangles in the brand palette, apart from the two joke buttons that
carry a small logo (Internet Explorer and GameSpy), taken from tools/art-src and embedded in the SVG.
The pages do not need this script; it exists so the art can be changed without a drawing tool.
"""
import base64
import pathlib

BG = "oklch(0.155 0.020 215)"
SURFACE = "oklch(0.245 0.038 216)"
FG = "oklch(0.945 0.014 210)"
MUTED = "oklch(0.700 0.030 212)"
BORDER = "oklch(0.470 0.072 208)"
ACCENT = "oklch(0.815 0.150 84)"
CHROME = "oklch(0.745 0.095 205)"
HOSTILE = "oklch(0.620 0.210 26)"
GO = "oklch(0.780 0.190 145)"
SINK = "oklch(0.200 0.030 215)"

FONT = {
  "A": "01110 10001 10001 11111 10001 10001 10001",
  "B": "11110 10001 10001 11110 10001 10001 11110",
  "C": "01110 10001 10000 10000 10000 10001 01110",
  "D": "11110 10001 10001 10001 10001 10001 11110",
  "E": "11111 10000 10000 11110 10000 10000 11111",
  "F": "11111 10000 10000 11110 10000 10000 10000",
  "G": "01110 10001 10000 10111 10001 10001 01111",
  "H": "10001 10001 10001 11111 10001 10001 10001",
  "I": "01110 00100 00100 00100 00100 00100 01110",
  "J": "00111 00010 00010 00010 00010 10010 01100",
  "K": "10001 10010 10100 11000 10100 10010 10001",
  "L": "10000 10000 10000 10000 10000 10000 11111",
  "M": "10001 11011 10101 10101 10001 10001 10001",
  "N": "10001 11001 10101 10011 10001 10001 10001",
  "O": "01110 10001 10001 10001 10001 10001 01110",
  "P": "11110 10001 10001 11110 10000 10000 10000",
  "Q": "01110 10001 10001 10001 10101 10010 01101",
  "R": "11110 10001 10001 11110 10100 10010 10001",
  "S": "01111 10000 10000 01110 00001 00001 11110",
  "T": "11111 00100 00100 00100 00100 00100 00100",
  "U": "10001 10001 10001 10001 10001 10001 01110",
  "V": "10001 10001 10001 10001 10001 01010 00100",
  "W": "10001 10001 10001 10101 10101 11011 10001",
  "X": "10001 10001 01010 00100 01010 10001 10001",
  "Y": "10001 10001 01010 00100 00100 00100 00100",
  "Z": "11111 00001 00010 00100 01000 10000 11111",
  "0": "01110 10001 10011 10101 11001 10001 01110",
  "1": "00100 01100 00100 00100 00100 00100 01110",
  "2": "01110 10001 00001 00010 00100 01000 11111",
  "3": "11110 00001 00001 01110 00001 00001 11110",
  "4": "00010 00110 01010 10010 11111 00010 00010",
  "5": "11111 10000 11110 00001 00001 10001 01110",
  "6": "00110 01000 10000 11110 10001 10001 01110",
  "7": "11111 00001 00010 00100 01000 01000 01000",
  "8": "01110 10001 10001 01110 10001 10001 01110",
  "9": "01110 10001 10001 01111 00001 00010 01100",
  ".": "00000 00000 00000 00000 00000 00000 00100",
  "-": "00000 00000 00000 11111 00000 00000 00000",
  "/": "00001 00001 00010 00100 01000 10000 10000",
  "+": "00000 00100 00100 11111 00100 00100 00000",
  "x": "00000 00000 10001 01010 00100 01010 10001",
  ":": "00000 00100 00100 00000 00100 00100 00000",
  " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text_width(text, scale):
  return len(text) * 6 * scale - scale


def text(s, x, y, scale, colour):
  """One path of unit squares per string, so a line of text is a single element."""
  parts = []
  for i, ch in enumerate(s):
    rows = FONT[ch].split()
    for r, row in enumerate(rows):
      for c, bit in enumerate(row):
        if bit == "1":
          px = x + (i * 6 + c) * scale
          py = y + r * scale
          parts.append(f"M{px} {py}h{scale}v{scale}h-{scale}z")
  return f'<path fill="{colour}" d="{"".join(parts)}"/>'


def svg(w, h, body, title, style=""):
  css = f"<style>{style}</style>" if style else ""
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
          f'shape-rendering="crispEdges" role="img" aria-label="{title}"><title>{title}</title>{css}{body}</svg>\n')


# The logo: a rifle sight (one ring, four ticks) round a stencilled TD, drawn on a 256 grid.
# One ink, no effects, so it holds from a 16 px favicon up. Hex inks so any renderer can read them.
LOGO_AMBER = "#F0B939"   # the accent token
LOGO_DARK = "#030E11"    # the background token, for light grounds
LOGO_BG = "#030E11"


def logo_body(ink):
  return (f'<g fill="{ink}" shape-rendering="geometricPrecision">'
          f'<g class="xh"><circle cx="128" cy="128" r="104" fill="none" stroke="{ink}" stroke-width="14"/>'
          '<rect x="122" y="6" width="12" height="44"/><rect x="122" y="206" width="12" height="44"/>'
          '<rect x="6" y="122" width="44" height="12"/><rect x="206" y="122" width="44" height="12"/></g>'
          '<rect x="60" y="78" width="60" height="20"/><rect x="79" y="102" width="22" height="76"/>'
          '<rect x="132" y="78" width="20" height="100"/>'
          '<path d="M156 78H158A38 50 0 0 1 158 178H156V156H158A16 28 0 0 0 158 100H156Z"/>'
          '</g>')


def logo_svg(ink, size, title, ground=None):
  back = f'<rect width="256" height="256" rx="40" fill="{ground}"/>' if ground else ""
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 256 256" '
          f'role="img" aria-label="{title}"><title>{title}</title>{back}{logo_body(ink)}</svg>\n')


# The banner moves with CSS inside the SVG: no script, and an <img> still plays it. A bar sweeps
# left to right every six seconds and each column of graticule dots lights as it passes; two
# contacts step across the empty middle, and the sight round the logo slowly tightens and relaxes. The motion stops for anyone who asks for less of it.
BANNER_STYLE = (
  "@keyframes lit{0%{fill:%(chrome)s;opacity:1}6%{fill:%(chrome)s;opacity:1}16%{fill:%(border)s;opacity:.55}"
  "100%{fill:%(border)s;opacity:.55}}"
  "@keyframes bar{0%{transform:translateX(0);opacity:.2}49%{transform:translateX(784px);opacity:.2}"
  "50%{transform:translateX(800px);opacity:0}100%{transform:translateX(800px);opacity:0}}"
  "@keyframes patrol{from{transform:translateX(0)}to{transform:translateX(120px)}}"
  ".w{animation:lit 6s linear infinite}"
  ".bar{animation:bar 6s linear infinite}"
  ".p1{animation:patrol 9s steps(15) infinite alternate}"
  ".p2{animation:patrol 12s steps(15) infinite alternate-reverse}"
  "@keyframes aim{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(.95);opacity:.8}}"
  ".xh{transform-box:fill-box;transform-origin:center;animation:aim 5s ease-in-out infinite}"
  "@media (prefers-reduced-motion:reduce){.w,.bar,.p1,.p2,.xh{animation:none}.bar{opacity:0}}"
)


def banner():
  w, h = 800, 120
  b = [f'<rect width="{w}" height="{h}" fill="{BG}"/>']
  # horizontal bands, coarser towards the bottom, like an early palette gradient
  for i, (y, hh) in enumerate([(0, 0), (60, 12), (84, 12), (100, 10), (112, 8)]):
    if hh:
      b.append(f'<rect y="{y}" width="{w}" height="{hh}" fill="{SINK}" opacity="{0.35 + 0.15 * i:.2f}"/>')
  # graticule: pixel dots on a 16 px grid, one path per column so each can light in turn
  for c, x in enumerate(range(8, w, 16)):
    col = "".join(f"M{x} {y}h2v2h-2z" for y in range(8, h, 16))
    b.append(f'<path class="w" style="animation-delay:{x * 0.00375:.3f}s" fill="{BORDER}" opacity="0.55" d="{col}"/>')
  b.append(f'<rect class="bar" x="-3" width="3" height="{h}" fill="{CHROME}"/>')
  # two contacts crossing the gap between the title and the logo
  b.append(f'<rect class="p1" x="500" y="30" width="6" height="6" fill="{ACCENT}"/>')
  b.append(f'<rect class="p2" x="500" y="78" width="6" height="6" fill="{GO}"/>')
  # title
  b.append(text("TANGO", 28, 26, 8, FG))
  b.append(text("DOWN", 292, 26, 8, FG))
  b.append(f'<rect x="28" y="90" width="{292 - 28 + text_width("DOWN", 8)}" height="2" fill="{BORDER}"/>')
  # the logo, right side
  b.append(f'<g transform="translate(648 6) scale({108 / 256})">{logo_body(ACCENT)}</g>')
  # scanlines
  lines = "".join(f"M0 {y}h{w}v1h-{w}z" for y in range(0, h, 3))
  b.append(f'<path fill="{BG}" opacity="0.28" d="{lines}"/>')
  # bevelled edge
  b.append(f'<rect width="{w}" height="2" fill="{CHROME}" opacity="0.5"/><rect y="{h - 2}" width="{w}" height="2" fill="{BG}"/>')
  style = BANNER_STYLE.replace("%(chrome)s", CHROME).replace("%(border)s", BORDER)
  return svg(w, h, "".join(b), "Tango Down", style)


def button(line1, line2, colour2, title, logo=None):
  """An 88x31 button. With a logo (file name in tools/art-src, width, height) it sits on the left
  and the two lines of text are centred in what is left."""
  w, h = 88, 31
  b = [f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>',
       f'<rect width="{w}" height="1" fill="{CHROME}"/><rect width="1" height="{h}" fill="{CHROME}"/>',
       f'<rect y="{h - 1}" width="{w}" height="1" fill="{BG}"/><rect x="{w - 1}" width="1" height="{h}" fill="{BG}"/>',
       f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="none" stroke="{BORDER}" stroke-width="1"/>']
  left, right = 4, w - 4
  if logo:
    name, lw, lh = logo
    data = base64.b64encode(pathlib.Path("tools/art-src", name).read_bytes()).decode()
    b.append(f'<image x="{left}" y="{(h - lh) // 2}" width="{lw}" height="{lh}" '
             f'href="data:image/png;base64,{data}"/>')
    left += lw + 3
  b.append(text(line1, left + (right - left - text_width(line1, 1)) // 2, 7, 1, FG))
  b.append(text(line2, left + (right - left - text_width(line2, 1)) // 2, 17, 1, colour2))
  return svg(w, h, "".join(b), title)


# The GitHub mark (Octicons mark-github, 16x16 grid). The star count is HTML text laid over the
# empty second line by css/site.css and js/stars.js, so the picture only carries the logo and "GITHUB".
GITHUB_MARK = ("M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49"
  "-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21"
  " 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08"
  "-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92"
  ".08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 "
  ".21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z")


def github_button():
  w, h = 88, 31
  b = [f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>',
       f'<rect width="{w}" height="1" fill="{CHROME}"/><rect width="1" height="{h}" fill="{CHROME}"/>',
       f'<rect y="{h - 1}" width="{w}" height="1" fill="{BG}"/><rect x="{w - 1}" width="1" height="{h}" fill="{BG}"/>',
       f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="none" stroke="{BORDER}" stroke-width="1"/>',
       f'<path shape-rendering="geometricPrecision" fill="{FG}" transform="translate(5 5.5) scale(1.25)" d="{GITHUB_MARK}"/>']
  left, right = 30, w - 4
  b.append(text("GITHUB", left + (right - left - text_width("GITHUB", 1)) // 2, 7, 1, FG))
  return svg(w, h, "".join(b), "GitHub")


def favicon():
  return logo_svg(LOGO_AMBER, 32, "Tango Down", ground=LOGO_BG)


def main():
  out = pathlib.Path("img")
  out.mkdir(exist_ok=True)
  (out / "banner.svg").write_text(banner())
  buttons = {
    "btn-best-viewed": ("BEST VIEWED", "1024x768", MUTED, "Best viewed at 1024 by 768"),
    "btn-no-trackers": ("NO COOKIES", "NO TRACKERS", GO, "No cookies, no trackers"),
    "btn-hand-made": ("HAND MADE", "HTML + CSS", MUTED, "Hand made HTML and CSS"),
    "btn-ie6": ("WORKS", "GREAT", ACCENT, "Works great on Internet Explorer", ("ie6.png", 24, 23)),
    "btn-gamespy": ("GAMESPY", "SUPPORTED", GO, "GameSpy supported", ("gamespy.png", 23, 20)),
    "btn-y2k": ("Y2K", "COMPLIANT", GO, "Y2K compliant"),
    "btn-construction": ("UNDER", "CONSTRUCTION", ACCENT, "Under construction"),
  }
  for name, (l1, l2, col, title, *logo) in buttons.items():
    (out / f"{name}.svg").write_text(button(l1, l2, col, title, logo[0] if logo else None))
  (out / "btn-github.svg").write_text(github_button())
  (out / "favicon.svg").write_text(favicon())
  (out / "logo.svg").write_text(logo_svg(LOGO_AMBER, 256, "Tango Down logo"))
  (out / "logo-contrast.svg").write_text(logo_svg(LOGO_DARK, 256, "Tango Down logo, for light backgrounds"))


if __name__ == "__main__":
  main()
