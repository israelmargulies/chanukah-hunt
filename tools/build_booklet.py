#!/usr/bin/env python3
"""Build the 12-page Yiddish player booklet, black & white for printing (line art kids can colour in).

  python tools/build_booklet.py [--names "שלמה,רחל,..."] --fonts /path/to/woff2 --out booklet.pdf
Without --names the name spots are blank lines to write on.
Never prints codes or hiding places, so the booklet can't spoil the hunt.
Text is plain Chassidish spelling: no vowel points, Loshn Koydesh words in their own spelling.
"""
import os, sys, argparse, base64, subprocess, html, unicodedata, re
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES

PHONE = "514-900-4850"
INK = "#000"

ROLES = [
    ("טעלעפאן שומר", "האלט דעם טעלעפאן און פאסט אויף אז מען זאל נישט אפלייגן", "phone"),
    ("קאוד שרייבער", "שרייבט אריין יעדן סוד־קאוד אין בוך", "pencil"),
    ("רעטעניש קלוגער", "טראכט אויס די רעטענישן מיט א קלארן קאפ", "bulb"),
    ("אוצר זוכער", "לויפט ערשט זוכן אין יעדן ווינקל", "glass"),
    ("ליכט טרעגער", "האלט דאס לעמפל אין די פינצטערע ערטער", "torch"),
    ("צעטל היטער", "היט אפ די געפונענע צעטלעך ביזן סוף", "seal"),
]
CHAPTERS = [
    ("ביים טויער", "דער שומר ביים טויער פונעם בית המקדש ווארט אויף אייך."),
    ("די הייליגע ספרים", "די כהנים האבן געלערנט ווי אזוי מען היט אפ דעם ריינעם אויל."),
    ("דער גאלדענער שולחן", "די יוונים האבן אלעס איבערגעקערט, אבער אונטן האבן זיי נישט געקוקט!"),
    ("שששש... שטיל!", "יוונישע סאלדאטן גייען ארום אין דרויסן. קוקט פארזיכטיג ארויס."),
    ("די הייליגע כלים", "גאלדענע לעפל און שיסלען פונעם בית המקדש."),
    ("נענטער צו דער מנורה", "געדענקט: פייער רירט מען קיינמאל נישט אן!"),
    ("שנעל, באהאלט זיך!", "די יוונים קומען צוריק! געפינט א ווייכן ארט."),
    ("דאס קריגעלע!", "אויפ'ן חותם פונעם כהן גדול שטייט דער לעצטער קאוד."),
]
# YIVO-with-points (as in content.py) -> plain Chassidish spelling
WORD_FIX = {"ווו": "וואו", "וווין": "וואוין", "קאד": "קאוד", "אויפן": "אויפ'ן", "נאכן": "נאכ'ן", "מיטן": "מיט'ן",
            "פארזיכטיק": "פארזיכטיג", "הייליקע": "הייליגע", "הונגעריק": "הונגעריג", "ריכטיק": "ריכטיג"}


def chassidish(s):
    s = s.replace("ײ", "יי").replace("װ", "וו").replace("ױ", "וי").replace("־", " ")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[א-ת']+", lambda m: WORD_FIX.get(m.group(0), m.group(0)), s)


def riddle(story):
    s = story.split("רעטעניש:", 1)[1] if "רעטעניש:" in story else story
    end = s.find("?")
    return chassidish(s[: end + 1].strip() if end > 0 else s)


# ------------------------------------------------------------------ line art (black outlines, white fills)
def flame(x, y, s=1.0, lit=True):
    if not lit:
        return f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-6*s}" stroke="{INK}" stroke-width="2.5"/>'
    return (f'<path d="M{x},{y-24*s} C{x+10*s},{y-11*s} {x+9*s},{y} {x},{y} C{x-9*s},{y} {x-10*s},{y-11*s} {x},{y-24*s}Z" fill="#fff" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x},{y-12*s} C{x+4*s},{y-6*s} {x+4*s},{y-1*s} {x},{y-1*s} C{x-4*s},{y-1*s} {x-4*s},{y-6*s} {x},{y-12*s}Z" fill="{INK}"/>')


def tube(d, w=11):
    return (f'<path d="{d}" stroke="{INK}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#fff" stroke-width="{w-5}" fill="none" stroke-linecap="round"/>')


def menorah(lit=8, w=420):
    cx, base = 210, 250
    xs = [30 + i * 45 for i in range(4)] + [255 + i * 45 for i in range(4)]
    p = []
    for x in xs:
        dd = abs(x - cx)
        p.append(tube(f"M{x},120 Q{x},{120 + dd * 0.55} {cx},{120 + dd * 0.62}"))
    p.append(tube(f"M{cx},68 L{cx},{base}", 13))
    p.append(f'<path d="M{cx-62},{base+30} Q{cx},{base-12} {cx+62},{base+30}Z" fill="#fff" stroke="{INK}" stroke-width="3"/>')
    order = sorted(range(8), key=lambda i: -xs[i])          # lit from the right
    for k, x in enumerate(xs):
        p.append(f'<rect x="{x-7}" y="98" width="14" height="24" rx="3" fill="#fff" stroke="{INK}" stroke-width="2.2"/>')
        p.append(flame(x, 96, 1.0, order.index(k) < lit))
    p.append(f'<rect x="{cx-7}" y="46" width="14" height="24" rx="3" fill="#fff" stroke="{INK}" stroke-width="2.2"/>')
    p.append(flame(cx, 44, 1.1, lit > 0))
    return f'<svg viewBox="0 0 420 285" width="{w}" xmlns="http://www.w3.org/2000/svg">{"".join(p)}</svg>'


def jug(w=160):
    return (f'<svg viewBox="0 0 160 200" width="{w}" xmlns="http://www.w3.org/2000/svg" fill="#fff" stroke="{INK}" stroke-width="3.5">'
            f'<path d="M102,62 q34,6 30,40 q-4,22 -18,26" fill="none" stroke-width="7"/>'
            f'<path d="M58,30 h44 v22 q38,22 34,80 q-4,52 -56,54 q-52,-2 -56,-54 q-4,-58 34,-80z"/>'
            f'<rect x="52" y="18" width="56" height="14" rx="5"/>'
            f'<circle cx="80" cy="112" r="28"/><circle cx="80" cy="112" r="22" stroke-width="1.5"/>'
            f'<path d="M80,96 l5,10 11,1 -8,8 3,11 -11,-6 -11,6 3,-11 -8,-8 11,-1z" fill="{INK}" stroke="none"/>'
            f'<path d="M60,50 q-10,28 -7,62" fill="none" stroke-width="2"/></svg>')


def temple(w=520):
    win = "".join(f'<rect x="{80+i*48}" y="100" width="22" height="30" rx="11"/>' for i in range(8) if not 2 < i < 5)
    tops = "".join(f'<rect x="{182+i*20}" y="8" width="12" height="12"/>' for i in range(8))
    stones = "".join(f'<line x1="60" y1="{y}" x2="460" y2="{y}" stroke-width="1"/>' for y in (96, 116, 136))
    return (f'<svg viewBox="0 0 520 170" width="{w}" xmlns="http://www.w3.org/2000/svg" fill="#fff" stroke="{INK}" stroke-width="2.5">'
            f'<line x1="0" y1="152" x2="520" y2="152" stroke-width="3"/>'
            f'<rect x="60" y="80" width="400" height="72"/>{stones}<rect x="180" y="20" width="160" height="132"/>{tops}'
            f'<path d="M232,152 v-46 a28,28 0 0 1 56,0 v46z"/>{win}' + flame(260, 70, 0.9) + "</svg>")


def icon(kind, size=40):
    c = {"phone": '<rect x="16" y="4" width="22" height="46" rx="5"/><rect x="20" y="10" width="14" height="28"/><circle cx="27" cy="44" r="2.5"/>',
         "pencil": '<path d="M10,44 l6,-14 26,-26 8,8 -26,26z"/><path d="M16,30 l8,8"/><path d="M36,10 l8,8"/>',
         "bulb": '<circle cx="27" cy="22" r="15"/><rect x="20" y="37" width="14" height="10" rx="2"/><path d="M22,22 l5,6 5,-6" fill="none"/>',
         "glass": '<circle cx="22" cy="22" r="14"/><path d="M33,33 l14,14" stroke-width="6" stroke-linecap="round"/>',
         "torch": '<path d="M20,26 h14 l-3,24 h-8z"/>' + flame(27, 24, 0.85),
         "seal": '<circle cx="27" cy="27" r="20"/><path d="M27,14 l4,9 10,1 -8,7 3,10 -9,-5 -9,5 3,-10 -8,-7 10,-1z"/>'}[kind]
    return f'<svg viewBox="0 0 54 54" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg" fill="#fff" stroke="{INK}" stroke-width="2.5">{c}</svg>'


def stars(n=18, seed=3):
    import random
    r = random.Random(seed)
    return "".join(f'<span class="star" style="right:{r.uniform(4,94):.1f}%;top:{r.uniform(3,93):.1f}%;font-size:{r.uniform(10,20):.0f}pt">✡</span>' for _ in range(n))


def font_face(fonts):
    out = []
    for f, wgt in [(f"noto-serif-hebrew-{sub}-{w}-normal.woff2", w) for sub in ("hebrew", "latin") for w in (400, 700, 900)]:
        b = base64.b64encode(open(os.path.join(fonts, f), "rb").read()).decode()
        out.append(f"@font-face{{font-family:Heb;src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{wgt}}}")
    return "\n".join(out)


CSS = """
@page{size:8.5in 11in;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Heb,serif;color:#000;direction:rtl;background:#fff}
.page{width:8.5in;height:11in;position:relative;overflow:hidden;page-break-after:always;padding:.6in .62in;background:#fff}
.page:last-child{page-break-after:auto}
.star{position:absolute;color:#000;opacity:.18}
.frame{position:absolute;inset:.3in;border:3px solid #000;border-radius:20px}
.frame:after{content:"";position:absolute;inset:5px;border:1px solid #000;border-radius:15px}
h1,h2,h3{font-weight:900;margin:0}
.center{text-align:center}
.kicker{font-weight:700;font-size:16pt;letter-spacing:.5px}
.title{font-size:54pt;line-height:1.08}
.sub{font-size:19pt;margin-top:6px}
.pill{display:inline-block;border:3px solid #000;font-weight:900;font-size:22pt;padding:6px 30px;border-radius:40px;direction:ltr}
.band{border:3px solid #000;border-radius:16px;padding:10px 20px;display:flex;justify-content:space-between;align-items:center}
.band .n{font-weight:700;font-size:15pt;border:2px solid #000;border-radius:20px;padding:2px 14px}
.band h2{font-size:28pt}
.scroll{border:2px solid #000;border-radius:14px;padding:14px 22px;font-size:16.5pt;line-height:1.6}
.scroll .lab{font-weight:900;font-size:14pt;display:block;margin-bottom:2px;text-decoration:underline}
.riddle{font-size:21pt;line-height:1.55;font-weight:700}
.codebox{display:flex;gap:14px;justify-content:center;direction:ltr}
.codebox div{width:74px;height:90px;border:3px dashed #000;border-radius:12px}
.chips{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.chip{border:2px solid #000;border-radius:30px;padding:6px 12px;font-size:14pt;display:flex;align-items:center;gap:8px;min-height:42px}
.chip .box{width:22px;height:22px;border:2px solid #000;border-radius:5px;flex:none}
.line{display:inline-block;width:2.2in;border-bottom:2px solid #000;height:1.1em}
.leader{display:flex;align-items:center;gap:12px;font-size:17pt;border:2px solid #000;border-radius:14px;padding:8px 18px}
.cards{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}
.card{min-width:0;border:2px solid #000;border-radius:16px;padding:12px 14px;display:flex;gap:12px;align-items:center;min-height:1.95in}
.card>div{min-width:0}
.card .line{width:62%}
.face{width:1in;height:1in;border-radius:50%;border:2px dashed #000;flex:none;display:flex;align-items:center;justify-content:center;font-size:9pt;text-align:center}
.card h3{font-size:16pt}
.card p{margin:2px 0 8px;font-size:12.5pt}
.num{font-weight:900;border:2px solid #000;border-radius:50%;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;font-size:14pt;margin-left:6px}
ol.rules{margin:0;padding:0;list-style:none;counter-reset:r}
ol.rules li{counter-increment:r;margin:0 0 9px;font-size:15pt;line-height:1.45;position:relative;padding-right:42px}
ol.rules li:before{position:absolute;right:0;top:2px;content:counter(r);font-weight:900;border:2px solid #000;border-radius:50%;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center}
.stamp{position:absolute;left:.8in;bottom:.8in;width:1.4in;height:1.4in;border:3px dashed #000;border-radius:50%;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:16pt;transform:rotate(-12deg)}
.foot{position:absolute;bottom:.44in;right:0;left:0;text-align:center;font-size:11pt}
.names{display:grid;grid-template-columns:1fr 1fr;gap:12px 30px;margin:16px auto;width:86%}
.names div{border-bottom:2px solid #000;font-size:20pt;padding:4px 6px;min-height:46px;text-align:center;font-weight:700}
.sig{display:flex;justify-content:space-around;margin-top:22px;font-size:15pt}
.sig div{border-top:2px solid #000;width:2.2in;text-align:center;padding-top:4px}
"""


def page(inner, foot=None):
    return f'<section class="page"><div class="frame"></div>{inner}{f"<div class=foot>{foot}</div>" if foot else ""}</section>'


def build(names):
    def nm(i):
        return f"<b>{html.escape(names[i])}</b>" if names[i] else '<span class="line"></span>'

    P = []
    P.append(page(f"""{stars()}
<div class="center" style="position:relative;margin-top:.3in">
<div class="kicker">א חנוכה'דיגע אוצר זוכעניש פאר זעקס גיבורים</div>
<h1 class="title" style="margin-top:12px">דאס באהאלטענע<br>קריגעלע אויל</h1>
<div class="sub">א שפיל אין הויז, מיט'ן טעלעפאן</div>
<div style="margin:20px auto 0">{menorah(8, 470)}</div>
<div style="margin-top:4px">{temple(520)}</div>
<div style="margin-top:18px"><span class="pill">☎ {PHONE}</span></div>
<div class="sub" style="font-size:15pt;margin-top:10px">רופט אן, הערט זיך צו, און זוכט!</div></div>"""))
    cards = "".join(f"""<div class="card"><div class="face">צייכנט<br>זיך דא</div><div style="flex:1">
<div style="display:flex;align-items:center;gap:8px">{icon(k, 36)}<h3><span class="num">{i+1}</span>{r}</h3></div>
<p>{d}</p><div style="font-size:14pt">נאמען: {nm(i)}</div></div></div>""" for i, (r, d, k) in enumerate(ROLES))
    P.append(page(f"""<div class="center"><div class="kicker">די חבורה</div><h2 style="font-size:34pt">די גיבורים פון חנוכה</h2>
<p style="font-size:15pt;margin:6px 0 16px">זעקס גיבורים, יעדער מיט א וויכטיגע ארבעט. שרייבט אייערע נעמען!</p></div>
<div class="cards">{cards}</div>
<div class="scroll center" style="margin-top:16px;font-size:15.5pt"><span class="lab">די הבטחה</span>
מיר צוזאמען, ווי איין חבורה, וועלן זוכן מיט כח, העלפן איינער דעם אנדערן, און קיינמאל נישט אנרירן קיין פייער!</div>""", "2"))
    P.append(page(f"""<div class="band"><h2>די מעשה</h2><span class="n">אמאל, אין ירושלים</span></div>
<div class="scroll" style="margin-top:14px">די יוונים זענען אריינגעקומען אין בית המקדש און האבן מטמא געווען דעם גאנצן אויל. די מנורה שטייט פינצטער!
נאר ערגעץ וואו איז באהאלטן געבליבן <b>איין קליין קריגעלע ריינעם אויל</b>, מיט'ן חותם פונעם כהן גדול. אכט שטאפלען, אכט רעטענישן און אכט סוד־קאודן פירן צו אים. ווער וועט עס געפינען? איר!</div>
<div style="display:flex;gap:20px;margin-top:18px;align-items:flex-start">
<div style="flex:1"><h3 style="font-size:22pt;margin-bottom:10px">ווי אזוי שפילט מען</h3><ol class="rules">
<li>רופט אן <b style="direction:ltr;unicode-bidi:embed">{PHONE}</b> און שטעלט אן דעם ספיקער.</li>
<li>הערט זיך גוט צו צו דער מעשה און צום רעטעניש.</li>
<li>לייגט אוועק דעם טעלעפאן, <b>נישט אפלייגן!</b> און לויפט זוכן.</li>
<li>ביי יעדן ארט ווארט א צעטל מיט א סוד־קאוד. שרייבט אים אריין אין בוך.</li>
<li>נאכ'ן קלינגל, דריקט דעם קאוד <b>איין נומער יעדעס מאל</b>, און ווארט אויפ'ן קלינגל צווישן יעדן נומער.</li>
<li>שווער? ווארט א ביסל, דער טעלעפאן וועט אייך געבן א רמז.</li>
<li>איז די שמועס איבערגעריסן געווארן? רופט צוריק, הערט זיך צו, און דריקט נאכאמאל די קאודן וואס איר האט שוין.</li>
<li>פייער רירט מען קיינמאל נישט אן!</li></ol></div>
<div style="width:2.1in;text-align:center">{jug(170)}<div style="font-weight:700;font-size:14pt;margin-top:6px">דער ציל: דאס קריגעלע מיט'ן חותם!</div></div></div>""", "3"))
    for i, st in enumerate(STAGES):
        lead = i % 6
        chips = "".join(f'<div class="chip"><span class="box"></span>{html.escape(names[k]) if names[k] else f"גיבור {k+1}"}</div>' for k in range(6))
        title, scene = CHAPTERS[i]
        P.append(page(f"""<div class="band"><h2>{title}</h2><span class="n">שטאפל {i+1} פון 8</span></div>
<div class="center" style="margin:8px 0 2px">{menorah(i + 1, 300)}</div>
<p class="center" style="font-size:15pt;margin:0 0 12px">{scene}</p>
<div class="scroll"><span class="lab">דער רעטעניש</span><div class="riddle">{riddle(st['story'])}</div></div>
<div class="leader" style="margin-top:14px">{icon(ROLES[lead][2], 34)}<span>דער פירער פון דעם שטאפל: {nm(lead)}</span></div>
<div style="margin-top:18px" class="center"><div style="font-weight:700;font-size:15pt;margin-bottom:8px">שרייבט דא אריין דעם סוד־קאוד</div>
<div class="codebox">{''.join('<div></div>' for _ in st['code'])}</div></div>
<div style="margin-top:20px;width:70%"><div style="font-weight:700;font-size:14pt;margin-bottom:8px">ווער האט געפונען? צייכנט אן ✔</div><div class="chips">{chips}</div></div>
<div class="stamp">געפונען!<br>✔</div>""", str(i + 4)))
    nl = "".join(f"<div>{html.escape(n) if n else ''}</div>" for n in names)
    P.append(page(f"""<div class="center">{menorah(8, 330)}
<div style="display:flex;justify-content:center;align-items:center;gap:18px">{jug(70)}<div class="kicker" style="font-size:22pt">תעודת כבוד</div>{jug(70)}</div>
<h1 style="font-size:46pt">גיבורי חנוכה</h1>
<p style="font-size:17pt;line-height:1.6;margin:10px 30px">דערמיט ווערט באשטעטיגט, אז די זעקס העלדישע גיבורים<br>האבן געפונען <b>דאס קריגעלע ריינעם אויל</b> מיט'ן גאנצן חותם פונעם כהן גדול,<br>און געהאלפן אנצינדן די מנורה אין בית המקדש!</p>
<div class="names">{nl}</div>
<div style="font-weight:900;font-size:26pt;margin-top:4px">א פריילעכן חנוכה!</div>
<div style="font-size:14pt">חנוכה תשפ״ז</div>
<div class="sig"><div>טאטע</div><div>מאמע</div></div></div>""", "12"))
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", default="")
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    names = [n.strip() for n in a.names.split(",")] if a.names else []
    names = (names + [""] * 6)[:6]
    pages = build(names)
    assert len(pages) == 12, len(pages)
    doc = f'<!DOCTYPE html><html lang="yi" dir="rtl"><head><meta charset="utf-8"><style>{font_face(a.fonts)}{CSS}</style></head><body>{"".join(pages)}</body></html>'
    htmlp = os.path.splitext(a.out)[0] + ".html"
    open(htmlp, "w", encoding="utf-8").write(doc)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={a.out}", "file://" + os.path.abspath(htmlp)], check=True, capture_output=True)
    os.remove(htmlp)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
