#!/usr/bin/env python3
"""Build the 12-page Yiddish player booklet (booklet.html -> PDF via headless Chrome).

  python tools/build_booklet.py [--names "שלמה,רחל,..."] --fonts /path/to/woff2 --out booklet.pdf
Without --names the name spots are blank lines to write on.
Never prints codes or hiding places, so the booklet can't spoil the hunt.
"""
import os, sys, argparse, base64, subprocess, html
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES

PHONE = "514-900-4850"
ROLES = [
    ("טעלעפֿאָן־שומר", "האַלט דעם טעלעפֿאָן און פּאַסט אַז מען זאָל נישט אָפּלייגן", "phone"),
    ("קאָד־שרײַבער", "שרײַבט אַרײַן יעדן געהיימען קאָד אין בוך", "pencil"),
    ("רעטעניש־קלוגער", "טראַכט אויס די רעטענישן מיט אַ קלאָרן קאָפּ", "bulb"),
    ("שאַץ־זוכער", "לויפֿט ערשט צו זוכן אין יעדן ווינקל", "glass"),
    ("ליכט־טרעגער", "האַלט די לאַמטערן אין די פֿינצטערע ערטער", "torch"),
    ("זיגל־היטער", "היט אָפּ די געפֿונענע צעטעלעך ביזן סוף", "seal"),
]
CHAPTERS = [
    ("בײַם טויער", "דער שומר בײַם טויער פֿונעם בית המקדש וואַרט אויף אײַך."),
    ("די הייליקע בלעטער", "די כּהנים האָבן געלערנט ווי אַזוי מען היט דעם ריינעם אויל."),
    ("דער גאָלדענער טיש", "די גריכן האָבן אַלץ איבערגעקערט, אָבער אונטן האָבן זיי נישט געקוקט!"),
    ("שאַ, שטיל!", "גריכישע סאָלדאַטן גייען אַרום אין דרויסן. קוקט פֿאָרזיכטיק אַרויס."),
    ("די הייליקע כּלים", "גאָלדענע לעפֿל און שיסלען פֿון בית המקדש."),
    ("נענטער צו דער מענורה", "געדענקט: פֿײַער רירט מען קיינמאָל נישט אָן!"),
    ("שנעל, באַהאַלט זיך!", "די גריכן קומען צוריק! געפֿינט אַ ווייכן אָרט."),
    ("דאָס קריגעלע!", "אויפֿן זיגל פֿונעם כּהן גדול שטייט דער לעצטער קאָד."),
]


def riddle(story):
    s = story
    for key in ("רעטעניש:",):
        if key in s:
            s = s.split(key, 1)[1]
    end = s.find("?")
    return s[: end + 1].strip() if end > 0 else s


# ------------------------------------------------------------------ art (inline SVG)
GOLD, BLUE, NAVY, CREAM, FLAME = "#e0a526", "#2a5cc4", "#14275e", "#fff8e8", "#ff8a1f"


def flame(x, y, s=1.0, lit=True):
    if not lit:
        return f'<rect x="{x-1.5*s}" y="{y-2*s}" width="{3*s}" height="{4*s}" rx="1" fill="#555"/>'
    return (f'<path d="M{x},{y-22*s} C{x+9*s},{y-10*s} {x+8*s},{y} {x},{y} C{x-8*s},{y} {x-9*s},{y-10*s} {x},{y-22*s}Z" fill="{FLAME}"/>'
            f'<path d="M{x},{y-13*s} C{x+4*s},{y-6*s} {x+4*s},{y} {x},{y} C{x-4*s},{y} {x-4*s},{y-6*s} {x},{y-13*s}Z" fill="#ffe066"/>')


def menorah(lit=8, w=420):
    """Classic 8+shamash menorah; candles lit from the right (as one lights)."""
    parts = []
    cx, base = 210, 250
    xs = [30 + i * 45 for i in range(4)] + [255 + i * 45 for i in range(4)]
    for k, x in enumerate(xs):
        d = abs(x - cx)
        parts.append(f'<path d="M{x},{120} Q{x},{120 + d * 0.55} {cx},{120 + d * 0.62}" stroke="{GOLD}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    parts.append(f'<rect x="{cx-6}" y="70" width="12" height="{base-70}" fill="{GOLD}" rx="4"/>')
    parts.append(f'<path d="M{cx-60},{base+30} Q{cx},{base-10} {cx+60},{base+30}Z" fill="{GOLD}"/>')
    order = sorted(range(8), key=lambda i: -xs[i])  # rightmost first
    for k, x in enumerate(xs):
        on = order.index(k) < lit
        parts.append(f'<rect x="{x-7}" y="100" width="14" height="22" rx="3" fill="{"#fff" if on else "#cfd6ea"}" stroke="{GOLD}" stroke-width="2"/>')
        parts.append(flame(x, 98, 1.0, on))
    parts.append(f'<rect x="{cx-7}" y="50" width="14" height="22" rx="3" fill="#fff" stroke="{GOLD}" stroke-width="2"/>')
    parts.append(flame(cx, 48, 1.1, lit > 0))
    return f'<svg viewBox="0 0 420 285" width="{w}" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>'


def jug(w=160):
    return (f'<svg viewBox="0 0 160 200" width="{w}" xmlns="http://www.w3.org/2000/svg">'
            f'<ellipse cx="80" cy="188" rx="55" ry="8" fill="#0002"/>'
            f'<path d="M58,30 h44 v22 q38,22 34,80 q-4,52 -56,54 q-52,-2 -56,-54 q-4,-58 34,-80z" fill="#c9792f" stroke="#7a4313" stroke-width="4"/>'
            f'<path d="M102,62 q34,6 30,40 q-4,22 -18,26" fill="none" stroke="#7a4313" stroke-width="8"/>'
            f'<rect x="52" y="20" width="56" height="14" rx="5" fill="#7a4313"/>'
            f'<circle cx="80" cy="112" r="28" fill="{GOLD}" stroke="#8a5a00" stroke-width="4"/>'
            f'<path d="M80,94 l5,11 12,1 -9,8 3,12 -11,-6 -11,6 3,-12 -9,-8 12,-1z" fill="#8a5a00"/>'
            f'<path d="M60,48 q-10,30 -6,70" stroke="#fff6" stroke-width="7" fill="none" stroke-linecap="round"/></svg>')


def temple(w=520):
    return (f'<svg viewBox="0 0 520 170" width="{w}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="0" y="150" width="520" height="20" fill="#d8c39a"/>'
            f'<rect x="60" y="80" width="400" height="72" fill="#f3e3bd" stroke="#b8975a" stroke-width="3"/>'
            f'<rect x="180" y="20" width="160" height="132" fill="#f7ead0" stroke="#b8975a" stroke-width="3"/>'
            f'<rect x="232" y="78" width="56" height="74" rx="28" fill="{NAVY}"/>'
            + "".join(f'<rect x="{80+i*48}" y="100" width="22" height="30" rx="11" fill="#b8975a55"/>' for i in range(8) if not 2 < i < 5)
            + "".join(f'<rect x="{182+i*20}" y="10" width="12" height="12" fill="#f7ead0" stroke="#b8975a" stroke-width="2"/>' for i in range(8))
            + flame(260, 70, 0.9) + '</svg>')


def icon(kind, size=54):
    c = {"phone": f'<rect x="16" y="4" width="22" height="46" rx="5" fill="{NAVY}"/><rect x="19" y="10" width="16" height="28" fill="#9cc3ff"/><circle cx="27" cy="44" r="3" fill="#fff"/>',
         "pencil": f'<path d="M10,44 l6,-14 26,-26 8,8 -26,26z" fill="{GOLD}"/><path d="M10,44 l6,-14 8,8z" fill="#f4d3a0"/><path d="M36,10 l8,8" stroke="#e57" stroke-width="6"/>',
         "bulb": f'<circle cx="27" cy="22" r="15" fill="#ffe066" stroke="{GOLD}" stroke-width="3"/><rect x="20" y="36" width="14" height="10" rx="2" fill="#999"/><path d="M22,22 l5,6 5,-6" stroke="{GOLD}" stroke-width="2" fill="none"/>',
         "glass": f'<circle cx="22" cy="22" r="14" fill="#cfe6ff" stroke="{NAVY}" stroke-width="5"/><path d="M33,33 l14,14" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>',
         "torch": f'<path d="M20,24 h14 l-3,26 h-8z" fill="#8a5a00"/>' + flame(27, 24, 0.9),
         "seal": f'<circle cx="27" cy="27" r="20" fill="#c0392b"/><path d="M27,13 l4,9 10,1 -8,7 3,10 -9,-5 -9,5 3,-10 -8,-7 10,-1z" fill="#ffd9d2"/>'}[kind]
    return f'<svg viewBox="0 0 54 54" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{c}</svg>'


def stars(n=24, seed=3):
    import random
    r = random.Random(seed)
    return "".join(f'<span class="star" style="right:{r.uniform(2,96):.1f}%;top:{r.uniform(1,96):.1f}%;font-size:{r.uniform(8,18):.0f}pt">✦</span>' for _ in range(n))


def font_face(fonts):
    out = []
    for fam, f, wgt in [("Frank", "frank-ruhl-libre-hebrew-400-normal.woff2", 400), ("Frank", "frank-ruhl-libre-hebrew-700-normal.woff2", 700),
                        ("Frank", "frank-ruhl-libre-hebrew-900-normal.woff2", 900), ("Suez", "suez-one-hebrew-400-normal.woff2", 400),
                        ("Secular", "secular-one-hebrew-400-normal.woff2", 400), ("NotoHeb", "noto-sans-hebrew-hebrew-700-normal.woff2", 700),
                        ("NotoHeb", "noto-sans-hebrew-hebrew-400-normal.woff2", 400)]:
        b = base64.b64encode(open(os.path.join(fonts, f), "rb").read()).decode()
        out.append(f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{wgt}}}")
    return "\n".join(out)


CSS = f"""
@page{{size:8.5in 11in;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Frank,NotoHeb,serif;color:#1b1b2f;direction:rtl}}
.page{{width:8.5in;height:11in;position:relative;overflow:hidden;page-break-after:always;padding:.55in .6in;background:{CREAM}}}
.page:last-child{{page-break-after:auto}}
.night{{background:radial-gradient(ellipse at 50% 30%,#2b4aa0 0%,{NAVY} 60%,#0a1433 100%);color:#fff}}
.star{{position:absolute;color:#ffe9a8;opacity:.7}}
.frame{{position:absolute;inset:.28in;border:3px solid {GOLD};border-radius:22px;pointer-events:none}}
.frame:after{{content:"";position:absolute;inset:6px;border:1px solid {GOLD}88;border-radius:17px}}
h1,h2,h3{{font-family:Suez,Frank,serif;font-weight:400;margin:0}}
.center{{text-align:center}}
.kicker{{font-family:Secular,NotoHeb;letter-spacing:.5px;color:{GOLD};font-size:15pt}}
.title{{font-size:50pt;line-height:1.05;color:#fff;text-shadow:0 3px 0 #0006}}
.title span{{color:{GOLD}}}
.sub{{font-size:19pt;margin-top:8px;color:#dfe8ff}}
.pill{{display:inline-block;background:{GOLD};color:{NAVY};font-family:Secular,NotoHeb;font-size:20pt;padding:8px 28px;border-radius:40px;direction:ltr}}
.band{{background:{NAVY};color:#fff;border-radius:18px;padding:14px 22px;display:flex;justify-content:space-between;align-items:center}}
.band .n{{font-family:Secular;font-size:15pt;color:{GOLD}}}
.band h2{{font-size:28pt}}
.scroll{{background:#fffdf6;border:2px solid #e4cf9f;border-radius:16px;padding:18px 24px;box-shadow:0 4px 0 #e4cf9f;font-size:17pt;line-height:1.6}}
.scroll .lab{{font-family:Secular;color:{BLUE};font-size:13pt;display:block;margin-bottom:4px}}
.riddle{{font-size:21pt;line-height:1.55;font-weight:700;color:{NAVY}}}
.codebox{{display:flex;gap:14px;justify-content:center;direction:ltr}}
.codebox div{{width:74px;height:90px;border:3px dashed {BLUE};border-radius:14px;background:#fff}}
.chips{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
.chip{{border:2px solid {GOLD};border-radius:30px;padding:7px 12px;font-size:14pt;display:flex;align-items:center;gap:8px;background:#fff;min-height:44px}}
.chip .box{{width:22px;height:22px;border:2px solid {NAVY};border-radius:6px;flex:none}}
.line{{display:inline-block;min-width:2.4in;border-bottom:2px solid {NAVY};height:1.1em}}
.leader{{display:flex;align-items:center;gap:12px;font-size:17pt;background:#e9f0ff;border-radius:14px;padding:10px 18px}}
.cards{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}}
.card{{min-width:0;background:#fff;border:2px solid {GOLD};border-radius:18px;padding:12px 14px;display:flex;gap:12px;align-items:center;min-height:1.95in}}
.face{{width:1in;height:1in;border-radius:50%;border:3px dashed {BLUE};flex:none;display:flex;align-items:center;justify-content:center;font-size:9pt;color:#8aa;text-align:center}}
.card>div{{min-width:0}} .card .line{{min-width:0;width:62%}} .card h3{{font-size:14.5pt;color:{NAVY}}}
.card p{{margin:2px 0 8px;font-size:12.5pt;color:#444}}
.num{{font-family:Secular;background:{NAVY};color:{GOLD};border-radius:50%;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;font-size:14pt;margin-left:6px}}
ol.rules{{margin:0;padding-right:0;list-style:none;counter-reset:r}}
ol.rules li{{counter-increment:r;margin:0 0 9px;font-size:15pt;line-height:1.45;position:relative;padding-right:42px}}
ol.rules li:before{{position:absolute;right:0;top:2px;content:counter(r);font-family:Secular;background:{GOLD};color:{NAVY};border-radius:50%;min-width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center}}
.stamp{{position:absolute;left:.75in;bottom:.75in;width:1.45in;height:1.45in;border:4px dashed #c0392b;border-radius:50%;color:#c0392b;display:flex;align-items:center;justify-content:center;text-align:center;font-family:Suez;font-size:15pt;transform:rotate(-12deg);opacity:.85}}
.foot{{position:absolute;bottom:.42in;right:0;left:0;text-align:center;font-family:Secular;font-size:11pt;color:#9a8a66}}
.cert{{background:radial-gradient(circle at 50% 20%,#fffaf0,#fbeecb)}}
.cert h1{{font-size:44pt;color:{NAVY}}}
.names{{display:grid;grid-template-columns:1fr 1fr;gap:12px 30px;margin:16px auto;width:88%}}
.names div{{border-bottom:2px solid {GOLD};font-size:20pt;padding:4px 6px;min-height:46px;text-align:center;font-weight:700;color:{NAVY}}}
.sig{{display:flex;justify-content:space-around;margin-top:20px;font-size:14pt}}
.sig div{{border-top:2px solid {NAVY};width:2.2in;text-align:center;padding-top:4px}}
"""


def page(inner, cls="", frame=True, foot=None):
    return f'<section class="page {cls}">{"<div class=frame></div>" if frame else ""}{inner}{f"<div class=foot>{foot}</div>" if foot else ""}</section>'


def build(names):
    def nm(i):
        return f"<b>{html.escape(names[i])}</b>" if names[i] else '<span class="line"></span>'

    P = []
    # 1 cover
    P.append(page(f"""{stars(40)}
<div class="center" style="position:relative;margin-top:.35in">
<div class="kicker">אַ טעלעפֿאָן־אַוואַנטורע פֿאַר זעקס העלדן</div>
<h1 class="title" style="margin-top:14px">דאָס פֿאַרבאָרגענע<br><span>קריגעלע אויל</span></h1>
<div class="sub">אַ חנוכה שאַץ־זוכעניש אין שטוב</div>
<div style="margin:22px auto 0">{menorah(8, 470)}</div>
<div style="margin-top:6px">{temple(520)}</div>
<div style="margin-top:18px"><span class="pill">☎ {PHONE}</span></div>
<div class="sub" style="font-size:14pt;margin-top:10px">רופֿט אָן, הערט זיך צו, און זוכט!</div></div>""", "night"))
    # 2 team
    cards = "".join(f"""<div class="card"><div class="face">צייכנט<br>זיך דאָ</div><div style="flex:1">
<div style="display:flex;align-items:center;gap:8px">{icon(k, 40)}<h3><span class="num">{i+1}</span>{r}</h3></div>
<p>{d}</p><div style="font-size:14pt">נאָמען: {nm(i)}</div></div></div>""" for i, (r, d, k) in enumerate(ROLES))
    P.append(page(f"""<div class="center"><div class="kicker">די מאַנשאַפֿט</div><h2 style="font-size:34pt;color:{NAVY}">דער אָרדן פֿונעם ריינעם אויל</h2>
<p style="font-size:15pt;margin:6px 0 18px">זעקס העלדן, יעדער מיט אַ וויכטיקער אַרבעט. שרײַבט אײַערע נעמען!</p></div>
<div class="cards">{cards}</div>
<div class="scroll center" style="margin-top:18px;font-size:15pt"><span class="lab">די שבֿועה</span>
מיר צוזאַמען, ווי איין מאַנשאַפֿט, וועלן זוכן מיט קוראַזש, העלפֿן איינער דעם אַנדערן, און קיינמאָל נישט אָנרירן קיין פֿײַער!</div>""", foot="2"))
    # 3 story + rules
    P.append(page(f"""<div class="band"><h2>די מעשה</h2><span class="n">לאַנג, לאַנג צוריק אין ירושלים</span></div>
<div class="scroll" style="margin-top:16px">די גריכן זענען אַרײַנגעקומען אין בית המקדש און האָבן געמאַכט אומריין דעם גאַנצן אויל. די מענורה שטייט פֿינצטער!
נאָר עפּעס וווּ איז באַהאַלטן געבליבן <b>איין קליין קריגעלע ריינעם אויל</b>, מיטן זיגל פֿונעם כּהן גדול. אַכט שטאַפּלען, אַכט רעטענישן, און אַכט געהיימע קאָדן פֿירן צו אים. ווער וועט עס געפֿינען? איר!</div>
<div style="display:flex;gap:20px;margin-top:20px;align-items:flex-start">
<div style="flex:1"><h3 style="font-size:22pt;color:{NAVY};margin-bottom:10px">ווי אַזוי שפּילט מען</h3><ol class="rules">
<li>רופֿט <b style="direction:ltr;unicode-bidi:embed">{PHONE}</b> און שטעלט אָן דעם רעדער (ספּיקער).</li>
<li>הערט זיך צו צו דער מעשה און צום רעטעניש.</li>
<li>לייגט אַוועק דעם טעלעפֿאָן, <b>נישט אָפּלייגן!</b> און לויפֿט זוכן.</li>
<li>אין יעדן אָרט וואַרט אַ צעטעלע מיט אַ געהיימען קאָד. שרײַבט אים אַרײַן אין בוך.</li>
<li>נאָכן קלינגל, דריקט דעם קאָד, <b>איין ציפֿער אויפֿאַמאָל</b>, און וואַרט אויפֿן קלינגל צווישן יעדן ציפֿער.</li>
<li>שווער? וואַרט אַ ביסל, דער טעלעפֿאָן גיט אַ רמז.</li>
<li>האָט זיך דער טעלעפֿאָן איבערגעריסן? רופֿט צוריק, דריקט <b>✱</b> און קלײַבט אויס אײַער שטאַפּל.</li>
<li>פֿײַער רירט מען קיינמאָל נישט אָן!</li></ol></div>
<div style="width:2.1in;text-align:center">{jug(170)}<div style="font-family:Secular;color:{NAVY};font-size:13pt;margin-top:6px">דער ציל: דאָס קריגעלע מיטן זיגל!</div></div></div>""", foot="3"))
    # 4-11 stages
    for i, st in enumerate(STAGES):
        lead = i % 6
        chips = "".join(f'<div class="chip"><span class="box"></span>{html.escape(names[k]) if names[k] else f"העלד {k+1}"}</div>' for k in range(6))
        title, scene = CHAPTERS[i]
        P.append(page(f"""<div class="band"><h2>{title}</h2><span class="n">שטאַפּל {i+1} פֿון 8</span></div>
<div class="center" style="margin:6px 0 2px">{menorah(i + 1, 300)}</div>
<p class="center" style="font-size:15pt;margin:0 0 12px;color:#555">{scene}</p>
<div class="scroll"><span class="lab">🔍 דער רעטעניש</span><div class="riddle">{riddle(st['story'])}</div></div>
<div class="leader" style="margin-top:16px">{icon(ROLES[lead][2], 38)}<span>דער שטאַפּל־פֿירער: {nm(lead)}</span></div>
<div style="margin-top:18px" class="center"><div style="font-family:Secular;font-size:15pt;color:{BLUE};margin-bottom:8px">שרײַבט דאָ אַרײַן דעם געהיימען קאָד</div>
<div class="codebox">{''.join('<div></div>' for _ in st['code'])}</div></div>
<div style="margin-top:20px;width:72%"><div style="font-family:Secular;font-size:14pt;color:{NAVY};margin-bottom:8px">ווער האָט געפֿונען? צייכנט אָן ✔</div><div class="chips">{chips}</div></div>
<div class="stamp">געפֿונען!<br>✔</div>""", foot=str(i + 4)))
    # 12 certificate
    nl = "".join(f"<div>{html.escape(n) if n else ''}</div>" for n in names)
    P.append(page(f"""<div class="center" style="position:relative">{menorah(8, 330)}
<div style="display:flex;justify-content:center;align-items:center;gap:18px">{jug(80)}<div class="kicker" style="color:#8a5a00;font-size:20pt">כּבֿוד־בריוו</div>{jug(80)}</div>
<h1>העלדן פֿון חנוכה</h1>
<p style="font-size:17pt;line-height:1.6;margin:10px 40px">דערמיט ווערט באַשטעטיקט, אַז די זעקס טאַפּפֿערע העלדן<br>האָבן געפֿונען <b>דאָס קריגעלע ריינעם אויל</b>, מיטן גאַנצן זיגל פֿונעם כּהן גדול,<br>און געהאָלפֿן אָנצינדן די מענורה אין בית המקדש!</p>
<div class="names">{nl}</div>
<div style="font-family:Suez;font-size:24pt;color:#c0392b;margin-top:6px">אַ פֿריילעכן חנוכה!</div>
<div style="font-size:14pt;color:#555">חנוכה תשפ״ז</div>
<div class="sig"><div>טאַטע</div><div>מאַמע</div></div>
</div>""", "cert", foot="12"))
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
    print("wrote", a.out)


if __name__ == "__main__":
    main()
