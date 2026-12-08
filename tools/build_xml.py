#!/usr/bin/env python3
"""Generate every Plivo XML file for the hunt into the repository root.

Flow design (see README "How the keypad logic works"):
  start.xml      intro; press * within a few seconds to resume, otherwise stage 1
  resume*.xml    "Stage 2? press 1" ... "Stage 8? press 1", else start over
  sN.xml         story + riddle for stage N, then the hunt-wait loop
  sN-wK.xml      wait loop K=1..WAIT_LOOPS: music while kids search; only the
                 FIRST code digit advances. Timeout or wrong key -> hint, next loop.
                 After the last loop: friendly goodbye + Hangup (no endless call).
  sN-dJ.xml      code digit J (2..len). Only the exact digit advances.
                 Wrong key / timeout -> "wrong code" -> sN-r.xml
  sN-r.xml       re-enter code from digit 1 -> sN-d2.xml, else back to hints
  win.xml        victory + Hangup
Every GetDigits uses numDigits=1 and a single validDigits character, so the
action URL is requested only when that one exact key is pressed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES, NUMBER_WORDS, BASE_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WAIT_LOOPS = 15         # ~15 x (39s slow "Chanukah oy Chanukah" + 3s + hint) ≈ 13 minutes per stage
TIMEOUT = 3             # seconds of silence after the prompt ends (kept short: silence sounds like a dead line)
A = lambda name: f"{BASE_URL}/audio/{name}.mp3"
U = lambda name: f"{BASE_URL}/{name}.xml"
INVALID = A("sfx_invalid")


VOICE_FALLBACK = os.environ.get("REQUIRE_ALL_AUDIO") != "1"


def play(name, loop=1):
    # Until a narration line has been recorded, leave it out so the call still works
    if VOICE_FALLBACK and not os.path.exists(os.path.join(ROOT, "audio", name + ".mp3")):
        return ""
    return f'<Play loop="{loop}">{A(name)}</Play>' if loop != 1 else f"<Play>{A(name)}</Play>"


def getdigits(valid, action, inner, timeout=TIMEOUT):
    assert len(valid) == 1
    return (f'<GetDigits action="{U(action)}" method="GET" numDigits="1" validDigits="{valid}" '
            f'retries="1" timeout="{timeout}" finishOnKey="none" redirect="true" '
            f'invalidDigitsSound="{INVALID}">' + "".join(inner) + "</GetDigits>")


def redirect(name):
    return f'<Redirect method="GET">{U(name)}</Redirect>'


def doc(*els):
    return '<?xml version="1.0" encoding="UTF-8"?>\n<Response>\n' + "\n".join(e for e in els if e) + "\n</Response>\n"


def build():
    files = {}
    n = len(STAGES)
    files["start"] = doc(
        play("sfx_opening"),
        getdigits("*", "resume", [play("resume_offer")], timeout=3),   # callers resuming press * right away
        play("intro"),
        play("howto"),
        redirect("s1"),
    )
    # Resume menu: one yes/no question per stage
    for k in range(2, n + 1):
        name = "resume" if k == 2 else f"resume-{k}"
        nxt = f"resume-{k + 1}" if k < n else "resume-none"
        inner = ([play("resume_intro")] if k == 2 else []) + [play(f"resume_{k}")]
        files[name] = doc(getdigits("1", f"s{k}", inner, timeout=4), redirect(nxt))
    files["resume-none"] = doc(play("resume_none"), redirect("s1"))

    for i, st in enumerate(STAGES, 1):
        code = st["code"]
        nxt_stage = f"s{i + 1}" if i < n else "win"
        first_action = f"s{i}-d2" if len(code) > 1 else nxt_stage
        files[f"s{i}"] = doc(
            *([play("sfx_correct")] if i > 1 else []),
            play(f"stage_{i}"),
            play(f"s{i}_story"),
            play("go_search_final" if i == n else "go_search"),
            play("sfx_ding"),
            redirect(f"s{i}-w1"),
        )
        for k in range(1, WAIT_LOOPS + 1):
            inner = ([play("remind")] if k > 1 else []) + [play("hunt_music")]
            hint = "hint_page2" if (k % 3 == 0 and i < n) else (f"s{i}_hint1" if k % 2 else f"s{i}_hint2")
            fallback = ([play(hint), redirect(f"s{i}-w{k + 1}")]
                        if k < WAIT_LOOPS else [play("giveup"), "<Hangup/>"])
            files[f"s{i}-w{k}"] = doc(getdigits(code[0], first_action, inner), *fallback)
        for j in range(2, len(code) + 1):
            action = f"s{i}-d{j + 1}" if j < len(code) else nxt_stage
            files[f"s{i}-d{j}"] = doc(
                getdigits(code[j - 1], action, [play("sfx_ding"), play("next_digit"), play("wait_music")]),
                play("wrong_code"),
                redirect(f"s{i}-r"),
            )
        files[f"s{i}-r"] = doc(
            getdigits(code[0], first_action, [play("sfx_ding"), play("wait_music")]),
            redirect(f"s{i}-w2"),
        )
    files["win"] = doc(play("sfx_drumroll"), play("victory_music_voice"), play("sfx_fanfare"),
                       play("dance_intro"), play("song_oy_chanukah"), "<Hangup/>")
    return files


if __name__ == "__main__":
    import glob
    for old in glob.glob(os.path.join(ROOT, "stage-*.xml")):
        os.remove(old)
    files = build()
    for name, body in files.items():
        with open(os.path.join(ROOT, name + ".xml"), "w", encoding="utf-8") as f:
            f.write(body)
    print(f"wrote {len(files)} XML files")
