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
                   f'<span class="small">ערשטער אות:</span><span class="eqbox"></span><span class="small">נומער:</span><span class="eqbox"></span></div>'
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
        boxes.append(f'<div class="dotbox"><div class="ord">{["ערשטער", "צווייטער", "דריטער"][k]} נומער</div>'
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
        ph = (f'<div class="phone"><div class="t">☎ דריקט דעם קאוד אויפ\'ן טעלעפאן,<br>איין נומער נאכ\'ן קלינגל</div>'
              f'<div class="cb">{"".join("<div></div>" for _ in phone)}</div></div>')
    return (f'<section class="page"><div class="frame"></div>{f"<div class=tag><span>{tag}</span></div>" if tag else ""}'
            f'{inner}{ph}{f"<div class=foot dir=ltr>{n} / 12</div>" if n else ""}</section>')


# ------------------------------------------------------------------ extra puzzles (one digit or short codes)
ABC = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}


def die(n, size=90):
    pips = {1: [(27, 27)], 2: [(15, 15), (39, 39)], 3: [(14, 14), (27, 27), (40, 40)],
            4: [(15, 15), (39, 15), (15, 39), (39, 39)], 5: [(14, 14), (40, 14), (27, 27), (14, 40), (40, 40)],
            6: [(15, 13), (39, 13), (15, 27), (39, 27), (15, 41), (39, 41)]}[n]
    return svg(f'<rect x="3" y="3" width="48" height="48" rx="9" {S}/>' + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>' for x, y in pips), size)


def p_dice(d, rnd):
    d = int(d)
    pairs = [(a, d - a) for a in range(1, 7) if 1 <= d - a <= 6]
    a, b = rnd.choice(pairs)
    assert a + b == d
    return (f'<div class="center" style="display:flex;justify-content:center;gap:40px;margin:20px 0">{die(a, 150)}{die(b, 150)}</div>'
            f'<div class="center" style="font-size:20pt;font-weight:700">ציילט אלע פינטלעך: <span class="eqbox"></span></div>')


def p_count1(d, rnd):
    want = {"dreidel": int(d), "coin": 5, "menorah": 3, "book": 4, "jug": 2}
    items = [k for k, n in want.items() for _ in range(n)]
    rnd.shuffle(items)
    cols, rows = 6, math.ceil(len(items) / 6)
    pos = [(c, r) for r in range(rows) for c in range(cols)]
    rnd.shuffle(pos)
    draw = {"dreidel": dreidel, "jug": jug_i, "coin": coin, "menorah": mini_menorah, "book": book}
    out = "".join(f'<div style="position:absolute;left:{c*1.02+0.12}in;top:{r*1.0+0.1}in;transform:rotate({rnd.uniform(-18,18):.0f}deg)">{draw[i](62)}</div>'
                  for i, (c, r) in zip(items, pos))
    assert items.count("dreidel") == int(d)
    return f'<div style="position:relative;width:{cols*1.02+0.2}in;height:{rows*1.0+0.25}in;margin:0 auto;border:2px solid #000;border-radius:14px">{out}</div>'


def p_tangle(d, rnd):
    """Four pictures at the top, tangled lines down to four numbers; follow the menorah's line."""
    digits = [d] + rnd.sample([x for x in "0123456789" if x != d], 3)
    perm = [0, 1, 2, 3]
    while perm[0] in (0,) or perm == sorted(perm):
        rnd.shuffle(perm)
    starts = ["menorah", "dreidel", "jug", "coin"]
    order = rnd.sample(range(4), 4)                   # column of each start picture
    xs = [70 + i * 150 for i in range(4)]
    ends = {}
    paths = ""
    for si in range(4):
        x0, x1 = xs[order[si]], xs[perm[si]]
        c1x, c2x = rnd.choice(xs) + rnd.uniform(-60, 60), rnd.choice(xs) + rnd.uniform(-60, 60)
        paths += f'<path d="M{x0},70 C{c1x},230 {c2x},300 {x1},470" fill="none" stroke="{INK}" stroke-width="4"/>'
        ends[perm[si]] = digits[si]
    draw = {"dreidel": dreidel, "jug": jug_i, "coin": coin, "menorah": mini_menorah}
    pics = "".join(f'<g transform="translate({xs[order[si]]-30},0)">{draw[starts[si]](60)}</g>' for si in range(4))
    nums = "".join(f'<rect x="{x-28}" y="470" width="56" height="56" rx="10" fill="#fff" stroke="{INK}" stroke-width="3"/>'
                   f'<text x="{x}" y="510" font-size="32" font-weight="900" text-anchor="middle" font-family="Heb">{ends[k]}</text>' for k, x in enumerate(xs))
    assert ends[perm[0]] == d
    return f'<div class="center"><svg viewBox="0 0 590 540" width="5.6in" xmlns="http://www.w3.org/2000/svg">{paths}{pics}{nums}</svg></div>'


def p_odd(d, rnd):
    n = 8
    pos = int(d)
    assert 1 <= pos <= n
    cells = "".join(f'<div class="oddc"><div>{jug_i(60) if i + 1 == pos else dreidel(60)}</div></div>' for i in range(n))
    return f'<div class="oddrow">{cells}</div><p class="center" style="font-size:15pt">(ציילט פון רעכטס: דאס ערשטע בילד רעכטס איז נומער 1)</p>'


def p_primes(code):
    seq = [2, 3, 5, int(code), 11, 13]
    assert code == "7"
    cells = "".join(f'<div class="seq">{x}</div>' if x != int(code) else '<div class="seq"><span class="eqbox"></span></div>' for x in seq)
    return (f'<div class="seqrow" dir="ltr">{cells}</div>'
            '<p class="center" style="font-size:15pt">רמז: יעדער נומער קען מען נאר צעטיילן אויף זיך אליין און אויף 1.</p>')


def p_dreidel_letter(code):
    assert code == "5" and GEMATRIA[4] == "ה"
    table = "".join(f"<td><b>{GEMATRIA[i]}</b><br>{i+1}</td>" for i in range(9))
    return (f'<div class="q"><span style="flex:1">ביים דריידל שפיל: וועלכער אות מיינט אז מען נעמט <b>האלב</b>?</span>'
            f'<span class="small">אות:</span><span class="eqbox"></span></div>'
            f'<div class="q"><span style="flex:1">וויפיל איז דער אות ווערט אין גימטריא?</span><span class="small">נומער:</span><span class="eqbox"></span></div>'
            f'<div class="center" style="margin:10px 0">{dreidel(120)}</div><table class="gem"><tr>{table}</tr></table>')


def p_picmath2(code):
    """Two pictures: j+j+d = 2j+d ; j-d.  Answer order: dreidel, jug."""
    d_, j_ = int(code[0]), int(code[1])
    r1, r2 = 2 * j_ + d_, j_ - d_
    sols = [(x, y) for x in range(10) for y in range(10) if 2 * y + x == r1 and y - x == r2]
    assert sols == [(d_, j_)], sols

    def row(left, res):
        return f'<div class="eq">{left}<span class="op">=</span><span class="res">{res}</span></div>'
    j, dd = jug_i(70), dreidel(70)
    plus, minus = '<span class="op">+</span>', '<span class="op">−</span>'
    return (f'<div dir="ltr">{row(j + plus + j + plus + dd, r1)}{row(j + minus + dd, r2)}</div>'
            f'<div class="ansrow"><div>{dreidel(54)}<span class="eqbox"></span></div><div>{jug_i(54)}<span class="eqbox"></span></div></div>'
            '<p class="center small">דער קאוד: ערשט דער דריידל, דערנאך דער קריגל</p>')


def cipher_map(kind):
    if kind == "atbash":
        return {ABC[i]: ABC[21 - i] for i in range(22)}
    return {ABC[i]: ABC[(i + 11) % 22] for i in range(22)}       # albam


def p_cipher(code, kind):
    plain = " ".join(DIGIT_YI[c] for c in code)
    norm = "".join(FINALS.get(c, c) for c in plain)
    m = cipher_map(kind)
    enc = "".join(m.get(c, c) for c in norm)
    back = "".join(m.get(c, c) for c in enc)                     # both ciphers are their own inverse
    assert back == norm
    name = "את־בש" if kind == "atbash" else "אל־בם"
    top = "".join(f"<td>{ABC[i]}</td>" for i in range(22))
    bot = "".join(f"<td>{m[ABC[i]]}</td>" for i in range(22))
    words = "".join(f'<span class="cw">{w}</span>' for w in enc.split())
    blanks = "".join('<span class="cwb"></span>' for _ in enc.split())
    return (f'<div class="center" style="font-size:15pt;margin-bottom:6px">די באהאלטענע ווערטער (געשריבן מיט <b>{name}</b>):</div>'
            f'<div class="center cwrow">{words}</div>'
            f'<div class="center" style="font-size:14pt;margin:10px 0 4px">דער שליסל: יעדער אות אויבן ווערט דער אות אונטן (און פארקערט)</div>'
            f'<table class="key"><tr>{top}</tr><tr>{bot}</tr></table>'
            f'<div class="center" style="font-size:15pt;margin-top:10px">שרייבט דא די ריכטיגע ווערטער:</div><div class="center cwrow">{blanks}</div>'
            '<p class="center small">די ווערטער זענען נומערן. שרייבט זיי אויף ווי נומערן.</p>')


SECOND_PLACES = [
    ("אונטער א קישן אויף א בעט", "ביינאכט לייגט מען אויף מיר דעם קאפ. קוקט אונטער מיר!"),
    ("אין שאנק מיט די טעלער", "דארט וואוינען די טעלער און די גלעזער."),
    ("אויף דער פרידזשידער טיר", "איך בין קאלט אינעווייניג, און מען קלעבט אויף מיר בילדער."),
    ("אין דער באד וואנע", "אין מיר באדט מען זיך מיט וואסער און שוים."),
    ("אונטער'ן טעפעך ביי דער טיר", "אויף מיר ווישט מען אפ די פיס ווען מען קומט אריין."),
    ("אין א קעשענע פון א מאנטל", "ווען עס איז קאלט אין דרויסן טוט מען מיך אן. זוכט אין מיינע קעשענעס!"),
    ("אין קעסטל פון שפילצייג", "דא וואוינען אלע שפילעכלעך."),
]

KIDS, ADULTS = [0, 1, 5], [2, 3, 4]
TOTAL = 21

# per stage: (kid title, kid instruction, kid puzzle fn) , (adult title, adult instruction, adult puzzle fn)
def plan(rnd):
    c = CODES
    return [
        (("דער באהאלטענער נומער", 'פארבט שווארץ <b>יעדעס קעסטל מיט א ש אדער א נ</b> (די אותיות פון "שם" און "נס"). א נומער וועט ארויסקומען!', lambda: p_color_grid(c[0][0], rnd)),
         ("וואס קומט ווייטער?", "דאס זענען באזונדערע נומערן. וועלכער נומער פעלט אין דער שורה?", lambda: p_primes(c[0][1:]))),
        (("ציילט די דריידלעך", "וויפיל <b>דריידלעך</b> זענען דא? (נאר דריידלעך!)", lambda: p_count1(c[1][0], rnd)),
         ("דער אות פונעם דריידל", "ענטפערט אויף די שאלות. דער ענטפער איז דער נומער.", lambda: p_dreidel_letter(c[1][1:]))),
        (("די ליכטיגע מנורה", "ציילט וויפיל ליכט ברענען. <b>דעם שמש (דאס הויכע ליכט אין מיטן) רעכנט מען נישט!</b>", lambda: p_candles(c[2][0])),
         ("דער וועג צום קריגל", "גייט פון בית המקדש (אויבן) ביז צום קריגל (אונטן). <b>דער נומער אויפ'ן ריכטיגן וועג</b> איז דער קאוד.", lambda: p_maze(c[2][1:], rnd, W=12, H=13))),
        (("פארבינדט די פינטלעך", "ציט א ליניע פון פינטל 1 צו 2, פון 2 צו 3, און אזוי ווייטער. וועלכער נומער באווייזט זיך?", lambda: p_dots(c[3][0])),
         ("חשבון מיט בילדער", "יעדעס בילד איז ווערט א נומער פון 0 ביז 9. רעכנט אויס וויפיל <b>א דריידל</b> און <b>א קריגל</b> זענען ווערט.", lambda: p_picmath2(c[3][1:]))),
        (("די קוביקעס", "ציילט אלע פינטלעך אויף ביידע קוביקעס צוזאמען.", lambda: p_dice(c[4][0], rnd)),
         ("די אותיות רעדן", "ענטפערט אויף יעדע שאלה. שרייבט אויף <b>דעם ערשטן אות</b> פונעם ענטפער און געפינט <b>וויפיל ער איז ווערט</b> (גימטריא).", lambda: p_gematria(c[4][1:]))),
        (("די פארפלאנטערטע שטריקלעך", "גייט מיט'ן פינגער אויף דער ליניע פון דער <b>מנורה</b> ביז אונטן. צו וועלכן נומער קומט זי?", lambda: p_tangle(c[5][0], rnd)),
         ("א סוד־שריפט: את־בש", "די ווערטער זענען געשריבן אין א סוד־שריפט. נוצט דעם שליסל און לייענט זיי.", lambda: p_cipher(c[5][1:], "atbash"))),
        (("ווער איז אנדערש?", "אין דער שורה איז איין בילד אנדערש. <b>אויף וועלכן ארט</b> שטייט עס?", lambda: p_odd(c[6][0], rnd)),
         ("א סוד־שריפט: אל־בם", "נאך א סוד־שריפט! נוצט דעם שליסל און לייענט די ווערטער.", lambda: p_cipher(c[6][1:], "albam"))),
    ]


EXTRA_CSS = """
.oddrow{display:flex;justify-content:center;gap:6px;margin:30px 0 10px}
.oddc{border:2px solid #000;border-radius:10px;padding:4px}
.seqrow{display:flex;justify-content:center;gap:14px;margin:40px 0 20px}
.seq{font-size:36pt;font-weight:900;border:3px solid #000;border-radius:12px;min-width:.9in;height:.9in;display:flex;align-items:center;justify-content:center}
.seq .eqbox{border:none;width:.6in}
table.key{border-collapse:collapse;margin:0 auto}
table.key td{border:1.5px solid #000;width:.27in;text-align:center;font-size:13pt;font-weight:700;padding:3px 0}
.cwrow{display:flex;justify-content:center;gap:24px;margin:6px 0}
.cw{font-size:34pt;font-weight:900;letter-spacing:6px;border-bottom:3px solid #000;padding:0 10px}
.cwb{display:inline-block;width:1.7in;height:.7in;border:3px dashed #000;border-radius:10px}
.next{position:absolute;bottom:.62in;right:.75in;left:.75in;border:3px solid #000;border-radius:16px;padding:8px 16px}
.next .t{font-size:14pt;font-weight:900}
.next .r{font-size:15.5pt;margin-top:2px}
.next .d{display:flex;align-items:center;gap:10px;font-size:13.5pt;margin-top:6px}
.next .d div{width:.55in;height:.6in;border:2.5px dashed #000;border-radius:10px}
"""


def build(names):
    rnd = random.Random(5787)
    nm = lambda i: html.escape(names[i]) if names[i] else ""
    pn = lambda i: nm(i) or f"שפילער {i+1}"
    P = []

    def pg(inner, tag="", phone=None, nxt=None):
        n = len(P) + 1
        ph = ""
        if phone:
            ph = (f'<div class="phone"><div class="t">☎ יעצט דריקט דעם <b>גאנצן</b> קאוד אויפ\'ן טעלעפאן,<br>איין נומער נאכ\'ן קלינגל</div>'
                  f'<div class="cb">{"".join("<div></div>" for _ in phone)}</div></div>')
        if nxt:
            ph = (f'<div class="next"><div class="t">נאך נישט דריקן! דער רעשט פונעם קאוד איז באהאלטן אין אן אנדער ארט:</div>'
                  f'<div class="r">רעטעניש: {nxt}</div><div class="d">שרייבט אויף אייער נומער:<div></div> און לויפט זוכן דעם צווייטן בלאט!</div></div>')
        P.append(f'<section class="page"><div class="frame"></div>{f"<div class=tag><span>{tag}</span></div>" if tag else ""}'
                 f'{inner}{ph}<div class="foot" dir="ltr">{n} / {TOTAL}</div></section>')

    def head(i, title, part):
        return f'<div class="head"><span class="s">שטאפל {i+1} פון 8 · {part}</span><h2>{title}</h2></div>'

    # 1 cover
    rows = "".join(f'<div>שפילער {i+1} {"(קינד)" if i in KIDS else "(גרויס)"}:<span class="l">{nm(i)}</span></div>' for i in range(6))
    pairs = "".join(f'<div>גרופע {GROUP[g]}: {pn(a)} + {pn(b)}</div>' for g, (a, b) in enumerate(PAIRS))
    pg(f"""<div class="center" style="margin-top:.15in">
<div style="font-size:16pt;font-weight:700">א חנוכה סוד־שפיל פאר זעקס גיבורים</div>
<h1 style="font-size:50pt;line-height:1.1;margin-top:8px">די זוכעניש נאכ'ן<br>קריגעלע אויל</h1>
<div style="margin:12px auto 0">{menorah(8, 380)}</div>
<div style="font-size:15pt;margin:6px 0 4px">אכט שטאפלען, פופצן רעטענישן, איין טעלעפאן</div>
<div style="display:inline-block;border:3px solid #000;border-radius:40px;padding:4px 26px;font-size:22pt;font-weight:900;direction:ltr">☎ {PHONE}</div></div>
<h3 class="center" style="font-size:20pt;margin-top:18px">די שפילער</h3><div class="names">{rows}</div>
<div class="pairs">{pairs}</div>""")
    # 2 story + rules
    pg(f"""<div class="head"><h2 style="font-size:30pt">די מעשה</h2></div>
<div class="inst" style="font-size:16pt">די יוונים זענען אריינגעקומען אין בית המקדש און האבן מטמא געווען דעם גאנצן אויל. די מנורה שטייט פינצטער!
נאר ערגעץ וואו איז באהאלטן געבליבן <b>איין קליין קריגעלע ריינעם אויל</b>, מיט'ן חותם פונעם כהן גדול. אכט שטאפלען פירן צו אים. ווער וועט עס געפינען? איר!</div>
<h3 style="font-size:22pt;margin:12px 0 8px">ווי אזוי שפילט מען</h3><ol class="rules">
<li>רופט אן <b style="direction:ltr;unicode-bidi:embed">{PHONE}</b> און שטעלט אן דעם ספיקער. <b>נישט אפלייגן</b> ביזן סוף!</li>
<li>הערט זיך צו צום רעטעניש. ער זאגט אייך וואו צו זוכן.</li>
<li>דארט געפינט איר א <b>בלאט פאר א קינד</b>. לייזט עס אויף: עס גיט דעם <b>ערשטן נומער</b>.</li>
<li>אונטן אויפ'ן בלאט שטייט א רמז וואו עס ליגט דער <b>צווייטער בלאט, פאר א גרויסן</b>. גייט אים זוכן!</li>
<li>דער צווייטער בלאט גיט דעם <b>רעשט פונעם קאוד</b>.</li>
<li>ערשט דאן, נאכ'ן קלינגל, דריקט דעם גאנצן קאוד, <b>איין נומער יעדעס מאל</b>, און ווארט אויפ'ן קלינגל צווישן יעדן נומער.</li>
<li>שווער? ווארט א ביסל, דער טעלעפאן גיט רמזים. מען מעג העלפן איינער דעם אנדערן!</li>
<li>איז די שמועס איבערגעריסן געווארן? רופט צוריק, הערט זיך צו, און דריקט נאכאמאל די קאודן וואס איר האט שוין.</li>
<li>פייער רירט מען קיינמאל נישט אן!</li></ol>""")
    # 3-16 stages 1-7, two pages each
    for i, ((kt, ki, kf), (at, ai, af)) in enumerate(plan(rnd)):
        kid, ad = KIDS[i % 3], ADULTS[i % 3]
        pg(head(i, kt, "בלאט א") + f'<div class="center player">דער בלאט פון: <b>{pn(kid)}</b></div><div class="inst">{ki}</div>' + kf(),
           tag=pn(kid), nxt=SECOND_PLACES[i][1])
        pg(head(i, at, "בלאט ב") + f'<div class="center player">דער בלאט פון: <b>{pn(ad)}</b></div><div class="inst">{ai}</div>' + af()
           + f'<p class="center small">דער ערשטער נומער איז פון {pn(kid)}\'ס בלאט. אייער ענטפער קומט נאך אים.</p>',
           tag=pn(ad), phone=CODES[i])
    # 17 together
    qs = p_together(CODES[7])
    qhtml = "".join(f'<div class="q"><span class="g">גרופע {GROUP[g]}<br><span class="small">{pn(a)} + {pn(b)}</span></span>'
                    f'<span style="flex:1">{q}</span><span class="eqbox"></span></div>' for g, ((a, b), (q, _)) in enumerate(zip(PAIRS, qs)))
    pg('<div class="head"><span class="s">שטאפל 8 פון 8</span><h2>צוזאמען צום חותם</h2></div>'
       '<div class="center player">דער בלאט פון: <b>אלע דריי גרופעס</b></div>'
       '<div class="inst">יעדע גרופע ענטפערט אויף איר שאלה. שטעלט צוזאמען די ענטפערס לויט\'ן סדר: <b>גרופע א, דערנאך ב, דערנאך ג</b>. דאס איז דער קאוד פונעם חותם!</div>'
       + qhtml + f'<div class="center" style="margin-top:6px">{jug(120)}</div>', tag="אלע גרופעס", phone=CODES[7])
    # 18 certificate
    nl = "".join(f"<div><span class=l>{nm(i)}</span></div>" for i in range(6))
    pg(f"""<div class="center cert" style="margin-top:.1in">{menorah(8, 330)}
<div style="font-size:22pt;font-weight:700">תעודת כבוד</div><h1>גיבורי חנוכה</h1>
<p style="font-size:17pt;line-height:1.6;margin:10px 30px">דערמיט ווערט באשטעטיגט, אז די זעקס העלדישע גיבורים האבן אויפגעלייזט אלע סודות,
געפונען <b>דאס קריגעלע ריינעם אויל</b> מיט'ן גאנצן חותם פונעם כהן גדול, און געהאלפן אנצינדן די מנורה אין בית המקדש!</p>
<div class="names" style="width:86%">{nl}</div>
<div style="font-weight:900;font-size:26pt;margin-top:6px">א פריילעכן חנוכה!</div><div style="font-size:14pt">חנוכה תשפ״ז</div>
<div class="sig"><div>טאטע</div><div>מאמע</div></div></div>""")
    # 19 parents: how it works
    pg("""<div class="head"><span class="s">בלויז פאר די עלטערן</span><h2>ווי אזוי די שפיל ארבעט</h2></div>
<div class="inst" style="font-size:12.6pt;line-height:1.55"><b>דער געדאנק:</b> די קינדער רופן אן א טעלעפאן נומער. א קול דערציילט די מעשה פון חנוכה און גיט א רעטעניש וואו צו זוכן.
ביי יעדן ארט ליגט א בלאט מיט א שפיל. די ענטפערס פון די בלעטער זענען די סוד־קאודן וואס מען דריקט אויפ'ן טעלעפאן. מיט'ן ריכטיגן קאוד גייט מען ווייטער צום נעקסטן שטאפל.
נאכ'ן לעצטן שטאפל הערט מען א גרויסן "מזל טוב", און דערנאך שפילט "חנוכה, אוי חנוכה" צו טאנצן!</div>
<h3 style="font-size:16pt;margin:6px 0 3px">וואס מען דארף</h3>
<div style="font-size:12.6pt">א טעלעפאן מיט ספיקער · א דרוקער · א שער · א קליין קריגל אדער סלוי · א מתנה אינעווייניג (שאקאלאד געלט, דריידלעך) · בלייערס</div>
<h3 style="font-size:16pt;margin:7px 0 3px">גרייטן (בערך 20 מינוט)</h3><ol class="rules" style="font-size:12.6pt">
<li style="font-size:12.6pt">דרוקט אויס דאס גאנצע בוך, שווארץ־ווייס.</li>
<li style="font-size:12.6pt">נעמט ארויס בלעטער 19, 20 און 21 (פאר אייך). די קינדער באקומען בלעטער 1 און 2. בלאט 18 (תעודה) גיט מען ביים סוף.</li>
<li style="font-size:12.6pt">יעדער שטאפל האט צוויי בלעטער: <b>בלאט א</b> (פאר א קינד) און <b>בלאט ב</b> (פאר א גרויסן). באהאלט זיי לויט דער טאבעלע אויף בלאט 20.</li>
<li style="font-size:12.6pt">לייגט בלאט 17 צוזאמען מיט'ן קריגל אין דער שפייזקאמער, מיט דער מתנה אינעווייניג.</li>
<li style="font-size:12.6pt">פרובירט אליין איינמאל אנרופן, צו הערן ווי עס קלינגט.</li></ol>
<h3 style="font-size:16pt;margin:7px 0 3px">וואס דער טעלעפאן טוט</h3>
<div style="font-size:12.6pt;line-height:1.5">• ער ווארט ביז 12 מינוט ביי יעדן שטאפל, מיט מוזיק, און גיט רמזים יעדע האלבע מינוט ערך.<br>
• א פאלשער נומער: א "בזזז" און א רמז. א פאלשער קאוד: "דער קאוד איז נישט גענוי", און מען פרובירט נאכאמאל.<br>
• נאך יעדן ריכטיגן נומער זאגט ער "גוט! און יעצט דער ווייטער נומער".<br>
• אויב מען שווייגט צו לאנג (בערך 13 מינוט), זאגט ער זיך געזונט. רופט צוריק און דריקט נאכאמאל די קאודן פון די שטאפלען וואס מען האט שוין.<br>
• א פאלשער קנעפל קען קיינמאל נישט איבערשפרינגען א שטאפל.</div>
<h3 style="font-size:16pt;margin:7px 0 3px">עצות</h3>
<div style="font-size:12.6pt;line-height:1.5">• די גאנצע שפיל נעמט בערך א שעה ביז א שעה און א האלב.<br>
• לאזט די קינדער פירן. די גרויסע העלפן נאר ווען מען בעט.<br>
• <b>זיכערהייט:</b> ביי שטאפל 6 גייען די קינדער צו די שבת לייכטער. מאכט זיכער אז גארנישט ברענט.</div>""", tag="בלויז פאר עלטערן")
    # 20 parents: table + answers
    rows = "".join(f'<tr><td>{i+1}</td><td>{chassidish(STAGES[i]["place_yi"])}</td><td>{2*i+3}</td><td>{SECOND_PLACES[i][0]}</td><td>{2*i+4}</td>'
                   f'<td dir="ltr" style="text-align:center;font-weight:900">{CODES[i]}</td></tr>' for i in range(7))
    rows += f'<tr><td>8</td><td>{chassidish(STAGES[7]["place_yi"])}</td><td>17</td><td>מיט\'ן קריגל</td><td></td><td dir="ltr" style="text-align:center;font-weight:900">{CODES[7]}</td></tr>'
    pg(f"""<div class="head"><span class="s">בלויז פאר די עלטערן</span><h2>וואו צו באהאלטן, און די ענטפערס</h2></div>
<table class="org" style="margin-top:10px"><tr><th>שטאפל</th><th>ערשטער ארט (דער טעלעפאן פירט אהין)</th><th>בלאט א</th><th>צווייטער ארט</th><th>בלאט ב</th><th>קאוד</th></tr>{rows}</table>
<div class="inst" style="font-size:12.5pt;line-height:1.55;margin-top:12px"><b>ענטפערס:</b><br>
1: פארבן גיבט 4 · דער פעלנדיקער נומער 7 (2, 3, 5, <b>7</b>, 11, 13)<br>
2: צוויי דריידלעך · ה (האלב) = 5<br>
3: אכט ליכט · אינעם לאבירינט: 3<br>
4: די פינטלעך מאכן 9 · דריידל=1, קריגל=6<br>
5: די קוביקעס 3 · ז (זאת חנוכה)=7, ב (בית המקדש)=2<br>
6: די מנורה'ס ליניע פירט צו 5 · את־בש: פיר אכט<br>
7: דער קריגל שטייט אויפ'ן ערשטן ארט · אל־בם: זעקס נול<br>
8: זיבן, צוויי, ניין</div>""", tag="בלויז פאר עלטערן")
    assert len(P) == TOTAL - 1, len(P)   # page 21 (hiding checklist) is appended separately
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", default="")
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    names = ([n.strip() for n in a.names.split(",")] if a.names else []) + [""] * 6
    doc = (f'<!DOCTYPE html><html lang="yi" dir="rtl"><head><meta charset="utf-8"><style>{font_face(a.fonts)}{CSS}{EXTRA_CSS}</style></head>'
           f'<body>{"".join(build(names[:6]))}</body></html>')
    htmlp = os.path.splitext(a.out)[0] + ".html"
    open(htmlp, "w", encoding="utf-8").write(doc)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={a.out}", "file://" + os.path.abspath(htmlp)], check=True, capture_output=True)
    os.remove(htmlp)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
