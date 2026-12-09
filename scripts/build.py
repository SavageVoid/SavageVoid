"""Render the profile SVGs (light and dark) and README.md.

Standard library only. Inputs: data/profile.json (hand-written content) and
data/live.json (written by fetch.py). Outputs: assets/*.svg and README.md.
"""

import datetime as dt
import hashlib
import json
import math
import pathlib
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROFILE = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
LIVE = json.loads((ROOT / "data" / "live.json").read_text(encoding="utf-8"))
W = 900
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# --------------------------------------------------------------------------- themes
THEMES = {
    "dark": dict(
        bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e",
        accent="#3fb950", accent2="#56d364", grid0="#1c2128", grid=["#0e4429", "#006d32", "#26a641", "#39d353"],
        chip="#21262d",
        wall="#1a2033", wall2="#1f2640", floor="#3d2818", floor2="#4a3020", floorline="#2c1c10",
        sky="#0b1535", sky2="#13214d", frame="#5a6478", sill="#454d5e",
        desk="#6b4429", desk2="#553419", screen="#0a0f0a", screentext="#4ade80", bezel="#2d333b",
        sign="#e6edf3", signtext="#161b22", lampglow="#ffd166", cat="#e8a45a", cat2="#c7803c",
        shelf="#6b4429", plant="#3fb950", plant2="#2b8a3e", pot="#b5562b", rug="#2a3150",
    ),
    "light": dict(
        bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e",
        accent="#1a7f37", accent2="#2da44e", grid0="#ebedf0", grid=["#9be9a8", "#40c463", "#30a14e", "#216e39"],
        chip="#eaeef2",
        wall="#efe6d6", wall2="#e8dcc8", floor="#b98457", floor2="#c99466", floorline="#9a6a42",
        sky="#8fd3ff", sky2="#b5e3ff", frame="#ffffff", sill="#d8cbb5",
        desk="#8a5a36", desk2="#6f4527", screen="#0d1b12", screentext="#4ade80", bezel="#3a3f47",
        sign="#1f2328", signtext="#f6f8fa", lampglow="#ffd166", cat="#e8a45a", cat2="#c7803c",
        shelf="#8a5a36", plant="#2da44e", plant2="#1a7f37", pot="#c2622f", rug="#c9b8e8",
    ),
}

# --------------------------------------------------------------------------- pixel font (5x7)
GLYPHS = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#####", "   # ", "  #  ", "   # ", "    #", "#   #", " ### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": ["  ## ", " #   ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "   # ", " ##  "],
    " ": ["     "] * 7,
    "-": ["     ", "     ", "     ", " ### ", "     ", "     ", "     "],
    "_": ["     ", "     ", "     ", "     ", "     ", "     ", "#####"],
    ".": ["     ", "     ", "     ", "     ", "     ", "     ", "  #  "],
    ":": ["     ", "  #  ", "     ", "     ", "     ", "  #  ", "     "],
    "/": ["    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "],
    ">": ["#    ", " #   ", "  #  ", "   # ", "  #  ", " #   ", "#    "],
    "+": ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "],
    "%": ["##  #", "##  #", "   # ", "  #  ", " #   ", "#  ##", "#  ##"],
    "*": ["  #  ", "  #  ", "#####", " ### ", " ### ", "## ##", "#   #"],
    "@": [" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ####"],
}


def ptext(text, x, y, s, fill, anchor="start", extra=""):
    """Pixel text as one <path>. s = size of one font pixel."""
    text = text.upper()
    width = (len(text) * 6 - 1) * s
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    d = []
    for i, ch in enumerate(text):
        rows = GLYPHS.get(ch, GLYPHS[" "])
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "#":
                    start = c
                    while c < 5 and row[c] == "#":
                        c += 1
                    d.append(f"M{x + (i * 6 + start) * s:g} {y + r * s:g}h{(c - start) * s:g}v{s:g}h{-(c - start) * s:g}z")
                else:
                    c += 1
    return f'<path d="{"".join(d)}" fill="{fill}" {extra}/>'


def ptext_width(text, s):
    return (len(text) * 6 - 1) * s


def r(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def t(x, y, text, size, fill, family=MONO, weight=400, anchor="start", extra=""):
    return (f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(text)}</text>')


def svg(w, h, body, title, css=""):
    style = ("<style>" + css +
             "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}" shape-rendering="crispEdges">'
            f"<title>{escape(title)}</title>{style}{body}</svg>\n")


def panel(w, h, c, rx=10):
    return (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{c["panel"]}" '
            f'stroke="{c["border"]}" shape-rendering="geometricPrecision"/>')


def clip(text, n):
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


def write(name, theme, content):
    (ASSETS / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")


# --------------------------------------------------------------------------- hero
def hero(theme):
    c = THEMES[theme]
    H = 360
    b = []
    # wall with vertical stripes
    b.append(r(0, 0, W, 270, c["wall"]))
    for x in range(0, W, 36):
        b.append(r(x, 0, 18, 270, c["wall2"]))
    # floor planks
    b.append(r(0, 270, W, 90, c["floor"]))
    for i, y in enumerate(range(270, 360, 18)):
        b.append(r(0, y, W, 2, c["floorline"]))
        off = (i % 2) * 60
        for x in range(off, W, 120):
            b.append(r(x, y, 2, 18, c["floorline"]))
            b.append(r(x + 2, y + 2, 56, 4, c["floor2"]))
    b.append(r(0, 266, W, 6, c["desk2"]))  # skirting board

    # window
    wx, wy, ww, wh = 44, 36, 196, 140
    b.append(r(wx - 8, wy - 8, ww + 16, wh + 16, c["frame"]))
    b.append(r(wx, wy, ww, wh, c["sky"]))
    b.append(r(wx, wy + wh * 0.55, ww, wh * 0.45, c["sky2"]))
    if theme == "dark":
        for sx, sy in [(64, 52), (150, 48), (206, 70), (98, 92), (180, 110), (72, 126), (222, 140), (126, 150)]:
            b.append(r(sx, sy, 3, 3, "#e6edf3", 'class="tw"'))
        for mx_, my_, mw_ in [(200, 48, 12), (196, 52, 8), (194, 56, 6), (194, 62, 6), (196, 68, 8), (200, 72, 12)]:
            b.append(r(mx_, my_, mw_, 4, "#f4f1de"))  # crescent moon
    else:
        b.append(r(190, 50, 26, 26, "#ffd166"))
        b.append(r(194, 46, 18, 34, "#ffd166"))
        b.append(r(186, 54, 34, 18, "#ffd166"))
        cloud = '<g class="cl">' + r(70, 96, 54, 14, "#ffffff") + r(80, 86, 30, 12, "#ffffff") + "</g>"
        b.append(cloud)
    b.append(r(wx + ww / 2 - 4, wy, 8, wh, c["frame"]))
    b.append(r(wx, wy + wh / 2 - 4, ww, 8, c["frame"]))
    b.append(r(wx - 16, wy + wh + 8, ww + 32, 10, c["sill"]))

    # drone hovering by the window (airmouse)
    d = ['<g class="drone">']
    dx, dy = 256, 98
    d.append(r(dx, dy + 8, 44, 8, "#3a3f47"))
    d.append(r(dx + 14, dy + 4, 16, 16, "#2d333b"))
    d.append(r(dx - 6, dy + 4, 16, 3, "#8b949e"))
    d.append(r(dx + 34, dy + 4, 16, 3, "#8b949e"))
    d.append(r(dx + 2, dy + 7, 3, 6, "#3a3f47"))
    d.append(r(dx + 39, dy + 7, 3, 6, "#3a3f47"))
    d.append(r(dx + 20, dy + 20, 4, 4, "#1f2328"))
    d.append(r(dx + 20, dy + 9, 4, 4, c["accent2"], 'class="led"'))
    d.append("</g>")
    b.extend(d)

    # name sign
    name = PROFILE["name"].upper()
    s = 4
    nw = ptext_width(name, s)
    sx = 450 - nw / 2 - 18
    b.append(r(sx - 4, 26, nw + 44, 52, c["border"]))
    b.append(r(sx, 30, nw + 36, 44, c["sign"]))
    b.append(ptext(name, 450, 38, s, c["signtext"], anchor="middle"))
    b.append(r(sx + 10, 22, 4, 8, c["border"]))
    b.append(r(sx + nw + 22, 22, 4, 8, c["border"]))

    # clock (shows the last refresh time, IST)
    upd = dt.datetime.strptime(LIVE["updated"], "%Y-%m-%dT%H:%M:%SZ") + dt.timedelta(hours=5, minutes=30)
    cx, cy = 820, 56
    b.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="{c["border"]}"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="#f6f1e1"/>')
    for k in range(12):
        a = k * math.pi / 6
        b.append(r(cx + 16 * math.sin(a) - 1, cy - 16 * math.cos(a) - 1, 2, 2, "#57606a"))
    ha = (upd.hour % 12 + upd.minute / 60) * math.pi / 6
    ma = upd.minute * math.pi / 30
    b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + 10 * math.sin(ha):.1f}" y2="{cy - 10 * math.cos(ha):.1f}" '
             f'stroke="#1f2328" stroke-width="3" stroke-linecap="square"/>')
    b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + 15 * math.sin(ma):.1f}" y2="{cy - 15 * math.cos(ma):.1f}" '
             f'stroke="#1f2328" stroke-width="2" stroke-linecap="square"/>')

    # shelves with one book per language
    langs = LIVE.get("languages", [])[:8]
    total = sum(l[2] for l in langs) or 1
    shelf_y = [140, 206]
    for y in shelf_y:
        b.append(r(700, y, 160, 8, c["shelf"]))
        b.append(r(706, y + 8, 6, 10, c["desk2"]))
        b.append(r(848, y + 8, 6, 10, c["desk2"]))
    for i, (lname, color, size) in enumerate(langs):
        row = 0 if i < 4 else 1
        col = i % 4
        share = size / total
        h = 30 + 26 * math.sqrt(share)
        bx = 712 + col * 34
        by = shelf_y[row] - h
        b.append(f'<g><title>{escape(lname)}</title>' + r(bx, by, 24, h, color) +
                 r(bx, by + 6, 24, 3, "#00000033") + r(bx + 4, by + h - 10, 16, 3, "#ffffff55") + "</g>")
    # sticky note: current focus
    now = LIVE.get("now_repo") or ""
    if now:
        b.append(r(596, 108, 84, 64, "#ffe58f", 'class="note"'))
        b.append(r(632, 104, 12, 6, "#e5534b"))
        b.append(ptext("NOW", 638, 116, 2, "#5c4400", anchor="middle"))
        parts = now.replace("_", "-").upper()
        chunks = [ch for seg in parts.split("-") for ch in [seg[i:i + 10] for i in range(0, len(seg), 10)]][:3]
        for k, ln in enumerate(chunks):
            b.append(ptext(ln, 638, 136 + k * 11, 1.2, "#5c4400", anchor="middle"))

    # desk
    b.append(r(250, 214, 400, 12, c["desk"]))
    b.append(r(250, 226, 400, 4, c["desk2"]))
    b.append(r(266, 230, 12, 44, c["desk2"]))
    b.append(r(622, 230, 12, 44, c["desk2"]))
    # monitor with scrolling commits
    mx, my, mw, mh = 340, 92, 230, 116
    b.append(r(mx - 8, my - 8, mw + 16, mh + 16, c["bezel"]))
    b.append(r(mx, my, mw, mh, c["screen"]))
    b.append(r(mx + mw / 2 - 10, my + mh + 8, 20, 10, c["bezel"]))
    b.append(r(mx + mw / 2 - 30, my + mh + 16, 60, 6, c["bezel"]))
    lines = [f"{repo}: {msg}" for repo, msg in LIVE.get("recent_commits", [])] or ["no recent commits"]
    lh = 13
    block = "".join(t(mx + 8, my + 16 + k * lh, clip(ln, 34), 9.5, c["screentext"]) for k, ln in enumerate(lines))
    span = len(lines) * lh
    b.append(f'<clipPath id="scr"><rect x="{mx}" y="{my + 2}" width="{mw}" height="{mh - 4}"/></clipPath>')
    b.append(f'<g clip-path="url(#scr)" shape-rendering="geometricPrecision"><g class="scroll">'
             f'{block}<g transform="translate(0 {span})">{block}</g></g></g>')
    b.append(r(mx, my, mw, 2, "#ffffff10"))
    # lamp
    b.append(r(296, 132, 28, 12, c["lampglow"]))
    b.append(r(306, 144, 6, 70, "#57606a"))
    b.append(r(296, 208, 26, 6, "#57606a"))
    if theme == "dark":
        b.append(f'<polygon points="294,144 326,144 352,214 268,214" fill="{c["lampglow"]}" opacity="0.10" class="glow"/>')
    # mug with steam
    b.append(r(594, 194, 18, 20, "#e6edf3"))
    b.append(r(612, 198, 6, 10, "#e6edf3"))
    b.append(r(596, 196, 14, 4, "#6b4429"))
    b.append('<g class="steam">' + r(598, 180, 3, 8, c["muted"]) + r(604, 172, 3, 8, c["muted"]) + "</g>")
    # keyboard
    b.append(r(400, 208, 110, 6, c["bezel"]))
    # chair
    b.append(r(430, 226, 50, 8, "#2d333b"))
    b.append(r(450, 234, 10, 30, "#2d333b"))
    b.append(r(434, 262, 42, 6, "#2d333b"))
    # plant
    b.append(r(176, 238, 36, 32, c["pot"]))
    b.append(r(172, 234, 44, 8, c["pot"]))
    b.append(r(192, 190, 4, 46, c["plant2"]))
    for lx, ly, lw in [(176, 196, 18), (196, 206, 20), (174, 214, 20), (196, 186, 16), (180, 224, 14)]:
        b.append(r(lx, ly, lw, 7, c["plant"]))
    # rug and cat
    b.append(r(690, 290, 170, 30, c["rug"]))
    b.append('<g class="cat">' + r(730, 280, 56, 20, c["cat"]) + r(778, 270, 22, 22, c["cat"]) +
             r(780, 264, 6, 8, c["cat"]) + r(794, 264, 6, 8, c["cat"]) + r(706, 290, 26, 6, c["cat2"]) +
             r(740, 284, 6, 12, c["cat2"]) + r(756, 284, 6, 12, c["cat2"]) + r(784, 280, 4, 2, "#1f2328") +
             r(792, 280, 4, 2, "#1f2328") + "</g>")
    b.append('<g class="z">' + ptext("Z", 808, 246, 2, c["muted"]) + ptext("Z", 820, 232, 1.5, c["muted"]) + "</g>")

    # caption strip
    b.append(r(0, H - 24, W, 24, "#00000055" if theme == "dark" else "#00000022"))
    b.append(t(16, H - 8, f"github.com/{PROFILE['login']}", 11, "#ffffff", MONO))
    b.append(t(W - 16, H - 8, f"refreshed {LIVE['updated'][:10]}", 11, "#ffffff", MONO, anchor="end"))

    css = (
        f".scroll{{animation:scroll {max(len(lines), 1) * 3}s linear infinite}}"
        f"@keyframes scroll{{to{{transform:translateY(-{span}px)}}}}"
        ".drone{animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-6px)}}"
        ".led{animation:blink 1.2s steps(1) infinite}@keyframes blink{50%{opacity:.15}}"
        ".tw{animation:blink 2.6s steps(1) infinite}.tw:nth-child(odd){animation-delay:1.3s}"
        ".steam{animation:steam 2.4s ease-in-out infinite}@keyframes steam{0%{opacity:0;transform:translateY(6px)}50%{opacity:.8}100%{opacity:0;transform:translateY(-6px)}}"
        ".z{animation:steam 3s ease-in-out infinite}"
        ".cl{animation:drift 14s ease-in-out infinite alternate}@keyframes drift{to{transform:translateX(40px)}}"
        ".glow{animation:glow 4s ease-in-out infinite}@keyframes glow{50%{opacity:.18}}"
    )
    title = f"{PROFILE['name']} ({PROFILE['login']}): pixel studio. The monitor scrolls recent commits; the shelf holds one book per language."
    write("hero", theme, svg(W, H, "".join(b), title, css))


# --------------------------------------------------------------------------- section header
def section(key, label, theme):
    c = THEMES[theme]
    b = [ptext(">", 4, 10, 2.4, c["accent"]), ptext(label, 26, 10, 2.4, c["accent"])]
    x0 = 26 + ptext_width(label, 2.4) + 16
    for x in range(int(x0), W, 12):
        b.append(r(x, 17, 6, 2, c["border"]))
    write(f"sec-{key}", theme, svg(W, 36, "".join(b), label.title()))


# --------------------------------------------------------------------------- link buttons
def buttons(theme):
    c = THEMES[theme]
    out = []
    for key, label in [("github", "GITHUB"), ("linkedin", "LINKEDIN"), ("email", "EMAIL"), ("website", "WEBSITE")]:
        if not PROFILE["links"].get(key):
            continue
        w = ptext_width(label, 2) + 36
        body = (panel(w, 34, c, rx=6) + r(12, 15, 4, 4, c["accent"]) + ptext(label, 24, 10, 2, c["text"]))
        write(f"btn-{key}", theme, svg(w, 34, body, label.title()))
        out.append((key, label))
    return out


# --------------------------------------------------------------------------- stats strip
def stats(theme):
    c = THEMES[theme]
    items = [
        (LIVE["contributions_year"], "CONTRIBUTIONS", f"in {LIVE['updated'][:4]}"),
        (LIVE["commits_12mo"], "COMMITS", "last 12 months"),
        (LIVE["pull_requests"], "PULL REQS", "all time"),
        (LIVE["stars"], "STARS", f"{LIVE['public_repos']} public repos"),
        (f"{LIVE['best_streak']}D", "BEST STREAK", f"current {LIVE['current_streak']}d"),
    ]
    H = 96
    b = [panel(W, H, c)]
    cw = W / len(items)
    for i, (val, label, sub) in enumerate(items):
        x = 24 + i * cw
        if i:
            b.append(r(i * cw, 18, 1, H - 36, c["border"]))
        b.append(ptext(str(val), x, 18, 4, c["text"]))
        b.append(ptext(label, x, 54, 1.6, c["accent"]))
        b.append(t(x, 80, sub, 11, c["muted"], SANS))
    write("stats", theme, svg(W, H, "".join(b), "GitHub statistics"))


# --------------------------------------------------------------------------- project cards
def identicon(seed, x, y, size, c):
    h = hashlib.sha1(seed.encode()).digest()
    cell = size / 7
    hue_col = ["#3fb950", "#58a6ff", "#d29922", "#f778ba", "#a371f7", "#ff7b72"][h[0] % 6]
    out = [r(x, y, size, size, c["chip"])]
    for row in range(5):
        for col in range(3):
            if h[1 + row * 3 + col] % 2:
                for cc in {col, 4 - col}:
                    out.append(r(x + cell * (cc + 1), y + cell * (row + 1), cell, cell, hue_col))
    return "".join(out)


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > n:
            lines.append(cur)
            cur = w_
        else:
            cur = f"{cur} {w_}".strip()
    if cur:
        lines.append(cur)
    return lines


def card(p, theme):
    c = THEMES[theme]
    CW, CH = 440, 176
    b = [panel(CW, CH, c)]
    b.append(identicon(p["repo"], 20, 20, 42, c))
    b.append(t(76, 38, p["title"], 15, c["text"], SANS, 600))
    stars = LIVE.get("repo_stars", {}).get(p["repo"], 0)
    sub = f"github.com/{PROFILE['login']}/{p['repo']}"
    b.append(t(76, 56, clip(sub, 46), 10.5, c["muted"], MONO))
    if stars:
        b.append(ptext(f"* {stars}", CW - 20, 26, 2, c["accent"], anchor="end"))
    for k, ln in enumerate(wrap(p["desc"], 64)[:3]):
        b.append(t(20, 86 + k * 17, ln, 12, c["text"], SANS))
    # fact line
    b.append(r(20, 132, 3, 12, c["accent"]))
    b.append(t(30, 142, clip(p["fact"], 62), 11, c["accent"], MONO))
    # tags
    x = 20
    for tag in p["tags"]:
        tw = len(tag) * 6.3 + 14
        if x + tw > CW - 16:
            break
        b.append(f'<rect x="{x:g}" y="152" width="{tw:g}" height="16" rx="8" fill="{c["chip"]}" shape-rendering="geometricPrecision"/>')
        b.append(t(x + tw / 2, 163.5, tag, 10, c["muted"], SANS, anchor="middle"))
        x += tw + 6
    write(f"card-{p['repo'].lower()}", theme, svg(CW, CH, "".join(b), f"{p['title']}: {p['desc']}"))


# --------------------------------------------------------------------------- stack panel
def stack(theme):
    c = THEMES[theme]
    groups = PROFILE["stack"]
    rowh = 44
    H = 28 + rowh * len(groups)
    b = [panel(W, H, c)]
    for i, g in enumerate(groups):
        y = 22 + i * rowh
        b.append(ptext(g["group"], 24, y + 7, 1.6, c["accent"]))
        x = 240
        for item in g["items"]:
            tw = len(item) * 6.6 + 24
            b.append(f'<rect x="{x:g}" y="{y:g}" width="{tw:g}" height="24" rx="5" fill="{c["chip"]}" '
                     f'stroke="{c["border"]}" shape-rendering="geometricPrecision"/>')
            b.append(r(x + 9, y + 10, 4, 4, c["accent"]))
            b.append(t(x + 17, y + 16.5, item, 11, c["text"], SANS))
            x += tw + 8
        if i < len(groups) - 1:
            b.append(r(24, y + rowh - 10, W - 48, 1, c["border"]))
    write("stack", theme, svg(W, H, "".join(b), "Tech stack: " + "; ".join(
        f"{g['group']}: {', '.join(g['items'])}" for g in groups)))


# --------------------------------------------------------------------------- activity
def activity(theme):
    c = THEMES[theme]
    H = 190
    b = [panel(W, H, c)]
    end = dt.datetime.strptime(LIVE["updated"][:10], "%Y-%m-%d").date()
    weeks = 30
    start = end - dt.timedelta(days=end.weekday() + 1 + 7 * (weeks - 1))  # a Sunday
    days = LIVE.get("days", {})
    vals = [v for v in days.values() if v]
    top = max(vals) if vals else 1
    cell, gap = 13, 3
    gx, gy = 24, 46
    b.append(ptext("LAST 30 WEEKS", 24, 20, 1.6, c["accent"]))
    for w_ in range(weeks):
        for d in range(7):
            day = start + dt.timedelta(days=w_ * 7 + d)
            if day > end:
                continue
            v = days.get(day.isoformat(), 0)
            if v == 0:
                col = c["grid0"]
            else:
                col = c["grid"][min(3, int((v / top) * 4 - 1e-9))]
            b.append(f'<rect x="{gx + w_ * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" '
                     f'rx="2" fill="{col}" shape-rendering="geometricPrecision"><title>{day}: {v}</title></rect>')
    # legend
    lx = gx
    ly = gy + 7 * (cell + gap) + 8
    b.append(t(lx, ly + 10, "less", 10, c["muted"], SANS))
    for k, col in enumerate([c["grid0"]] + c["grid"]):
        b.append(f'<rect x="{lx + 30 + k * 14}" y="{ly}" width="11" height="11" rx="2" fill="{col}" shape-rendering="geometricPrecision"/>')
    b.append(t(lx + 30 + 6 * 14, ly + 10, "more", 10, c["muted"], SANS))
    # side stats
    sx = gx + weeks * (cell + gap) + 36
    b.append(r(sx - 20, 24, 1, H - 48, c["border"]))
    rows = [("CURRENT STREAK", f"{LIVE['current_streak']} days"),
            ("BEST STREAK", f"{LIVE['best_streak']} days"),
            (f"THIS YEAR", f"{LIVE['contributions_year']} contributions")]
    for k, (lab, val) in enumerate(rows):
        y = 34 + k * 48
        b.append(ptext(lab, sx, y, 1.4, c["muted"]))
        b.append(t(sx, y + 28, val, 17, c["text"], SANS, 600))
    write("activity", theme, svg(W, H, "".join(b), "Contribution activity over the last 30 weeks"))


# --------------------------------------------------------------------------- footer
def footer(theme):
    c = THEMES[theme]
    H = 56
    b = []
    for x in range(0, W, 12):
        b.append(r(x, 4, 6, 2, c["border"]))
    label = f"MADE BY {PROFILE['login'].upper()}"
    b.append(ptext(label, W / 2, 22, 2.4, c["text"], anchor="middle"))
    b.append(t(W / 2, 52, "Assets rendered by scripts/build.py and refreshed daily by GitHub Actions", 10.5,
               c["muted"], SANS, anchor="middle"))
    write("footer", theme, svg(W, H, "".join(b), label.title()))


# --------------------------------------------------------------------------- README
def pic(name, alt, width="100%", href=None):
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
           f'<img src="./assets/{name}-light.svg" alt="{escape(alt)}" width="{width}"></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


def readme(btns):
    p = PROFILE
    gh = f"https://github.com/{p['login']}"
    L = ["<!-- Generated by scripts/build.py from data/profile.json. Edit the data, not this file. -->", ""]
    L.append(f'<p>{pic("hero", p["name"] + " - " + p["tagline"], href=gh)}</p>')
    L.append("")
    if btns:
        hrefs = {"github": p["links"]["github"], "linkedin": p["links"]["linkedin"],
                 "email": f"mailto:{p['links']['email']}", "website": p["links"]["website"]}
        L.append("<p>")
        for key, label in btns:
            L.append(f'  <a href="{hrefs[key]}"><picture><source media="(prefers-color-scheme: dark)" '
                     f'srcset="./assets/btn-{key}-dark.svg"><img src="./assets/btn-{key}-light.svg" '
                     f'alt="{label.title()}" height="34"></picture></a>')
        L.append("</p>")
        L.append("")
    L.append(f"<p>{pic('sec-about', 'About')}</p>")
    L.append("")
    L.append(f"**{p['name']}**. {p['tagline']}.")
    L.append("")
    for para in p["about"]:
        L.append(para)
        L.append("")
    L.append("**Currently**")
    L.append("")
    for item in p["currently"]:
        L.append(f"- [`{item['repo']}`]({gh}/{item['repo']}): {item['text']}")
    L.append("")
    L.append(f"<p>{pic('stats', 'GitHub statistics')}</p>")
    L.append("")
    L.append(f"<p>{pic('sec-projects', 'Projects')}</p>")
    L.append("")
    projs = p["projects"]
    for i in range(0, len(projs), 2):
        pair = projs[i:i + 2]
        cells = "&nbsp;".join(pic(f"card-{q['repo'].lower()}", f"{q['title']}: {q['desc']}", "49%",
                                  f"{gh}/{q['repo']}") for q in pair)
        L.append(f"<p>{cells}</p>")
        L.append("")
    L.append(f"<p>{pic('sec-stack', 'Tech stack')}</p>")
    L.append("")
    L.append(f"<p>{pic('stack', 'Tech stack by area')}</p>")
    L.append("")
    L.append('<p align="center">')
    L.append(f'  <picture><source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i={p["skillicons"].replace(",", "%2C")}&perline=16&theme=dark">'
             f'<img src="https://skillicons.dev/icons?i={p["skillicons"].replace(",", "%2C")}&perline=16&theme=light" alt="Python, PyTorch, TensorFlow, OpenCV, PostgreSQL, FastAPI, Docker, Linux, TypeScript, JavaScript, React, Node.js, MongoDB, C#, Git, GitHub Actions" width="100%"></picture>')
    L.append("</p>")
    L.append("")
    L.append(f"<p>{pic('sec-activity', 'Activity')}</p>")
    L.append("")
    L.append(f"<p>{pic('activity', 'Contribution activity over the last 30 weeks')}</p>")
    L.append("")
    L.append("<p>")
    L.append(f'  <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{p["login"]}/{p["login"]}/output/snake-dark.svg">'
             f'<img src="https://raw.githubusercontent.com/{p["login"]}/{p["login"]}/output/snake.svg" alt="Contribution graph being eaten by a snake" width="100%"></picture>')
    L.append("</p>")
    L.append("")
    L.append(f"<p>{pic('footer', 'Made by ' + p['login'], href=gh)}</p>")
    (ROOT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ASSETS.mkdir(exist_ok=True)
    btns = []
    for theme in THEMES:
        hero(theme)
        for key, label in [("about", "ABOUT"), ("projects", "PROJECTS"), ("stack", "STACK"), ("activity", "ACTIVITY")]:
            section(key, label, theme)
        btns = buttons(theme)
        stats(theme)
        for p in PROFILE["projects"]:
            card(p, theme)
        stack(theme)
        activity(theme)
        footer(theme)
    readme(btns)
    print(f"built {len(list(ASSETS.glob('*.svg')))} SVGs and README.md")


if __name__ == "__main__":
    main()
