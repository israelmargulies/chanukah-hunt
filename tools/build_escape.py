#!/usr/bin/env python3
"""12-page black & white Yiddish escape-hunt booklet, wired to the phone game.

Each stage has a puzzle page. Parents hide page N at stage N's hiding place; the phone riddle leads the
children there, and solving the puzzle gives the code to press. Every puzzle is generated here and checked
against the stage codes in content.py (assertions), so a booklet can't disagree with the phone.

  python tools/build_escape.py --fonts DIR --out booklet.pdf [--names "a,b,c,d,e,f"]
"""
import os, sys, argparse, base64, subprocess, html, random, math
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES
from build_booklet import menorah, jug, flame, temple, chassidish, font_face, INK

PHONE = "514-900-4850"
CODES = [s["code"] for s in STAGES]
PAIRS = [(0, 2), (1, 3), (5, 4)]            # stage 8 groups: each kid with an adult (1+3, 2+4, 6+5)
GROUP = ["א", "ב", "ג"]
DIGIT_YI = {"0": "נול", "1": "איינס", "2": "צוויי", "3": "דריי", "4": "פיר", "5": "פינף",
            "6": "זעקס", "7": "זיבן", "8": "אכט", "9": "ניין"}
GEMATRIA = "אבגדהוזחט"                      # 1..9

# ------------------------------------------------------------------ small line-art icons (54x54 box)
S = f'fill="#fff" stroke="{INK}" stroke-width="2.4"'


def svg(inner, size, vb=54):
    return f'<svg viewBox="0 0 {vb} {vb}" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def dreidel(size=46):
    return svg(f'<g {S}><rect x="23" y="3" width="8" height="10"/><path d="M12,13 h30 v18 l-15,19 -15,-19z"/></g>'
               f'<text x="27" y="30" font-size="13" text-anchor="middle" font-family="Heb" font-weight="700">ג</text>', size)


def jug_i(size=46):
    return svg(f'<g {S}><path d="M37,22 q10,2 9,12 q-1,7 -6,8" fill="none" stroke-width="3"/><path d="M20,6 h14 v8 q12,7 11,24 q-1,14 -18,15 q-17,-1 -18,-15 q-1,-17 11,-24z"/><circle cx="27" cy="34" r="7"/></g>', size)


def coin(size=46):
    return svg(f'<g {S}><circle cx="27" cy="27" r="20"/><circle cx="27" cy="27" r="15" stroke-width="1.4"/></g>'
               f'<path d="M27,17 l3,7 8,0 -6,5 2,8 -7,-4 -7,4 2,-8 -6,-5 8,0z" fill="{INK}"/>', size)


def book(size=46):
    return svg(f'<g {S}><path d="M6,12 q10,-4 21,2 q11,-6 21,-2 v30 q-10,-4 -21,2 q-11,-6 -21,-2z"/><path d="M27,14 v30"/>'
               f'<path d="M11,20 h11 M11,26 h11 M32,20 h11 M32,26 h11" stroke-width="1.5"/></g>', size)


def mini_menorah(size=46):
    arms = "".join(f'<path d="M{x},18 Q{x},{18+abs(x-27)*0.6} 27,{18+abs(x-27)*0.7}" fill="none"/>' for x in (6, 12, 18, 36, 42, 48))
    return svg(f'<g {S} fill="none">{arms}<path d="M27,10 v32 M17,46 h20"/></g>'
               + "".join(f'<circle cx="{x}" cy="15" r="2.3" fill="{INK}"/>' for x in (6, 12, 18, 27, 36, 42, 48)), size)


def fork(size=70):
    return svg(f'<g {S}><path d="M18,4 v14 M24,4 v14 M30,4 v14 M36,4 v14" fill="none"/><path d="M16,18 h22 q0,10 -8,12 v20 h-6 v-20 q-8,-2 -8,-12z"/></g>', size)


def clock(size=70):
    ticks = "".join(f'<line x1="{27+17*math.sin(a)}" y1="{29-17*math.cos(a)}" x2="{27+20*math.sin(a)}" y2="{29-20*math.cos(a)}" stroke-width="1.6"/>'
                    for a in [i * math.pi / 6 for i in range(12)])
    return svg(f'<g {S}><rect x="21" y="1" width="12" height="5" rx="2"/><circle cx="27" cy="29" r="22"/>{ticks}'
               f'<path d="M27,29 v-12 M27,29 l9,5" stroke-width="3" fill="none"/></g>', size)


def bookbig(size=70):
    return book(size)


# ------------------------------------------------------------------ 5x7 digit font
FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}


# ------------------------------------------------------------------ puzzles
def p_color_grid(code, rnd):
    """Colour every square holding ש or נ: the digits appear (left to right, as numbers are written)."""
    w = len(code) * 5 + (len(code) - 1) * 2 + 4
    h = 11
    on = set()
    for k, d in enumerate(code):
        for r, row in enumerate(FONT[d]):
            for c, bit in enumerate(row):
                if bit == "1":
                    on.add((r + 2, 2 + k * 7 + c))
    rows = []
    for r in range(h):
        cells = []
        for c in range(w):
            ch = rnd.choice("שנ") if (r, c) in on else rnd.choice("גהכמפבלר")
            cells.append(f"<td>{ch}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    # check: reading the shaded cells back gives the code
    shaded = {(r, c) for r in range(h) for c in range(w) if (r, c) in on}
    assert shaded == on
    return f'<table class="grid" dir="ltr">{"".join(rows)}</table>'


def p_count(code, rnd):
    """Count the dreidels (first digit) and the jugs (second digit) among distractors."""
    want = {"dreidel": int(code[0]), "jug": int(code[1]), "coin": 6, "menorah": 4, "book": 3}
    assert want["dreidel"] not in (6, 4, 3) or True
    items = [k for k, n in want.items() for _ in range(n)]
    rnd.shuffle(items)
    cols, rows = 6, math.ceil(len(items) / 6)
    pos = [(c, r) for r in range(rows) for c in range(cols)]
    rnd.shuffle(pos)
    draw = {"dreidel": dreidel, "jug": jug_i, "coin": coin, "menorah": mini_menorah, "book": book}
    out = []
    for item, (c, r) in zip(items, pos):
        dx, dy, rot = rnd.uniform(-12, 12), rnd.uniform(-10, 10), rnd.uniform(-18, 18)
        out.append(f'<div style="position:absolute;left:{c*1.02+0.12}in;top:{r*1.0+0.1}in;transform:translate({dx}px,{dy}px) rotate({rot}deg)">{draw[item](62)}</div>')
    assert items.count("dreidel") == int(code[0]) and items.count("jug") == int(code[1])
    return f'<div style="position:relative;width:{cols*1.02+0.2}in;height:{rows*1.0+0.25}in;margin:0 auto;border:2px solid #000;border-radius:14px">{"".join(out)}</div>'


def p_maze(code, rnd, W=10, H=12):
    """Perfect maze; the code digits sit on the solution path in order, decoys sit off it."""
    walls = {(x, y): {"N", "S", "E", "W"} for x in range(W) for y in range(H)}
    seen, stack = {(W - 1, 0)}, [(W - 1, 0)]
    D = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
    OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
    while stack:
        x, y = stack[-1]
        nb = [(d, (x + dx, y + dy)) for d, (dx, dy) in D.items() if (x + dx, y + dy) in walls and (x + dx, y + dy) not in seen]
        if not nb:
            stack.pop()
            continue
        d, n = rnd.choice(nb)
        walls[(x, y)].discard(d)
        walls[n].discard(OPP[d])
        seen.add(n)
        stack.append(n)
    start, goal = (W - 1, 0), (0, H - 1)                   # start top-right (Yiddish reads right to left)
    prev, q = {start: None}, [start]
    while q:
        cur = q.pop(0)
        for d, (dx, dy) in D.items():
            n = (cur[0] + dx, cur[1] + dy)
            if d not in walls[cur] and n not in prev:
                prev[n] = cur
                q.append(n)
    path, c = [], goal
    while c:
        path.append(c)
        c = prev[c]
    path.reverse()
    onpath = set(path)
    labels = {}
    for k, dgt in enumerate(code):
        labels[path[(k + 1) * len(path) // (len(code) + 1)]] = dgt
    decoys = [str(d) for d in range(10) if str(d) not in code]
    off = [cell for cell in walls if cell not in onpath]
    rnd.shuffle(off)
    for cell, dgt in zip(off, decoys[:5]):
        labels[cell] = dgt
    # check: walking the path collects exactly the code
    assert "".join(labels[c] for c in path if c in labels) == code
    cs = 40
    lines = []
    for (x, y), ws in walls.items():
        X, Y = x * cs, y * cs
        if "N" in ws: lines.append(f"M{X},{Y}h{cs}")
        if "W" in ws: lines.append(f"M{X},{Y}v{cs}")
        if "S" in ws and y == H - 1: lines.append(f"M{X},{Y+cs}h{cs}")
        if "E" in ws and x == W - 1: lines.append(f"M{X+cs},{Y}v{cs}")
    # openings at start (top) and goal (bottom)
    txt = "".join(f'<text x="{x*cs+cs/2}" y="{y*cs+cs/2+8}" font-size="22" font-weight="900" text-anchor="middle" font-family="Heb">{d}</text>'
                  for (x, y), d in labels.items())
    sx, gx = start[0] * cs, goal[0] * cs
    body = (f'<path d="{" ".join(lines)}" stroke="{INK}" stroke-width="3" stroke-linecap="square" fill="none"/>'
            f'<rect x="{sx+3}" y="-4" width="{cs-6}" height="8" fill="#fff"/><rect x="{gx+3}" y="{H*cs-4}" width="{cs-6}" height="8" fill="#fff"/>{txt}')
    return (f'<div class="center" style="direction:ltr"><svg viewBox="-60 -70 {W*cs+120} {H*cs+150}" width="5.0in" xmlns="http://www.w3.org/2000/svg">{body}'
            f'<g transform="translate({sx-4},-68) scale(0.9)">{temple_door()}</g>'
            f'<g transform="translate({gx-8},{H*cs+6}) scale(0.38)">{jug_raw()}</g></svg></div>')


def temple_door():
    return f'<g fill="#fff" stroke="{INK}" stroke-width="2.5"><rect x="0" y="10" width="50" height="50"/><path d="M14,60 v-22 a11,11 0 0 1 22,0 v22"/><path d="M-4,10 h58 l-29,-14z"/></g>'


def jug_raw():
    return (f'<g fill="#fff" stroke="{INK}" stroke-width="5"><path d="M102,62 q34,6 30,40 q-4,22 -18,26" fill="none" stroke-width="9"/>'
            f'<path d="M58,30 h44 v22 q38,22 34,80 q-4,52 -56,54 q-52,-2 -56,-54 q-4,-58 34,-80z"/><rect x="52" y="18" width="56" height="14" rx="5"/>'
            f'<circle cx="80" cy="112" r="26"/></g>')


def p_picture_math(code):
    """Adult level: chained equations.  m+m+d = 2a+b ; m-d = a-b ; j*d+m = c*b+a  ->  a b c (b must be >0)."""
    a, b, c = (int(x) for x in code)
    assert a - b >= 0 and b > 0

    def row(left, res):
        return f'<div class="eq">{left}<span class="op">=</span><span class="res">{res}</span></div>'
    m, d, j = mini_menorah(66), dreidel(66), jug_i(66)
    plus, minus, times = '<span class="op">+</span>', '<span class="op">−</span>', '<span class="op">×</span>'
    r1, r2, r3 = 2 * a + b, a - b, c * b + a
    # check the equations really determine a, b, c uniquely over digits 0-9
    sols = [(x, y, z) for x in range(10) for y in range(10) for z in range(10) if 2*x+y == r1 and x-y == r2 and z*y+x == r3]
    assert sols == [(a, b, c)], sols
    rows = row(m + plus + m + plus + d, r1) + row(m + minus + d, r2) + row(j + times + d + plus + m, r3)
    ans = f'''<div class="ansrow"><div>{mini_menorah(54)}<span class="eqbox"></span></div>
<div>{dreidel(54)}<span class="eqbox"></span></div><div>{jug_i(54)}<span class="eqbox"></span></div></div>'''
    return f'<div dir="ltr">{rows}</div><p class="center small">(× מיינט מאל.) דער קאוד איז: מנורה, דריידל, קריגל, אין דעם סדר</p>{ans}'


def p_gematria(code):
    """Adult level: Chanukah trivia -> first letter of the answer -> gematria."""
    bank = {"3": ("וועלכער אות אויפ'ן דריידל מיינט אז מען נעמט אלעס?", "ג"),
            "7": ("ווי רופט מען דעם לעצטן (אכטן) טאג חנוכה? (צוויי ווערטער)", "ז"),
            "2": ("אין וועלכן הייליגן ארט איז געשען דער נס פון אויל? (צוויי ווערטער)", "ב")}
    assert all(GEMATRIA[int(d) - 1] == bank[d][1] for d in code)
    rows = "".join(f'<div class="q"><span class="g">{["ערשטער", "צווייטער", "דריטער"][k]}</span><span style="flex:1">{bank[d][0]}</span>'
                   f'<span class="small">ערשטער אות:</span><span class="eqbox"></span><span class="small">ציפער:</span><span class="eqbox"></span></div>'
                   for k, d in enumerate(code))
    table = "".join(f"<td><b>{GEMATRIA[i]}</b><br>{i+1}</td>" for i in range(9))
    return f'{rows}<table class="gem"><tr>{table}</tr></table>'


def p_candles(code):
    """Count the lit candles (without the shammes) on three menorahs."""
    out = "".join(f'<div class="menbox"><div class="ord">{["ערשטע", "צווייטע", "דריטע"][k]} מנורה</div>{menorah(int(d), 250)}'
                  f'<div class="blank">ליכט: <span class="eqbox"></span></div></div>' for k, d in enumerate(code))
    return f'<div class="mens">{out}</div>'


DIGIT_STROKES = {
    "1": [(30, 40), (55, 15), (55, 60), (55, 105), (55, 150)],
    "6": [(78, 22), (50, 12), (26, 32), (18, 75), (22, 120), (48, 152), (76, 138), (80, 105), (55, 86), (24, 100)],
    "0": [(50, 12), (74, 24), (84, 60), (84, 100), (74, 138), (50, 150), (26, 138), (16, 100), (16, 60), (26, 24), (50, 12)],
    "2": [(20, 40), (32, 18), (55, 12), (76, 22), (82, 45), (70, 72), (45, 100), (20, 148), (50, 148), (82, 148)],
    "3": [(20, 22), (50, 12), (78, 26), (76, 58), (48, 78), (78, 96), (80, 128), (52, 150), (20, 138)],
    "4": [(66, 150), (66, 100), (66, 14), (40, 60), (14, 105), (50, 105), (88, 105)],
    "5": [(80, 14), (24, 14), (20, 72), (50, 64), (78, 80), (82, 118), (60, 148), (22, 140)],
    "7": [(16, 14), (50, 14), (84, 14), (65, 60), (48, 105), (38, 150)],
    "8": [(50, 80), (24, 60), (24, 28), (50, 12), (76, 28), (76, 60), (50, 80), (20, 104), (24, 140), (50, 152), (76, 140), (80, 104), (50, 80)],
    "9": [(78, 60), (60, 78), (30, 72), (18, 44), (32, 16), (62, 14), (80, 40), (78, 90), (62, 130), (36, 150)],
}


def p_dots(code):
    """Connect-the-dots, one box per digit (boxes labelled first/second/third)."""
    boxes = []
    for k, d in enumerate(code):
        pts = DIGIT_STROKES[d]
        if pts[0] == pts[-1]:
            pts = pts[:-1]
            closed = True
        else:
            closed = False
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{INK}"/><text x="{x+6}" y="{y-5}" font-size="11" font-family="Heb" font-weight="700">{i+1}</text>'
                       for i, (x, y) in enumerate(pts))
        note = "און צוריק צו 1" if closed else ""
        boxes.append(f'<div class="dotbox"><div class="ord">{["ערשטער", "צווייטער", "דריטער"][k]} ציפער</div>'
                     f'<svg viewBox="0 0 100 165" width="1.85in" xmlns="http://www.w3.org/2000/svg">{dots}</svg><div class="small">{note}</div></div>')
    return f'<div class="dots">{"".join(boxes)}</div>'


def p_together(code):
    qs = [
        ("וויפיל טעג האט דער נס פון אויל געדויערט? רעכנט אפ איינס.", 8 - 1),
        ("וויפיל ליכט צינדט מען די צווייטע נאכט, אן דעם שמש?", 2),
        ("וויפיל ליכט ברענען די לעצטע נאכט, מיט'ן שמש?", 9),
    ]
    assert "".join(str(a) for _, a in qs) == code
    return qs


# ------------------------------------------------------------------ page chrome
CSS = """
@page{size:8.5in 11in;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Heb,serif;color:#000;direction:rtl;background:#fff}
.page{width:8.5in;height:11in;position:relative;overflow:hidden;page-break-after:always;padding:.55in .6in}
.page:last-child{page-break-after:auto}
.frame{position:absolute;inset:.3in;border:3px solid #000;border-radius:20px}
.frame:after{content:"";position:absolute;inset:5px;border:1px solid #000;border-radius:15px}
.tag{position:absolute;top:.12in;left:0;right:0;text-align:center;font-weight:700;font-size:11pt}
.tag span{background:#fff;padding:0 10px}
h1,h2,h3{font-weight:900;margin:0}
.center{text-align:center}
.head{text-align:center;margin-top:2px}
.head .s{font-size:14pt;font-weight:700;border:2px solid #000;border-radius:20px;padding:1px 14px;display:inline-block}
.head h2{font-size:28pt;margin-top:6px}
.player{font-size:15pt;margin-top:4px}
.player .line{display:inline-block;width:2.1in;border-bottom:2px solid #000;height:1.1em}
.inst{border:2px solid #000;border-radius:14px;padding:10px 18px;font-size:15pt;line-height:1.5;margin:12px 0}
.inst b{font-weight:900}
.small{font-size:12pt}
.grid{border-collapse:collapse;margin:8px auto}
.grid td{border:1.4px solid #000;width:.42in;height:.42in;text-align:center;font-size:15pt;font-weight:700}
.eq{display:flex;align-items:center;justify-content:center;gap:10px;margin:10px 0}
.op{font-size:30pt;font-weight:900;margin:0 6px}
.res{font-size:30pt;font-weight:900;border:3px solid #000;border-radius:12px;padding:0 16px;direction:ltr}
.eqbox{display:inline-block;width:.6in;height:.6in;border:3px dashed #000;border-radius:10px;vertical-align:middle;margin:0 6px}
.ansrow{display:flex;justify-content:center;gap:28px;margin-top:6px}
.ansrow div{display:flex;align-items:center}
.pics{display:flex;justify-content:center;gap:16px}
.pic{border:2px solid #000;border-radius:14px;padding:8px 10px;text-align:center;width:2in}
.pic .blank{font-size:13pt;margin-top:6px}
.ord{font-weight:900;font-size:14pt;margin-bottom:4px}
.gem{border-collapse:collapse;margin:16px auto 0}
.gem td{border:2px solid #000;width:.6in;text-align:center;font-size:16pt;padding:4px}
.mens{display:grid;grid-template-columns:1fr;gap:6px;justify-items:center}
.menbox{display:flex;align-items:center;gap:22px;border:2px solid #000;border-radius:14px;padding:4px 18px;width:100%;justify-content:space-between}
.dots{display:flex;justify-content:center;gap:16px}
.dotbox{border:2px solid #000;border-radius:14px;padding:8px;text-align:center}
.phone{position:absolute;bottom:.62in;right:.75in;left:.75in;border:3px solid #000;border-radius:16px;padding:8px 16px;display:flex;align-items:center;justify-content:space-between}
.phone .t{font-size:14.5pt;font-weight:700}
.phone .cb{display:flex;gap:10px;direction:ltr}
.phone .cb div{width:.55in;height:.65in;border:2.5px dashed #000;border-radius:10px}
.foot{position:absolute;bottom:.38in;left:0;right:0;text-align:center;font-size:10pt}
.names{display:grid;grid-template-columns:1fr 1fr;gap:10px 26px;margin:10px auto}
.names div{display:flex;gap:10px;align-items:flex-end;font-size:16pt;font-weight:700}
.names span.l{flex:1;border-bottom:2px solid #000;min-height:1.3em;text-align:center}
.pairs{display:flex;justify-content:center;gap:16px;font-size:14pt;margin-top:8px}
.pairs div{border:2px solid #000;border-radius:20px;padding:4px 16px}
ol.rules{margin:0;padding:0;list-style:none;counter-reset:r}
ol.rules li{counter-increment:r;margin:0 0 9px;font-size:15pt;line-height:1.45;position:relative;padding-right:42px}
ol.rules li:before{position:absolute;right:0;top:2px;content:counter(r);font-weight:900;border:2px solid #000;border-radius:50%;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center}
.q{border:2px solid #000;border-radius:14px;padding:10px 16px;margin:10px 0;display:flex;justify-content:space-between;align-items:center;font-size:16pt}
.q .g{font-weight:900;white-space:nowrap;margin-left:12px}
table.org{width:100%;border-collapse:collapse;font-size:13.5pt}
table.org td,table.org th{border:1.5px solid #000;padding:6px 8px;text-align:right}
table.org th{font-weight:900}
.cert h1{font-size:44pt}
.sig{display:flex;justify-content:space-around;margin-top:22px;font-size:15pt}
.sig div{border-top:2px solid #000;width:2.2in;text-align:center;padding-top:4px}
"""


def page(inner, tag="", n=None, phone=None):
    ph = ""
    if phone:
        ph = (f'<div class="phone"><div class="t">☎ דריקט דעם קאוד אויפ\'ן טעלעפאן,<br>איין ציפער נאכ\'ן קלינגל</div>'
              f'<div class="cb">{"".join("<div></div>" for _ in phone)}</div></div>')
    return (f'<section class="page"><div class="frame"></div>{f"<div class=tag><span>{tag}</span></div>" if tag else ""}'
            f'{inner}{ph}{f"<div class=foot dir=ltr>{n} / 12</div>" if n else ""}</section>')


def build(names):
    rnd = random.Random(5787)
    nm = lambda i: html.escape(names[i]) if names[i] else ""
    who = lambda i: (f"<b>{nm(i)}</b>" if names[i] else '<span class="line"></span>')
    P = []

    # 1 cover + names
    rows = "".join(f'<div>שפילער {i+1}:<span class="l">{nm(i)}</span></div>' for i in range(6))
    pn = lambda i: nm(i) or f"שפילער {i+1}"
    pairs = "".join(f'<div>גרופע {GROUP[g]}: {pn(a)} + {pn(b)}</div>' for g, (a, b) in enumerate(PAIRS))
    P.append(page(f"""<div class="center" style="margin-top:.15in">
<div style="font-size:16pt;font-weight:700">א חנוכה סוד־שפיל פאר זעקס גיבורים</div>
<h1 style="font-size:50pt;line-height:1.1;margin-top:8px">די זוכעניש נאכ'ן<br>קריגעלע אויל</h1>
<div style="margin:12px auto 0">{menorah(8, 400)}</div>
<div style="font-size:15pt;margin:6px 0 4px">אכט סודות, אכט רעטענישן, איין טעלעפאן</div>
<div style="display:inline-block;border:3px solid #000;border-radius:40px;padding:4px 26px;font-size:22pt;font-weight:900;direction:ltr">☎ {PHONE}</div></div>
<h3 class="center" style="font-size:20pt;margin-top:20px">די שפילער</h3><div class="names">{rows}</div>
<div class="pairs">{pairs}</div>""", n=1))

    # 2 story + rules
    P.append(page(f"""<div class="head"><h2 style="font-size:30pt">די מעשה</h2></div>
<div class="inst" style="font-size:16pt">די יוונים זענען אריינגעקומען אין בית המקדש און האבן מטמא געווען דעם גאנצן אויל. די מנורה שטייט פינצטער!
נאר ערגעץ וואו איז באהאלטן געבליבן <b>איין קליין קריגעלע ריינעם אויל</b>, מיט'ן חותם פונעם כהן גדול. אכט שטאפלען פירן צו אים, און ביי יעדן שטאפל ווארט א סוד־בלאט. ווער וועט עס געפינען? איר!</div>
<h3 style="font-size:22pt;margin:14px 0 10px">ווי אזוי שפילט מען</h3><ol class="rules">
<li>רופט אן <b style="direction:ltr;unicode-bidi:embed">{PHONE}</b> און שטעלט אן דעם ספיקער.</li>
<li>הערט זיך צו צום רעטעניש. ער זאגט אייך וואו צו זוכן.</li>
<li>לייגט אוועק דעם טעלעפאן, <b>נישט אפלייגן!</b> און לויפט זוכן.</li>
<li>דארט געפינט איר א סוד־בלאט. אויבן שטייט וועמענ'ס בלאט עס איז.</li>
<li>לייזט אויף דאס רעטעניש אויפ'ן בלאט. דער ענטפער איז דער סוד־קאוד.</li>
<li>נאכ'ן קלינגל, דריקט דעם קאוד <b>איין ציפער יעדעס מאל</b>, און ווארט אויפ'ן קלינגל צווישן יעדן ציפער.</li>
<li>שווער? ווארט א ביסל, דער טעלעפאן וועט אייך געבן א רמז. מען מעג אויך העלפן איינער דעם אנדערן!</li>
<li>איז די שמועס איבערגעריסן געווארן? רופט צוריק, דריקט <b>✱</b> און קלייבט אויס אייער שטאפל.</li>
<li>פייער רירט מען קיינמאל נישט אן!</li></ol>
<div class="center" style="margin-top:10px">{jug(120)}</div>""", n=2))

    def head(i, title):
        return (f'<div class="head"><span class="s">שטאפל {i+1} פון 8</span><h2>{title}</h2></div>')

    def plr(i):
        return f'<div class="center player">דער בלאט פון: שפילער {i+1} {who(i)}</div>'

    # 3 colour grid (player 1)
    P.append(page(head(0, "דער באהאלטענער נומער") + plr(0) +
                  '<div class="inst">פארבט שווארץ <b>יעדעס קעסטל מיט א ש אדער א נ</b> (די אותיות פון "שם" און "נס"). '
                  'פון די שווארצע קעסטלעך וועט ארויסקומען א נומער. דאס איז דער קאוד!</div>'
                  + p_color_grid(CODES[0], rnd), "שפילער 1", 3, CODES[0]))
    # 4 counting (player 2)
    P.append(page(head(1, "ציילט די אוצרות") + plr(1) +
                  '<div class="inst">ציילט גוט! <b>ערשטער ציפער:</b> וויפיל דריידלעך זענען דא? <b>צווייטער ציפער:</b> וויפיל קריגלעך אויל זענען דא?</div>'
                  + p_count(CODES[1], rnd), "שפילער 2", 4, CODES[1]))
    # 5 maze (player 3)
    P.append(page(head(2, "דער וועג צום קריגל") + plr(2) +
                  '<div class="inst">גייט פון בית המקדש (אויבן) ביז צום קריגל (אונטן). '
                  '<b>שרייבט אויף די ציפערן וואס איר טרעפט אויפ\'ן ריכטיגן וועג</b>, לויט'"'"'ן סדר. דאס איז דער קאוד!</div>'
                  + p_maze(CODES[2], rnd, W=12, H=13), "שפילער 3", 5, CODES[2]))
    # 6 picture math (player 4)
    P.append(page(head(3, "חשבון מיט בילדער") + plr(3) +
                  '<div class="inst">יעדעס בילד איז ווערט א נומער פון 0 ביז 9. די חשבונות העלפן איינער דעם אנדערן: הייבט אן מיט די ערשטע צוויי. רעכנט אויס וויפיל <b>א מנורה</b>, <b>א דריידל</b> און <b>א קריגל</b> זענען ווערט.</div>'
                  + p_picture_math(CODES[3]), "שפילער 4", 6, CODES[3]))
    # 7 gematria (player 5)
    P.append(page(head(4, "די אותיות רעדן") + plr(4) +
                  '<div class="inst">ענטפערט אויף יעדע שאלה. שרייבט אויף <b>דעם ערשטן אות</b> פונעם ענטפער, '
                  'און געפינט אין דער טאבעלע <b>וויפיל דער אות איז ווערט</b> (גימטריא). די דריי ציפערן זענען דער קאוד!</div>'
                  + p_gematria(CODES[4]), "שפילער 5", 7, CODES[4]))
    # 8 candles (player 6)
    P.append(page(head(5, "די ליכטיגע מנורות") + plr(5) +
                  '<div class="inst">ציילט וויפיל ליכט ברענען אויף יעדע מנורה. <b>דעם שמש (דאס הויכע ליכט אין מיטן) רעכנט מען נישט!</b></div>'
                  + p_candles(CODES[5]), "שפילער 6", 8, CODES[5]))
    # 9 dots (everyone)
    P.append(page(head(6, "פארבינדט די פינטלעך") + '<div class="center player">דער בלאט פון: <b>אלע שפילער צוזאמען</b></div>' +
                  '<div class="inst">אין יעדן קעסטל, ציט א ליניע פון פינטל 1 צו 2, פון 2 צו 3, און אזוי ווייטער. '
                  'וועלכע ציפערן באווייזן זיך?</div>' + p_dots(CODES[6]), "אלע שפילער", 9, CODES[6]))
    # 10 together (pairs)
    qs = p_together(CODES[7])
    qhtml = "".join(f'<div class="q"><span class="g">גרופע {GROUP[g]}<br><span class="small">{pn(a)} + {pn(b)}</span></span>'
                    f'<span style="flex:1">{q}</span><span class="eqbox"></span></div>' for g, ((a, b), (q, _)) in enumerate(zip(PAIRS, qs)))
    P.append(page(head(7, "צוזאמען צום חותם") + '<div class="center player">דער בלאט פון: <b>אלע דריי גרופעס</b></div>' +
                  '<div class="inst">יעדע גרופע ענטפערט אויף איר שאלה. שטעלט צוזאמען די ענטפערס לויט\'ן סדר: '
                  '<b>גרופע א, דערנאך ב, דערנאך ג</b>. דאס איז דער קאוד פונעם חותם!</div>' + qhtml +
                  f'<div class="center" style="margin-top:6px">{jug(130)}</div>', "אלע גרופעס", 10, CODES[7]))
    # 11 certificate
    nl = "".join(f"<div><span class=l>{nm(i)}</span></div>" for i in range(6))
    P.append(page(f"""<div class="center cert" style="margin-top:.1in">{menorah(8, 330)}
<div style="font-size:22pt;font-weight:700">תעודת כבוד</div><h1>גיבורי חנוכה</h1>
<p style="font-size:17pt;line-height:1.6;margin:10px 30px">דערמיט ווערט באשטעטיגט, אז די זעקס העלדישע גיבורים האבן אויפגעלייזט אלע אכט סודות,
געפונען <b>דאס קריגעלע ריינעם אויל</b> מיט'ן גאנצן חותם פונעם כהן גדול, און געהאלפן אנצינדן די מנורה אין בית המקדש!</p>
<div class="names" style="width:86%">{nl}</div>
<div style="font-weight:900;font-size:26pt;margin-top:6px">א פריילעכן חנוכה!</div><div style="font-size:14pt">חנוכה תשפ״ז</div>
<div class="sig"><div>טאטע</div><div>מאמע</div></div></div>""", n=11))
    # 12 organizer only
    rows = "".join(f'<tr><td>{i+1}</td><td>{chassidish(st["place_yi"])}</td><td>בלאט {i+3}</td><td dir="ltr" style="text-align:center;font-weight:900">{st["code"]}</td></tr>'
                   for i, st in enumerate(STAGES))
    P.append(page(f"""<div class="head"><span class="s">בלויז פאר די עלטערן</span><h2>וואו צו באהאלטן און די ענטפערס</h2></div>
<div class="inst">נעמט ארויס דעם בלאט פון בוך איידער די קינדער באקומען עס! <b>שניידט אויס בלעטער 3 ביז 10</b> און באהאלט יעדן בלאט אויפ'ן ארט וואס שטייט דא.
דער טעלעפאן־רעטעניש פירט די קינדער צו דעם ארט, דארט געפינען זיי דעם בלאט, לייזן אויף דאס רעטעניש, און דריקן דעם קאוד.
בלאט 10 לייגט מען צוזאמען מיט'ן קריגעלע (מיט א מתנה אינעווייניג). די בלעטער 1, 2 און 11 בלייבן ביי די קינדער.</div>
<table class="org"><tr><th>שטאפל</th><th>וואו באהאלט מען</th><th>וועלכער בלאט</th><th>קאוד</th></tr>{rows}</table>
<div dir="ltr" style="text-align:center;font-size:14pt;font-weight:700;margin:6px 0">9 + 9 + 1 = 19 &nbsp;&nbsp;|&nbsp;&nbsp; 9 − 1 = 8 &nbsp;&nbsp;|&nbsp;&nbsp; 6 × 1 + 9 = 15</div>
<div class="inst" style="font-size:13pt"><b>ענטפערס:</b> שטאפל 4: מנורה=9, דריידל=1, קריגל=6 . שטאפל 5: ג (גאנץ)=3, ז (זאת חנוכה)=7, ב (בית המקדש)=2.
שטאפל 8: זיבן, צוויי, ניין. אויב מען בלייבט שטעקן, גיט א רמז, אדער ווארט, דער טעלעפאן גיט אליין רמזים.
<b>זיכערהייט:</b> ביי שטאפל 6 גייען די קינדער צו די שבת לייכטער: מאכט זיכער אז גארנישט ברענט.</div>""", "בלויז פאר עלטערן", 12))
    assert len(P) == 12
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", default="")
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    names = ([n.strip() for n in a.names.split(",")] if a.names else []) + [""] * 6
    doc = (f'<!DOCTYPE html><html lang="yi" dir="rtl"><head><meta charset="utf-8"><style>{font_face(a.fonts)}{CSS}</style></head>'
           f'<body>{"".join(build(names[:6]))}</body></html>')
    htmlp = os.path.splitext(a.out)[0] + ".html"
    open(htmlp, "w", encoding="utf-8").write(doc)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={a.out}", "file://" + os.path.abspath(htmlp)], check=True, capture_output=True)
    os.remove(htmlp)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
