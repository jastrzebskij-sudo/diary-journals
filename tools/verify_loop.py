#!/usr/bin/env python3
"""verify_loop.py JOBFILE LANG IDSFILE  -- TTS + omission gate + STRICT per-chunk transcript check, retry with new seeds.
Replaces drive2.py for review batches. Run with the 'score' python (whisper, GPU). Needs env JOB-independent: pass the job file path.
For every chunk id listed in IDSFILE (json: list of ids, or the spoken-overrides log keys) the accepted wav is transcribed in full and compared word by word
with the spoken text: number words/digits, hyphen respellings and one-word ASR quirks are ignored; more than 2 wrong/missing/extra words, or a wrong first word
(e.g. 'Eye' heard as 'A' / 'Kr i'), sends the chunk back for a new take (seed+101). After 5 rounds the best effort is accepted and listed as UNRESOLVED.
Short glitches that Whisper normalises away (stray 'kropka', pops) are NOT catchable here: they need a listen.
"""
import os, sys, json, subprocess, pathlib, re, difflib, unicodedata, hashlib, time
import soundfile as sf, torch, torchaudio, whisper
sys.stdout.reconfigure(encoding="utf-8")
jf, L, idsf = sys.argv[1], sys.argv[2], sys.argv[3]
lab = pathlib.Path(r"D:\Claude\Assets\Diary\lab"); vox = r"D:\AI\envs\voxcpm\Scripts\python.exe"; me = sys.executable
IDS = set(json.load(open(idsf, encoding="utf-8")))
NUMPL = re.compile(r"^(jeden|jedna|jedno|dwa|dwie|trzy|cztery|piec|szesc|siedem|osiem|dziewiec|dziesiec|jedenast|dwunast|trzynast|czternast|pietnast|szesnast|siedemnast|osiemnast|dziewietnast|dwudziest|trzydziest|czterdziest|piecdziesi|szescdziesi|siedemdziesi|osiemdziesi|dziewiecdziesi|sto|stu|dwiescie|trzysta|czterysta|piecset|szescset|siedemset|osiemset|dziewiecset|tysiac|pierwsz|drugi|trzeci|czwart|piat|szost|siodm|osm|dziewiat|dziesiat|trzech|czterech)\w*$")
NUMEN = re.compile(r"^(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|thirtieth|o|clock|am|pm|a|p|m)\w*$")
NUM = NUMPL if L == "pl" else NUMEN
def fold(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower().replace("ł", "l")).encode("ascii", "ignore").decode())
def words(t): return [w for w in re.findall(r"[\w'’-]+", t)]
def clean(ws, hy=()):
    out = []
    for w in ws:
        f = fold(w)
        if f == "eye": f = "i"
        if not f or re.search(r"\d", f) or NUM.match(f) or f in hy: continue
        out.append(f)
    return out
FIRST_I = {"i", "eye", "aye", "ai", "ay"}
def check(spoken, heard):
    hy = {fold(p) for m in re.finditer(r"\w+(?:-\w+)+", spoken) for p in m.group().split("-")}
    hy |= {fold(m.group()) for m in re.finditer(r"\w+(?:-\w+)+", spoken)}
    a = clean(words(spoken), hy); b = clean(words(heard), hy)
    # snap near-equal heard words onto spoken words
    sa = set(a); b2 = []
    for w in b:
        if w in sa: b2.append(w); continue
        best = max(sa, key=lambda x: difflib.SequenceMatcher(None, w, x).ratio(), default=None)
        b2.append(best if best and difflib.SequenceMatcher(None, w, best).ratio() >= 0.72 else w)
    bad = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b2, autojunk=False).get_opcodes():
        if tag == "equal": continue
        bad.append(f"{' '.join(a[i1:i2]) or '-'} / {' '.join(b2[j1:j2]) or '-'}")
    n = sum(max(1, len((x.split(" / ")[0]).split()), len((x.split(" / ")[1]).split())) if x != "- / -" else 0 for x in bad)
    first_bad = False
    sw = words(spoken)
    if sw and fold(sw[0]) == "eye":
        hw = words(heard); first_bad = not (hw and fold(hw[0]) in FIRST_I)
    elif a and b2:
        first_bad = difflib.SequenceMatcher(None, a[0], b2[0]).ratio() < 0.6 and len(a) > 3
    return n, first_bad, bad
wm = whisper.load_model("medium", device="cuda")
def hear(path):
    a, sr = sf.read(path, dtype="float32"); a = a.mean(1) if a.ndim > 1 else a
    a16 = torchaudio.functional.resample(torch.from_numpy(a), sr, 16000).numpy()
    return wm.transcribe(a16, language=L, condition_on_previous_text=False)["text"].strip()
t0 = time.time()
unresolved = {}
for rnd in range(5):
    subprocess.run([vox, "-u", str(lab / "tts_jobs2.py"), jf], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([me, "-u", str(lab / "check_jobs2.py"), jf], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    job = json.load(open(jf, encoding="utf-8")); redo = 0
    for it in job["items"]:
        if it.get("status") != "ok":
            try: os.remove(it["out"])
            except OSError: pass
            it["seed"] += 101; it.pop("status", None); redo += 1; continue
        if it["id"] in IDS and it.get("_vok") != hashlib.md5(it["text"].encode()).hexdigest() + str(it["seed"]):
            heard = hear(it["out"]); n, fb, bad = check(it["text"], heard); it["heard_full"] = heard
            if n > 2 or fb:
                unresolved[it["id"]] = (rnd, n, fb, bad[:4], heard[:160])
                try: os.remove(it["out"])
                except OSError: pass
                it["seed"] += 101; it.pop("status", None); redo += 1
            else:
                it["_vok"] = hashlib.md5(it["text"].encode()).hexdigest() + str(it["seed"]); unresolved.pop(it["id"], None)
    json.dump(job, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ROUND {rnd+1} redo-next {redo} elapsed {int(time.time()-t0)}s", flush=True)
    if not redo: break
for k, v in unresolved.items(): print("UNRESOLVED", k, v, flush=True)
print("DONE", jf, flush=True)
