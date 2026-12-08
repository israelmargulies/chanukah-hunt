# Chanukah Treasure Hunt (Yiddish, by phone)

An 8-stage telephone treasure hunt for children, entirely in Yiddish: find the hidden jug of pure oil for the
Menorah in the Beis Hamikdash. Runs on Plivo with static XML on GitHub Pages — no server.

* Call: **+1 (514) 900-4850** · Answer URL: `https://israelmargulies.github.io/chanukah-hunt/start.xml` (GET)
* Parents: read **organizer.md** and print **cards.html**.
* Narration: Yiddish computer voice in `recordings/tts/` (BlueV3). To replace a line, upload a recording with the same name to `recordings/`; it takes priority.
* Edit content in `tools/content.py`; the workflow rebuilds XML and docs.

## How the keypad logic works (static, no backend)
Every `<GetDigits>` collects exactly one key (`numDigits="1"`) and allows exactly one key (`validDigits="d"`,
`retries="1"`). Plivo requests the action URL only for that key. A wrong key or a timeout falls through to the next
element: a hint plus a `<Redirect>` to the next waiting loop. Multi-digit codes are checked one digit per file
(`sN-d2.xml`, `sN-d3.xml` …). The waiting loop is limited to 8 rounds and then hangs up politely; `*` at the start resumes at any stage.

`python tools/simulate.py` replays the call flow offline with Plivo's GetDigits rules and tests every wrong key and timeout at every code position.

## Files
`start.xml` → `sN.xml` (story) → `sN-w1..8.xml` (search + hints) → `sN-d2..dN.xml` (code digits) → … → `win.xml`.
Audio: `audio/*.mp3` (16 kHz mono). The music and sound effects are original, made by code. Narration: BlueV3 (huggingface.co/notmax123/BlueV3-onnx, MIT; audio decoder OpenRAIL-M; voice 'david' from LibriTTS-R speaker 708, CC BY 4.0), Yiddish front end with Chassidish pronunciation, made with `tools/tts_bluev3.py`.
