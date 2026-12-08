#!/usr/bin/env python3
"""trim_edges.py JOBFILE LANG IDSFILE -- cut stray sounds (e.g. a stray 'kropka', 'krau', 'fft') from the edges of accepted takes.
Whisper medium transcribes the wav with word timestamps. Leading: if the first heard word matches the first spoken word and starts more than 0.45 s into the file,
cut to (start - 0.15 s). Trailing: if the last heard word matches the last spoken word and more than 0.35 s of audio follows its end, cut to (end + 0.22 s) with a 60 ms fade.
Cuts are limited to 1.5 s each side. Originals are kept as <wav>.pretrim. Run with the 'score' python. Prints every cut.
"""
import sys, json, os, re, shutil, unicodedata, difflib
import numpy as np, soundfile as sf, torch, torchaudio, whisper
sys.stdout.reconfigure(encoding="utf-8")
jf, L, idsf = sys.argv[1], sys.argv[2], sys.argv[3]
IDS = set(json.load(open(idsf, encoding="utf-8")))
fold = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower().replace("ł", "l")).encode("ascii", "ignore").decode())
wm = whisper.load_model("medium", device="cuda")
job = json.load(open(jf, encoding="utf-8")); n = 0
for it in job["items"]:
    if it["id"] not in IDS or it.get("status") != "ok" or not os.path.exists(it["out"]) or it.get("_trim") == it["seed"]: continue
    a, sr = sf.read(it["out"], dtype="float32"); mono = a.mean(1) if a.ndim > 1 else a
    r = wm.transcribe(torchaudio.functional.resample(torch.from_numpy(mono), sr, 16000).numpy(), language=L, condition_on_previous_text=False, word_timestamps=True)
    ws = [w for s in r["segments"] for w in s["words"] if fold(w["word"])]
    sw = [w for w in re.findall(r"[\w'’-]+", it["text"]) if fold(w) and not re.search(r"\d", w)]
    it["_trim"] = it["seed"]
    if not ws or not sw: continue
    dur = len(mono) / sr; cut0, cut1 = 0.0, dur
    same = lambda x, y: difflib.SequenceMatcher(None, fold(x), fold(y)).ratio() >= 0.7
    if same(ws[0]["word"], sw[0]) and ws[0]["start"] > 0.45: cut0 = min(1.5, ws[0]["start"] - 0.15)
    if same(ws[-1]["word"], sw[-1]) and dur - ws[-1]["end"] > 0.35: cut1 = max(dur - 1.5, ws[-1]["end"] + 0.22)
    if cut0 > 0 or cut1 < dur:
        shutil.copy(it["out"], it["out"] + ".pretrim")
        b = a[int(cut0 * sr):int(cut1 * sr)].copy(); f = int(0.06 * sr)
        if cut1 < dur: b[-f:] *= np.linspace(1, 0, f, dtype=np.float32).reshape((-1,) + (1,) * (b.ndim - 1))
        sf.write(it["out"], b, sr); n += 1
        print(f"TRIM {it['id']} lead {cut0:.2f}s tail {dur - cut1:.2f}s  [{ws[0]['word'].strip()} ... {ws[-1]['word'].strip()}]", flush=True)
json.dump(job, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE trimmed", n, flush=True)
