#!/usr/bin/env python3
"""Offline simulator of Plivo XML execution for this game + test suite.

GetDigits semantics modelled from Plivo's own engine (plivoframework
elements.py / outboundsocket.py): validDigits becomes the regex ^(d)+ for
FreeSWITCH play_and_get_digits; a key not matching plays invalidDigitsSound
and consumes a try; when tries are exhausted (or on timeout) no digits are
returned and execution continues with the NEXT element - the action URL is
requested only for valid input. Official docs: "If no digits are received
after retries attempts, execution continues to the next element."
"""
import os, sys, re
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from content import STAGES, BASE_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED = {"Response", "Play", "GetDigits", "Redirect", "Hangup", "Wait", "Speak"}


def load(url):
    assert url.startswith(BASE_URL + "/"), url
    path = os.path.join(ROOT, url[len(BASE_URL) + 1:].split("?")[0])
    return ET.parse(path).getroot()


def run(inputs, max_steps=500):
    """inputs: list of keys; 'T' = timeout. Returns (events, end_state)."""
    inputs = list(inputs)
    events, url, steps = [], BASE_URL + "/start.xml", 0
    while True:
        steps += 1
        if steps > max_steps:
            return events, "LOOP"
        root = load(url)
        events.append(("fetch", url.rsplit("/", 1)[1]))
        nxt = None
        for el in root:
            assert el.tag in ALLOWED, el.tag
            if el.tag == "Play":
                events.append(("play", el.text.rsplit("/", 1)[1]))
            elif el.tag == "GetDigits":
                assert el.get("method") == "GET" and el.get("numDigits") == "1"
                assert int(el.get("retries")) == 1
                for p in el:
                    events.append(("play", p.text.rsplit("/", 1)[1]))
                if not inputs:
                    return events, "NO_MORE_INPUT"
                key = inputs.pop(0)
                regex = "^(" + "|".join(re.escape(d) for d in el.get("validDigits")) + ")+"
                if key != "T" and re.match(regex, key):
                    events.append(("digits", key))
                    nxt = el.get("action")
                    break
                events.append(("invalid" if key != "T" else "timeout", key))
            elif el.tag == "Redirect":
                assert el.get("method") == "GET"
                nxt = el.text
                break
            elif el.tag == "Hangup":
                return events, "HANGUP"
        if nxt is None:
            return events, "END_OF_XML"
        url = nxt


def full_correct_inputs():
    keys = ["T"]  # don't press * at the resume offer
    for st in STAGES:
        keys += list(st["code"])
    return keys


def fetched(events):
    return [e[1] for e in events if e[0] == "fetch"]


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        check.failed = True
check.failed = False


def main():
    # 1. XML syntax for every file
    files = [f for f in os.listdir(ROOT) if f.endswith(".xml")]
    ok = True
    for f in files:
        try:
            ET.parse(os.path.join(ROOT, f))
        except ET.ParseError as e:
            ok = False
            print("XML error", f, e)
    check(f"{len(files)} XML files parse", ok)

    # 2. Every referenced URL exists locally
    missing = set()
    for f in files:
        for u in re.findall(re.escape(BASE_URL) + r"/[^\"<\s]+", open(os.path.join(ROOT, f), encoding="utf-8").read()):
            if not os.path.exists(os.path.join(ROOT, u[len(BASE_URL) + 1:])):
                missing.add(u[len(BASE_URL) + 1:])
    check("all referenced XML/audio files exist" + (f" (missing: {sorted(missing)})" if missing else ""), not missing)

    # 3. Full correct run reaches victory
    ev, end = run(full_correct_inputs())
    f = fetched(ev)
    check("correct codes: all 8 stages in order then win.xml, Hangup",
          end == "HANGUP" and f[-1] == "win.xml" and [x for x in f if re.fullmatch(r"s\d\.xml", x)] == [f"s{i}.xml" for i in range(1, 9)])
    check("victory fanfare played", ("play", "sfx_fanfare.mp3") in ev)
    from content import LINES
    rec = [k for k in LINES if os.path.exists(os.path.join(ROOT, "audio", ("victory_music_voice" if k == "victory" else k) + ".mp3"))]
    print(f"INFO narration recorded: {len(rec)}/{len(LINES)} lines")

    # 4. Wrong / timeout inputs can never advance a stage
    for i, st in enumerate(STAGES, 1):
        prefix = ["T"] + [d for s in STAGES[: i - 1] for d in s["code"]]
        code = st["code"]
        for pos in range(len(code)):
            for bad in [d for d in "0123456789*#" if d != code[pos]] + ["T"]:
                ev, end = run(prefix + list(code[:pos]) + [bad] + ["T"] * 3)
                nxt = f"s{i + 1}.xml" if i < len(STAGES) else "win.xml"
                if nxt in fetched(ev):
                    check(f"stage {i} pos {pos + 1} bad '{bad}' must not advance", False)
        check(f"stage {i}: every wrong key / timeout at every digit position blocked", True)

    # 5. Wrong digit then retry with the right code advances
    pre = ["T"]
    st = STAGES[0]["code"]
    ev, end = run(pre + [st[0], "9" if st[1] != "9" else "8", st[0], st[1]] + ["T"])
    check("stage 1: wrong 2nd digit -> 'wrong_code' -> retry -> advances to s2",
          "s2.xml" in fetched(ev) and (("play", "wrong_code.mp3") in ev or not os.path.exists(os.path.join(ROOT, "audio", "wrong_code.mp3"))))

    # 6. Hints alternate and the waiting loop ends with a goodbye, not an endless call
    ev, end = run(["T"] + ["T"] * 50)
    plays = [e[1] for e in ev if e[0] == "play"]
    hints_ok = ("s1_hint1.mp3" in plays and "s1_hint2.mp3" in plays) or not os.path.exists(os.path.join(ROOT, "audio", "s1_hint1.mp3"))
    check("timeouts: hint1 then hint2 played (when recorded)", hints_ok)
    check("timeouts: waiting loop is bounded and ends with Hangup", end == "HANGUP")

    # 7. Resume: press * then answer 'yes' at stage 5
    ev, end = run(["*", "T", "T", "T", "1"] + list(STAGES[4]["code"]) + ["T"])
    check("resume: * -> 'stage 5? press 1' -> s5.xml -> code -> s6.xml",
          "s5.xml" in fetched(ev) and "s6.xml" in fetched(ev) and "s2.xml" not in fetched(ev))
    ev, end = run(["*"] + ["T"] * 7 + list(STAGES[0]["code"]) + ["T"])
    check("resume: no answer -> start over at s1", "resume-none.xml" in fetched(ev) and "s2.xml" in fetched(ev))

    sys.exit(1 if check.failed else 0)


if __name__ == "__main__":
    main()
