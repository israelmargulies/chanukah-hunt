# כאַניקע־שאַץ־זוכעניש — אַ וועגווײַזער פֿאַר עלטערן
# Chanukah Treasure Hunt — Parent Guide

**Call:** +1 (514) 900-4850  ·  **Players:** ages ~5–12, best in a team with one phone on speaker  ·  **Time:** 20–40 minutes

## The story
The Greeks defiled the oil in the Beis Hamikdash. The children must find the one small jug of pure oil with the
Kohen Gadol's seal, so the Menorah can be lit. Eight riddles lead them around the house; at each hiding place a card
holds a secret code that unlocks the next part of the story. The last code is written on the jug's "seal".

## Prepare (about 15 minutes)
1. Print **cards.html** (open https://israelmargulies.github.io/chanukah-hunt/cards.html and print). Cut out the 7 cards and the jug seal label.
2. Hide each card in its place (table below). Stick the **seal label** on a small jar or jug and put a prize inside
   (chocolate coins, a dreidel, a small toy, a note for a Chanukah gelt reward).
3. Hide the jug in the pantry (or change the last riddle's place — see "Changing places").
4. Put the phone on speaker. Tell the children: *do not hang up — put the phone down and run to search.*
5. Safety: stage 6 sends children to the Shabbos candlesticks. Make sure nothing is lit nearby, and stay close.

| # | Hiding place (put this card here) | Code on the card |
|---|---|---|
| 1 | Where the family's shoes are kept (shoe rack / by the front door) — inside a shoe works well<br>וווּ מען לאָזט איבער די שיך — אפֿשר אין אַ שוך אַליין | **4 7** (Card 1) |
| 2 | Bookcase of sforim — between two sforim<br>צווישן די ספֿאָרים אין ספֿאָרים־שאַנק | **2 5** (Card 2) |
| 3 | Under the dining-room table — taped to the underside<br>אונטער דעם עס־טיש — צוגעקלעפּט פֿון אונטן | **8 3** (Card 3) |
| 4 | Main window — on the windowsill or behind the curtain<br>בײַם גרויסן פֿענצטער — אויפֿן פֿענצטער־ברעט אָדער הינטער דעם פֿאָרהאַנג | **9 1 6** (Card 4) |
| 5 | Kitchen drawer where the spoons are kept<br>אין קיך, אין שופֿלאָד וווּ מען האַלט די לעפֿל | **3 7 2** (Card 5) |
| 6 | Next to the (UNLIT) Shabbos candlesticks — never near a flame<br>נעבן די שאַבעס־לײַכטער — נאָר ווען זיי זענען נישט אָנגעצונדן | **5 4 8** (Card 6) |
| 7 | Under a cushion of the living-room sofa<br>אונטער אַ קישן פֿון דער סאָפֿע אין סאַלאָן | **1 6 0** (Card 7) |
| 8 | THE JUG: hide a small jar/jug with a 'seal' label in the pantry (food cupboard). Put the prize inside.<br>דאָס קריגעלע מיטן זיגל — אין דער שפּײַזקאַמער (שאַפֿע מיט עסנוואַרג) | **7 2 9** (Seal label on the jug) |

## How the call works
* The intro plays, then a short pause: pressing **\*** there resumes an earlier game (it asks "stage 2? … stage 8?" — press 1 at the right one). Otherwise the game starts.
* Each stage: a story and riddle, then a **ding**. Music plays while the children search.
* When they find the card, they press the code **one digit at a time, waiting for the ding between digits**.
* A wrong digit gives a buzz and a hint, or "the code isn't right, try again from the start". Wrong codes and silence can never skip ahead.
* If nobody presses anything, hints get stronger each round (about every 45 seconds). After about 6–7 minutes on one stage the call says goodbye
  and hangs up so it doesn't run up charges; call back, press **\*** and pick the stage to continue.
* The victory: drum roll, a festive tune, the Chanukah miracle, and a fanfare.

## Codes at a glance (keep this away from the kids!)
Stage 1: `47`  Stage 2: `25`  Stage 3: `83`  Stage 4: `916`  Stage 5: `372`  Stage 6: `548`  Stage 7: `160`  Stage 8: `729`  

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
