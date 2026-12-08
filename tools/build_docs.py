#!/usr/bin/env python3
"""Write organizer.md (parent guide), cards.html (printable code cards) and RECORDING-SCRIPT.md."""
import os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES, LINES, BASE_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHONE = "+1 (514) 900-4850"

g = [f"""# כאַניקע־שאַץ־זוכעניש — אַ וועגווײַזער פֿאַר עלטערן
# Chanukah Treasure Hunt — Parent Guide

**Call:** {PHONE}  ·  **Players:** ages ~5–12, best in a team with one phone on speaker  ·  **Time:** 20–40 minutes

## The story
The Greeks defiled the oil in the Beis Hamikdash. The children must find the one small jug of pure oil with the
Kohen Gadol's seal, so the Menorah can be lit. Eight riddles lead them around the house; at each hiding place a card
holds a secret code that unlocks the next part of the story. The last code is written on the jug's "seal".

## Prepare (about 15 minutes)
1. Print **cards.html** (open {BASE_URL}/cards.html and print). Cut out the 7 cards and the jug seal label.
2. Hide each card in its place (table below). Stick the **seal label** on a small jar or jug and put a prize inside
   (chocolate coins, a dreidel, a small toy, a note for a Chanukah gelt reward).
3. Hide the jug in the pantry (or change the last riddle's place — see "Changing places").
4. Put the phone on speaker. Tell the children: *do not hang up — put the phone down and run to search.*
5. Safety: stage 6 sends children to the Shabbos candlesticks. Make sure nothing is lit nearby, and stay close.

| # | Hiding place (put this card here) | Code on the card |
|---|---|---|
"""]
for i, st in enumerate(STAGES, 1):
    what = "Seal label on the jug" if i == 8 else f"Card {i}"
    g.append(f"| {i} | {st['place_en']}<br>{st['place_yi']} | **{' '.join(st['code'])}** ({what}) |\n")
g.append(f"""
## How the call works
* The intro plays, then a short pause: pressing **\\*** there resumes an earlier game (it asks "stage 2? … stage 8?" — press 1 at the right one). Otherwise the game starts.
* Each stage: a story and riddle, then a **ding**. Music plays while the children search.
* When they find the card, they press the code **one digit at a time, waiting for the ding between digits**.
* A wrong digit gives a buzz and a hint, or "the code isn't right, try again from the start". Wrong codes and silence can never skip ahead.
* If nobody presses anything, hints get stronger each round (about every 45 seconds). After about 6–7 minutes on one stage the call says goodbye
  and hangs up so it doesn't run up charges; call back, press **\\*** and pick the stage to continue.
* The victory: drum roll, a festive tune, the Chanukah miracle, and a fanfare.

## Codes at a glance (keep this away from the kids!)
""")
for i, st in enumerate(STAGES, 1):
    g.append(f"Stage {i}: `{st['code']}`  ")
g.append("""

## Changing places, codes or wording
Everything lives in `tools/content.py`. Edit it on GitHub and save: the "Generate Yiddish audio" workflow re-records
the narration and rebuilds the call files automatically (about 5–10 minutes). Re-print the cards afterwards.

## Record the narration (needed once, about 20 minutes)
There is no reliable Yiddish computer voice, so the story is told in a real voice: yours (or a grandparent's or a
friend's). Open **RECORDING-SCRIPT.md** and record each line with your phone's voice recorder. Name each file
exactly as shown (e.g. `s1_story.m4a`). Any format works (m4a, mp3, wav, ogg).
Then on GitHub open the **recordings** folder, choose **Add file → Upload files**, drop the files and commit.
The workflow trims silence, evens out the volume, puts music under the story lines and the victory, and publishes
everything in about 2 minutes. You can upload a few lines at a time. Lines that aren't recorded yet are skipped,
so the game still runs with music and dings.
""")
open(os.path.join(ROOT, "organizer.md"), "w", encoding="utf-8").write("".join(g))

cards = []
for i, st in enumerate(STAGES, 1):
    big = " ".join(st["code"])
    if i < 8:
        cards.append(f"""<div class="card"><div class="t">סוד־צעטעלע {i}</div><div class="m">🕎</div>
<div class="code">{big}</div><div class="s">דריקט דעם קאָד, איין ציפֿער נאָך דעם אַנדערן, נאָך יעדן קלינגל</div></div>""")
    else:
        cards.append(f"""<div class="card seal"><div class="t">זיגל פֿונעם קויען גאָדל</div><div class="m">🫙</div>
<div class="code">{big}</div><div class="s">ריינער אייל · בייס־האַמיקדעש</div></div>""")
page = f"""<!DOCTYPE html><html lang="yi" dir="rtl"><head><meta charset="utf-8"><title>Chanukah hunt cards</title>
<style>
body{{font-family:'Frank Ruhl Libre','David',serif;margin:0;padding:10mm;background:#fff}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:8mm}}
.card{{border:3px dashed #1d3f8a;border-radius:14px;padding:8mm;text-align:center;break-inside:avoid;background:#f5f8ff}}
.seal{{border:4px double #b8860b;background:#fff8e1;border-radius:50%;aspect-ratio:1;display:flex;flex-direction:column;justify-content:center}}
.t{{font-size:22pt;color:#1d3f8a;font-weight:bold}} .seal .t{{color:#8a5a00}}
.m{{font-size:30pt}} .code{{font-size:54pt;font-weight:bold;letter-spacing:6pt;direction:ltr;font-family:Arial,sans-serif}}
.s{{font-size:12pt;color:#444}} .note{{direction:ltr;font-family:Arial;font-size:10pt;color:#666;margin-bottom:6mm}}
@media print{{.note{{display:none}}}}
</style></head><body><div class="note">Print, cut out, and hide each card (see organizer.md). The round seal goes on the jug. Call {PHONE}.</div>
<div class="grid">{''.join(cards)}</div></body></html>"""
open(os.path.join(ROOT, "cards.html"), "w", encoding="utf-8").write(page)

order = ["intro", "resume_offer", "resume_intro"] + [f"resume_{n}" for n in range(2, 9)] + ["resume_none"]
for i in range(1, 9):
    order += [f"s{i}_story", f"s{i}_hint1", f"s{i}_hint2"]
order += ["remind", "wrong_code", "giveup", "victory"]
r = ["# Recording script / רעקאָרדירונג־טעקסט\n\n",
     "Record each line with any phone voice recorder and name the file exactly as shown (any format: m4a, mp3, wav, ogg).\n",
     "Upload them to the `recordings/` folder on GitHub (Add file → Upload files). Music and the ding are added automatically.\n",
     "Tips: lively, warm storyteller voice, a bit slower than normal speech, quiet room, phone ~20 cm from your mouth.\n\n"]
for k in order:
    fn = k + ".m4a"
    r.append(f"### `{fn}`\n\n<div dir=\"rtl\">{html.escape(LINES[k])}</div>\n\n")
open(os.path.join(ROOT, "RECORDING-SCRIPT.md"), "w", encoding="utf-8").write("".join(r))
print("docs written")
