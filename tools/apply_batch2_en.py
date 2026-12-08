#!/usr/bin/env python3
"""Ep2 EN batch 2 (2026-12-07): Jim's EN flow-file review + his date rule (full stop after every entry date).
Run: python apply_batch2_en.py [--go]  (dry run by default)"""
import json, sys, os, re, shutil, pathlib
sys.stdout.reconfigure(encoding="utf-8")
GO = "--go" in sys.argv
ED = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters")
jf = ED / "audio" / "jobs" / "ep02_en2.json"
src = open(r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py", encoding="utf-8").read().split("def build(L):")[0]
sys.argv = ["x", "2"]; os.chdir(r"D:\Claude\Assets\Diary\lab")
ns = {"__name__": "m", "__file__": r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py"}; exec(compile(src, "mk", "exec"), ns); ftok = ns["ftok"]

ORD = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|thirtieth|thirty-first|twenty-(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth))"
DATE = re.compile(r"(?:^|(?<=\. ))((?:December|January) " + ORD + r"(?:, nineteen (?:thirty-nine|forty))?(?:, (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday))?)(?P<sep> - |(?=[ ,.]))")
def add_stops(t):
    out = []; last = 0; hit = False
    for m in DATE.finditer(t):
        hit = True; end = m.end(1)
        out.append(t[last:end]); last = end
        rest = t[end:]
        if rest.startswith(" - "):
            out.append("."); last = end + 2; nxt = t[last:last + 2].strip()   # drop the dash, keep the space
            # capitalise the following word
            rest2 = t[last:]; mm = re.match(r"(\s+)([a-z])", rest2)
            if mm: out.append(mm.group(1) + mm.group(2).upper()); last += mm.end()
        elif rest[:1] == " " and rest[1:2].isalpha(): out.append(".")
        elif rest == "": out.append(".")
    out.append(t[last:]); t = "".join(out)
    if hit and t and t[-1] not in ".!?,": t += "."
    return t

EXPLICIT = {
 "e02en011": "I took charge of three barracks in area H:81, 79 and 77. Besides, my godmother sent me a package containing a sweater, a wool scarf, socks, gloves, chocolate, and cigarettes.",
 "e02en022": "December twenty-fifth. Eye am busy with performances all afternoon. At ten in the morning a transport arrived from Romania, among whom was a passing acquaintance from Bucharest, eye believe a doctor from the State Forestry Administration.",
 "e02en048": "January fifth, nineteen forty, Friday. In the evening we throw ourselves a little drinking party. The guests are Corporal Kowalski and Mister Iwański, commonly known as \"Spirytusik\", Little Spirit.",
 "e02en050": "January sixth, nineteen forty. Saturday, Epiphany, Three Kings' Day,",
 "e02en051": "Eye hand over barracks D eighty-one seventy-nine seventy-eight to the Command Company of the Training Regiment. Shchoo-pa-kov-skee left for the Motorized Cavalry.",
 "e02en052": "I received a postcard from Mister Stanisław Budynek with New Year's greetings and an invitation for leave.",
 "e02en110": "In the morning eye go to report to the Armored Forces Assembly Station in barrack H sixty-five, but after waiting two hours eye did not find the officer in.",
 "e02en121": "January twenty-second, nineteen forty, Monday. January twenty-third, nineteen forty, Tuesday. Time passes playing cards and eating.",
 "e02en126": "January twenty-sixth, nineteen forty, Friday. After the flags are raised, an hour of exercises.",
 "e02en129": "Walczak got me a hair cut at his own expense and gave me a straw mattress. Miller told me that Mister Filipiak had been here and said he has a package and a letter from Irena C for me.",
}
REDO_ONLY = ["e02en010", "e02en055", "e02en093", "e02en095", "e02en119", "e02en124", "e02en049", "e02en097"]

d = json.load(open(jf, encoding="utf-8")); items = {i["id"]: i for i in d["items"]}
for k in EXPLICIT: assert k in items, k
log = {}
for it in d["items"]:
    new = add_stops(it["text"])
    if it["id"] in EXPLICIT: new = EXPLICIT[it["id"]]
    if new != it["text"]:
        log[it["id"]] = {"old": it["text"], "new": new, "why": "Jim EN review 2026-12-07 (date full stop / pacing)"}
        it["text"] = new; it["exp"] = [ftok(new)]; it["_redo"] = True
for k in REDO_ONLY:
    items[k]["_redo"] = True; log.setdefault(k, {"why": "retake (stray sound / pronunciation), text unchanged"})
for it in d["items"]:
    if it.pop("_redo", False):
        if GO:
            for ext in ("", ".pretrim"):
                try: os.remove(it["out"] + ext)
                except OSError: pass
        for k in ("status", "why", "heard", "heard_full", "note", "_vok", "_trim"): it.pop(k, None)
        it["seed"] += 37
print("EN chunks changed/redo:", len(log))
for k, v in log.items(): print(k, "|", (v.get("new") or v["why"])[:150])
if GO:
    shutil.copy(jf, str(jf) + ".pre-batch2-2026-12-07.bak")
    json.dump(d, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(log, open(ED / "text" / "spoken-overrides-batch2-EN-2026-12-07.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(sorted(log), open(r"D:\Claude\_home\ids_en2.json", "w"), indent=0); print("WRITTEN")
else: print("dry run")
