#!/usr/bin/env python3
"""mk_flow_text_ep.py EP  ->  Episode-NN_{EN,PL}_flow.md from the TEXT ONLY (jobs\\epNN_{en,pl}2.json + script-*.txt), before any voice is generated.
Same table as mk_flow_ep.py, but Start / On screen / QA are blank (filled when mk_flow_ep.py runs on the finished audio). Chunk ids are the job ids, so JIM / CLAUDE
cells carry over to the full flow file (mk_flow_ep.py keeps them by id). Existing JIM/CLAUDE cells are preserved here too (backup .bak).
EN rows show the matching Polish source paragraph (same paragraph index in both jobs)."""
import sys, os, re, json, datetime, shutil
EPN = int(sys.argv[1]); HM = os.environ["HOME"]; P = HM + "/mnt/Projects--Diary"; A = HM + "/mnt/Assets--Diary"
sys.path.insert(0, P + "/tools"); import epaths as E
src = open(P + "/tools/mk_flow_ep.py", encoding="utf-8").read().split("def screen_model")[0]
ns = {"__name__": "mkflow", "__file__": P + "/tools/mk_flow_ep.py"}; sys.argv = ["mk_flow_ep.py", str(EPN)]; exec(compile(src, "mk_flow_ep", "exec"), ns)
align, slice_txt, changes, esc, orig_text = ns["align"], ns["slice_txt"], ns["changes"], ns["esc"], ns["orig_text"]
OUT = {}
for _L in ('en','pl'):
    for _i in json.load(open(f"{E.jobs(EPN)}/ep{EPN:02d}_{_L}2.json", encoding='utf-8'))['items']: OUT[_i['id']] = os.path.relpath(_i['out'], E.epdir(EPN)).replace(chr(92), '/')
def clip(i): return f"[▶ play]({OUT[i]})"
def carry(path):
    notes = {}
    if os.path.exists(path):
        for l in open(path, encoding="utf-8").read().split("\n"):
            if l.startswith("|"):
                c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
                if len(c) >= 7 and re.match(r"^`?(e\d\d(en|pl)\d{3})`?$", c[0].strip("`")): notes[c[0].strip("`")] = (c[-2], c[-1])
        shutil.copy2(path, path + ".bak")
    return notes
M = {}
for L in ("en", "pl"):
    job = json.load(open(f"{E.jobs(EPN)}/ep{EPN:02d}_{L}2.json", encoding="utf-8"))["items"]
    man = [{"id": i["id"], "text": i["text"], "par": i.get("par")} for i in job]
    orig = orig_text(L); pos, ot, ratio, ops, S_, O_ = align(man, orig)
    M[L] = dict(man=man, orig=orig, pos=pos, ot=ot, ratio=ratio)
# Polish source per paragraph index
pl = M["pl"]; byp = {}
for i, c in enumerate(pl["man"]): byp.setdefault(c["par"], []).append(i)
def pl_for_par(p):
    ix = byp.get(p)
    if not ix: return ""
    s = slice_txt(pl["orig"], pl["ot"], pl["pos"][ix[0]], pl["pos"][ix[-1] + 1])
    return s if len(s) <= 400 else s[:400].rsplit(" ", 1)[0] + " …"
same_par = max(byp) == max(c["par"] for c in M["en"]["man"])
today = datetime.date.today().isoformat(); LANGS = {"en": "EN", "pl": "PL"}
for L in ("en", "pl"):
    m = M[L]; LL = LANGS[L]; fpath = E.flow(EPN, L); notes = carry(fpath); rows = []
    first_of_par = {}
    for i, c in enumerate(m["man"]): first_of_par.setdefault(c["par"], i)
    for i, c in enumerate(m["man"]):
        seg = slice_txt(m["orig"], m["ot"], m["pos"][i], m["pos"][i + 1]); ch = changes(c["text"], seg); n = notes.get(c["id"], ("", ""))
        extra = ""
        if L == "en" and same_par and first_of_par[c["par"]] == i:   # show the PL source once per paragraph, on its first chunk
            extra = "<br>PL source (paragraph): " + esc(pl_for_par(c["par"]))
        rows.append(f"| `{c['id']}` |  | {clip(c['id'])} | {esc(seg)}{extra} | {esc(c['text'])} | {esc('; '.join(ch[:8]))} |  |  | {n[0]} | {n[1]} |")
    head = f"""# Episode {EPN}: {LL} flow table (one row per voice chunk) - TEXT-ONLY DRAFT

Generated {today} from the proposed spoken text (jobs\\ep{EPN:02d}_{L}2.json). **No voice has been generated yet**, so Start, On screen and QA are blank; they fill in when the audio is built. Chunk ids stay the same, so your notes carry over.

## How to flag a row
Write in the **JIM** cell, starting with a code, then a short note. Leave it blank if the row is fine. Anything you write there I will pick up as one batch; I answer in the **CLAUDE** cell (fixed / question / won't fix) and never touch your cell.
- `T:` text (translation, an expansion, a missing or wrong word, a date or number read wrongly), e.g. `T: should say "nothing important"`
- `A:` audio (pronunciation you want changed in advance, a pause), e.g. `A: read "kpr" as "kapral"`
- `V:` visual (what should be on screen, a photo cue)
- `S:` sync (audio and picture), `?` anything else. Add `!!` at the start for urgent.
- Do not type the `|` character inside a note (it is the column separator); use `/` instead.

Columns: **ID** (chunk id), **Start** (filled later), **Clip** (click to play this chunk on its own; exists once the voice is generated), **Original** (Stefan's text in this language's script{'; EN rows show the Polish source paragraph on its first chunk' if L=='en' else ''}), **Spoken** (exactly what the voice will be given), **Respellings** (original → spoken changes), **On screen** and **QA** (filled later).

| ID | Start | Clip | Original | Spoken | Respellings | On screen | QA | JIM | CLAUDE |
|---|---|---|---|---|---|---|---|---|---|
"""
    open(fpath, "w", encoding="utf-8", newline="\n").write(head + "\n".join(rows) + "\n")
    import subprocess as _sp; _sp.run([sys.executable, r"D:\Claude\Projects\Diary\tools\add_source_col.py", str(EPN)], check=False)  # Source column (scan links)
    print(L, "rows", len(rows), "align ratio", round(m["ratio"], 3), "->", fpath)
