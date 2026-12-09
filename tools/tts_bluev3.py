#!/usr/bin/env python3
"""Generate the Yiddish narration with BlueV3 (MIT, notmax123/BlueV3-onnx) into recordings/tts/.

Run locally (not in Actions):
  python tools/tts_bluev3.py --bundle /path/to/BlueV3-onnx --voice david [--only s1_story,intro]
A human recording in recordings/<line>.<ext> always wins over recordings/tts/<line>.mp3.
"""
import os, sys, argparse, subprocess, unicodedata
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
from content import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "recordings", "tts")


def plain(s):
    """Chassidish plain spelling for the G2P: no vowel points, no ligatures, no maqaf."""
    for k, v in {"ײ": "יי", "װ": "וו", "ױ": "וי", "־": " "}.items():
        s = s.replace(k, v)
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


# Words the Chassidish G2P can't say the way the family says them: plain spelling -> exact IPA
IPA_FIXES = {"קויען גאדל": "kˈɔjhən ɡˈudl",        # Koyhen Gudel (Chassidish)
             "קויאנים": "kɔjhˈanim",               # Koyhanim
             "שלום עליכם": "ʃˈuləm alˈɛjxəm",      # Shulem Aleichem
             "הויז": "hˈɔjz",                       # hoyz
             "נומערן": "nˈumərn", "נומער": "nˈumər",  # nummer (like "number")
             "מזל טוב": "mˈazl tˈɔv",                 # mazel tov
             "יוונים": "jəvˈunim"}                     # yevunim


def patch_g2p(bundle):
    sys.path.insert(0, os.path.join(bundle, "frontend", "yi"))
    import yiddish_labels
    orig = yiddish_labels.text_to_ipa
    pairs = [(orig(src), ipa) for src, ipa in IPA_FIXES.items()]

    import re as _re

    def fixed(text):
        out = orig(text)
        for src_ipa, ipa in pairs:
            out = out.replace(src_ipa, ipa)
        # "code": the G2P says "kad"; say "kod" (whole word only)
        return _re.sub(r"(?<![^\s])kˈ?ad(?![^\s.,!?])", "kˈoʊd", out)   # "code" said like the English word
    yiddish_labels.text_to_ipa = fixed
    return orig, pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--voice", default="david")
    ap.add_argument("--speed", type=float, default=0.86)
    ap.add_argument("--pause", type=float, default=0.15, help="seconds of silence between sentences")
    ap.add_argument("--only", default="")
    ap.add_argument("--lang", default="yi", choices=["yi", "en"])
    a = ap.parse_args()
    from blue_onnx import BlueTTS
    b = a.bundle
    orig_g2p, pairs = patch_g2p(b)
    import yiddish_labels
    global yiddish_fixed
    yiddish_fixed = yiddish_labels.text_to_ipa
    tts = BlueTTS(onnx_dir=os.path.join(b, "onnx"), style_json=os.path.join(b, "voices", a.voice + ".json"),
                  config_path=os.path.join(b, "onnx", "tts.json"), precision="fp32")
    out_dir = OUT if a.lang == "yi" else os.path.join(ROOT, "recordings", "tts_en")
    os.makedirs(out_dir, exist_ok=True)
    if a.lang == "en":
        from content_en import EN
    names = [n for n in LINES if not a.only or n in a.only.split(",")]
    for name in names:
        text = plain(LINES[name]) if a.lang == "yi" else EN[name]
        for src, ipa in IPA_FIXES.items():   # make sure each fix really landed in this line's phonemes
            if a.lang == "yi" and src in text:
                assert ipa in yiddish_fixed(text), (name, src)
        # sentence by sentence, slower, with a real pause after each one (easier for children to follow)
        import re as _re
        parts = [p for p in _re.split(r"(?<=[.?!:])\s+", text) if p.strip()] if a.lang == "yi" else [text]
        chunks, sr = [], 44100
        for part in parts:
            au, sr = tts.synthesize(part, lang=a.lang, speed=a.speed)
            au = au[: max(0, len(au) - int(0.02 * sr))]
            gap = a.pause + (0.2 if part.rstrip()[-1:] in "?!" else 0.0)
            chunks += [au, np.zeros(int(gap * sr), np.float32)]
        audio = np.concatenate(chunks)
        wav = os.path.join(out_dir, name + ".wav")
        sf.write(wav, audio, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-b:a", "96k",
                        os.path.join(out_dir, name + ".mp3")], check=True)
        os.remove(wav)
        rms = float(np.sqrt(np.mean(audio ** 2)))
        print(f"{name:14} {len(audio) / sr:5.1f}s rms={rms:.3f} peak={np.max(np.abs(audio)):.2f}", flush=True)


if __name__ == "__main__":
    main()
