#!/usr/bin/env python3
"""Generate all game audio into audio/*.mp3 (16 kHz mono, as Plivo recommends).

  python tools/make_audio.py --sfx     original synthesized music + sound effects
  python tools/make_audio.py --voice   Yiddish narration with Meta MMS-TTS
                                       (facebook/mms-tts-yid), mixed over music
All music is original (generated here from code), so there is nothing licensed.
A parent can replace any voice file with a home recording of the same name:
see RECORDING-SCRIPT.md.
"""
import os, sys, re, subprocess, unicodedata, argparse
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(__file__))
from content import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "audio")
WORK = os.path.join(ROOT, ".audio_work")
SR = 22050
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK, exist_ok=True)


# ---------------------------------------------------------------- synthesis
def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, a=0.01, r=0.2):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def bell(midi, dur=1.2, amp=0.5):
    x = t(dur)
    f = hz(midi)
    s = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * d)
            for m, a, d in [(1, 1, 3), (2.0, .5, 5), (3.01, .25, 7), (4.2, .15, 9), (5.4, .08, 12)])
    return amp * s * env(len(x), .002, .05)


def pluck(midi, dur=0.35, amp=0.4):
    x = t(dur)
    f = hz(midi)
    s = sum(np.sin(2 * np.pi * f * k * x) / k ** 1.3 for k in range(1, 7)) * np.exp(-x * 6)
    return amp * s * env(len(x), .004, .05)


def brass(midi, dur=0.4, amp=0.35):
    x = t(dur)
    f = hz(midi) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * x))
    s = sum(np.sin(2 * np.pi * f * k * x) * (0.9 ** k) for k in range(1, 12))
    return amp * s / 4 * env(len(x), .04, .08)


def pad(midis, dur, amp=0.12):
    x = t(dur)
    s = sum(np.sin(2 * np.pi * hz(m) * d * x) for m in midis for d in (0.997, 1.0, 1.003))
    return amp * s / (3 * len(midis)) * env(len(x), 1.5, 1.5)


def noise_burst(dur, amp=0.3, decay=8):
    x = t(dur)
    return amp * np.random.default_rng(1).standard_normal(len(x)) * np.exp(-x * decay)


def place(buf, clip, at):
    i = int(at * SR)
    if i + len(clip) > len(buf):
        buf = np.concatenate([buf, np.zeros(i + len(clip) - len(buf))])
    buf[i:i + len(clip)] += clip
    return buf


def seq(notes, voice, step, total=None, **kw):
    """notes: list of midi numbers or None (rest)."""
    buf = np.zeros(int((total or len(notes) * step + 2) * SR))
    for k, m in enumerate(notes):
        if m is not None:
            buf = place(buf, voice(m, **kw), k * step)
    return buf


# Original melodies in the freygish (Ahava Rabba) mode on D: D Eb F# G A Bb C
FREY = [62, 63, 66, 67, 69, 70, 72, 74]


def hunt_music(seconds=30):
    pattern = [0, 2, 4, 7, 4, 2, 1, 2, 0, 3, 4, 6, 4, 3, 1, 0]
    notes = [FREY[i] + 12 for i in pattern]
    step = 0.3
    reps = int(seconds / (len(notes) * step)) + 1
    mel = seq(notes * reps, bell, step, total=seconds + 2, dur=1.0, amp=0.25)
    bass = seq([50, None, 57, None] * (reps * 4), pluck, step * 2, total=seconds + 2, amp=0.3)
    m = mel[: int(seconds * SR)] + bass[: int(seconds * SR)] + pad([50, 57, 62], seconds, .06)
    return m * env(len(m), .5, 1.0)


def story_bed(seconds):
    chords = [[50, 54, 57], [51, 55, 58], [50, 54, 57], [48, 55, 60]]
    buf = np.zeros(int(seconds * SR) + SR)
    per = 6.0
    k = 0
    while k * per < seconds:
        buf = place(buf, pad(chords[k % 4], per + 1.5, .10), k * per)
        buf = place(buf, bell(74 if k % 2 else 69, 2.0, .05), k * per + .2)
        k += 1
    return buf[: int(seconds * SR)]


def festive(seconds):
    # bouncy major freylekhs-style original tune
    mel = [67, 69, 71, 72, 74, None, 74, None, 76, 74, 72, 71, 72, None, 69, None,
           67, 71, 74, 79, 78, 76, 74, None, 72, 71, 69, 71, 67, None, None, None]
    step = 0.17
    one = seq(mel, brass, step, dur=0.2, amp=0.28)
    bassn = [43, None, 50, None] * 8
    one += seq(bassn, pluck, step, total=len(one) / SR, amp=0.35)[: len(one)]
    reps = int(seconds / (len(mel) * step)) + 1
    out = np.concatenate([one[: int(len(mel) * step * SR)]] * reps)[: int(seconds * SR)]
    return out * env(len(out), .05, 1.5)


def sfx():
    out = {}
    out["sfx_ding"] = bell(81, 0.9, .5) + bell(88, 0.9, .25)
    out["sfx_invalid"] = sum(np.sign(np.sin(2 * np.pi * f * t(.35))) * .12 for f in (140, 147)) * env(int(.35 * SR), .005, .1)
    c = np.zeros(int(1.6 * SR))
    for k, m in enumerate([72, 76, 79, 84, 88]):
        c = place(c, bell(m, 1.0, .3), k * .09)
    out["sfx_correct"] = c
    o = story_bed(4.0) * 1.5
    for k, m in enumerate([62, 66, 69, 74]):
        o = place(o, bell(m, 2.0, .3), .3 + k * .35)
    out["sfx_opening"] = o
    x = t(2.5)
    roll = np.random.default_rng(2).standard_normal(len(x)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * x)))
    out["sfx_drumroll"] = roll * np.linspace(.05, .35, len(x)) * env(len(x), .05, .02)
    f = np.zeros(int(3.5 * SR))
    for at, m, d in [(0, 67, .18), (.2, 67, .18), (.4, 67, .18), (.6, 72, .9), (1.55, 71, .25), (1.8, 72, .25), (2.05, 76, 1.2)]:
        f = place(f, brass(m, d, .4) + brass(m - 12, d, .25), at)
    for k in range(10):
        f = place(f, bell(84 + (k % 5) * 2, 1.0, .12), 2.05 + k * .08)
    out["sfx_fanfare"] = f
    out["hunt_music"] = hunt_music(30)
    return out


# ---------------------------------------------------------------- io
def to_mp3(name, data, sr=SR):
    data = np.asarray(data, dtype=np.float64)
    peak = np.max(np.abs(data)) or 1
    data = data / peak * 0.89
    wav = os.path.join(WORK, name + ".wav")
    wavfile.write(wav, sr, (data * 32767).astype(np.int16))
    mp3 = os.path.join(OUT, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", "16000",
                    "-b:a", "40k", mp3], check=True)
    return mp3


def fit(x, n):
    return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x))])


def resample(x, sr_from, sr_to=SR):
    if sr_from == sr_to:
        return x
    n = int(len(x) * sr_to / sr_from)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


# ---------------------------------------------------------------- TTS
LIGATURES = {"װ": "וו", "ױ": "וי", "ײ": "יי"}
PRECOMPOSED = {"אַ": "אַ", "אָ": "אָ", "פּ": "פּ", "פֿ": "פֿ",
               "ײַ": "ײַ", "וּ": "וּ", "יִ": "יִ", "וֹ": "וֹ",
               "שׂ": "שׂ", "כּ": "כּ", "בֿ": "בֿ", "בּ": "בּ", "תּ": "תּ"}


def variants(text):
    base = text.replace("־", " ")
    v = {"as_written": base}
    sep = base
    for k, val in LIGATURES.items():
        sep = sep.replace(k, val)
    v["no_ligatures"] = sep
    lig = sep.replace("וו", "װ").replace("יי", "ײ").replace("וי", "ױ")
    v["ligatures"] = lig
    pre = lig
    for k, val in PRECOMPOSED.items():
        pre = pre.replace(val, k)
    v["precomposed"] = pre
    v["no_points"] = "".join(ch for ch in unicodedata.normalize("NFD", sep) if not unicodedata.combining(ch))
    return v


def voice():
    import torch
    from transformers import VitsModel, AutoTokenizer
    model = VitsModel.from_pretrained("facebook/mms-tts-yid")
    tok = AutoTokenizer.from_pretrained("facebook/mms-tts-yid")
    vocab = set(tok.get_vocab().keys())
    report = [f"is_uroman={getattr(tok, 'is_uroman', None)}", "vocab=" + "".join(sorted(vocab))]

    def oov(s):
        return {c for c in s if c not in vocab and not c.isspace() and c not in ".,?!:;"}

    # choose the spelling variant the model's vocabulary covers best
    sample = " ".join(LINES.values())
    scores = {k: len([c for c in s if c in oov(s)]) + (25 if k == 'no_points' else 0) for k, s in variants(sample).items()}
    best = min(scores, key=scores.get)
    report.append(f"variant scores (OOV chars): {scores} -> using {best}")
    report.append(f"remaining OOV characters: {sorted(oov(variants(sample)[best]))}")
    model.config.speaking_rate = 0.92  # a touch slower for children
    sr = model.config.sampling_rate
    torch.manual_seed(7)

    def say(text):
        parts = [p.strip() for p in re.split(r"(?<=[.?!:])\s+", text) if p.strip()]
        chunks = []
        for p in parts:
            s = variants(p)[best]
            if getattr(tok, "is_uroman", False):
                import uroman
                s = uroman.Uroman().romanize_string(s, lcode="yid")
            inputs = tok(s, return_tensors="pt")
            with torch.no_grad():
                w = model(**inputs).waveform[0].numpy()
            chunks += [w, np.zeros(int(sr * (0.45 if p[-1] in "?!" else 0.3)))]
        return resample(np.concatenate(chunks), sr)

    voices = {}
    for name, text in LINES.items():
        print("TTS", name, flush=True)
        voices[name] = say(text)

    for name, v in voices.items():
        v = v / (np.max(np.abs(v)) or 1)
        if name.endswith("_story") or name == "intro":
            lead = np.zeros(int(1.0 * SR))
            v = np.concatenate([lead, v, np.zeros(int(1.0 * SR))])
            bed = story_bed(len(v) / SR)
            v = v + fit(bed, len(v)) * 0.9
            v = np.concatenate([v, bell(81, 0.9, .45)])   # the "ding": kids may now enter the code
        elif name == "victory":
            name = "victory_music_voice"
            lead = festive(4.0)
            body = np.concatenate([np.zeros(int(.3 * SR)), v, np.zeros(int(1.5 * SR))])
            bed = festive(len(body) / SR) * 0.18
            v = np.concatenate([lead * 0.8, body + fit(bed, len(body))])
        to_mp3(name, v)
    with open(os.path.join(OUT, "tts_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sfx", action="store_true")
    ap.add_argument("--voice", action="store_true")
    a = ap.parse_args()
    if a.sfx:
        for name, data in sfx().items():
            to_mp3(name, data)
        print("sfx done")
    if a.voice:
        voice()
