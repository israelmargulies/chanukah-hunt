#!/usr/bin/env python3
"""Render "Chanukah, oy Chanukah" (traditional melody, public domain) as an upbeat dance arrangement.

Melody and harmony are taken from the LilyPond transcription in the English Wikipedia article
"Oh Chanukah" (text CC BY-SA 4.0); the audio is synthesized here (original arrangement, no recording used).
Writes audio/song_oy_chanukah.mp3.
"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from make_audio import SR, t, env, hz, bell, pluck, brass, to_mp3, fit

MELODY = r"""
  d8 | a' a a a d a a
  a | a4 g8 f g4 e8
  e | a8 a a a d d a a |
  a4 g8 f g4 e |
  f8 g a g f4 f8 f |
  g4 f8 e f2 |
  f8 g a g f4 f |
  g4 f8 e d2 |
  a'4 a2 d,4 | a'4 a2 d,4 |
  a'8 a a a g4 bes | a1 |
  REPEAT{ a8 a a a bes4 a8 g |
  a4 a8 a bes4 a8 g |
  f4 f8 f g4 }ALT1{ f8 g | a1 }ALT2{ f8 e d4 r r8 }
"""
# (chord, beats) from the article's chordNames, simplified; starts after the half-beat pickup
HEAD = [(c, 2) for c in ["Dm", "Dm", "Dm", "A7", "Dm", "Dm", "Dm", "A7", "Dm", "A7", "A7", "Dm",
                         "Dm", "Gm", "A7", "Dm", "Dm", "Dm", "Dm", "Dm", "Dm", "Gm", "Dm", "Dm"]]
REP = [("Dm", 2), ("Gm", 2), ("Dm", 2), ("Gm", 2), ("Dm", 2), ("A7", 1)]
ALT1 = [("A7", 5)]
ALT2 = [("Dm", 3.5)]
CHORD_NOTES = {"Dm": [50, 53, 57], "A7": [45, 49, 52, 55], "Gm": [43, 46, 50]}
STEP = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def parse(src, start_midi):
    """Minimal LilyPond \\relative parser: note names, is/es, ' and , octave marks, durations, rests."""
    notes, prev, dur = [], start_midi, 8
    for tok in re.findall(r"[a-gr](?:is|es|s)?[',]*\d*", src):
        m = re.match(r"([a-gr])((?:is|es|s)?)([',]*)(\d*)", tok)
        name, acc, octs, d = m.groups()
        if d:
            dur = int(d)
        length = 4.0 / dur                      # in quarter notes
        if name == "r":
            notes.append((None, length))
            continue
        # relative: choose the octave that puts the step closest to the previous note
        pc = STEP[name]
        cands = [12 * o + pc for o in range(2, 9)]
        base = min(cands, key=lambda x: (abs(x - prev), x))
        alt = 1 if acc == "is" else -1 if acc in ("es", "s") else 0
        midi = base + alt + 12 * octs.count("'") - 12 * octs.count(",")
        notes.append((midi, length))
        prev = base + 12 * octs.count("'") - 12 * octs.count(",")
    return notes, prev


def melody_notes():
    head, rest = MELODY.split("REPEAT{")
    rep, rest = rest.split("}ALT1{")
    alt1, alt2 = rest.split("}ALT2{")
    alt2 = alt2.rstrip().rstrip("}")
    a, last = parse(head, 62)                 # \relative d'
    r, last_r = parse(rep, last)
    x1, _ = parse(alt1, last_r)
    x2, _ = parse(alt2, last_r)
    return a + r + x1 + r + x2


def render(bpm=150, times=2):
    q = 60.0 / bpm
    mel = melody_notes()
    one_len = sum(l for _, l in mel) * q
    chords = HEAD + REP + ALT1 + REP + ALT2
    assert abs(sum(b for _, b in chords) + 0.5 - sum(l for _, l in mel)) < 1e-6
    total = one_len * times + 2.5
    out = np.zeros(int(total * SR))

    def put(clip, at):
        nonlocal out
        i = int(at * SR)
        if i + len(clip) > len(out):
            out = np.concatenate([out, np.zeros(i + len(clip) - len(out))])
        out[i:i + len(clip)] += clip

    for k in range(times):
        t0 = k * one_len
        # lead (clarinet-like brass), with a little swing of articulation
        pos = t0
        for midi, l in mel:
            if midi is not None:
                put(brass(midi, l * q * 0.92, 0.34), pos)
                put(bell(midi + 12, min(0.5, l * q), 0.04), pos)
            pos += l * q
        # accompaniment from the first downbeat after the half-beat pickup
        beat = t0 + 0.5 * q
        j = 0
        for ch, beats in chords:
            cn = CHORD_NOTES[ch]
            k2 = 0.0
            while k2 < beats - 1e-9:
                at = beat + k2 * q
                if int(k2) % 2 == 0:
                    put(pluck(cn[0] - 12, q * 0.9, 0.42), at)                       # oom
                    x = t(0.12)
                    put(np.sin(2 * np.pi * (60 + 80 * np.exp(-x * 30)) * x) * np.exp(-x * 25) * 0.5, at)
                else:
                    for nn in cn:
                        put(pluck(nn + 12, q * 0.6, 0.11), at)                       # pah
                put(np.random.default_rng(j).standard_normal(int(0.06 * SR)) * np.exp(-t(0.06) * 60) * 0.09, at + 0.5 * q)
                k2 += 1
                j += 1
            beat += beats * q
    # festive ending chord
    end = one_len * times
    for nn in (50, 57, 62, 65, 69, 74):
        put(brass(nn, 1.6, 0.18), end)
        put(bell(nn + 12, 2.0, 0.06), end)
    return out * env(len(out), .02, 1.2)


if __name__ == "__main__":
    song = render()
    print("melody notes:", len(melody_notes()), "duration s:", round(len(song) / SR, 1))
    to_mp3("song_oy_chanukah", song)


def render_slow(beats_limit, bpm=80):
    """Soft, slow music-box version of the opening of the melody, for the waiting loops."""
    q = 60.0 / bpm
    mel, acc = [], 0.0
    for midi, l in melody_notes():
        if acc >= beats_limit:
            break
        mel.append((midi, l))
        acc += l
    total = acc * q + 1.0
    out = np.zeros(int(total * SR))

    def put(clip, at):
        nonlocal out
        i = int(at * SR)
        if i + len(clip) > len(out):
            out = np.concatenate([out, np.zeros(i + len(clip) - len(out))])
        out[i:i + len(clip)] += clip

    pos = 0.0
    for midi, l in mel:
        if midi is not None:
            put(bell(midi + 12, max(1.2, l * q * 1.6), 0.32), pos)
        pos += l * q
    beat, used = 0.5 * q, 0.5
    for ch, b in HEAD + REP:
        if used >= acc:
            break
        for nn in CHORD_NOTES[ch]:
            put(pluck(nn, min(b, acc - used) * q * 1.1, 0.07), beat)
        put(pluck(CHORD_NOTES[ch][0] - 12, b * q, 0.12), beat)
        beat += b * q
        used += b
    return out[: int(total * SR)] * env(int(total * SR), .3, 0.8)
