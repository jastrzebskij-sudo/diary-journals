#!/usr/bin/env python3
"""Ep2 2026-12-06 batch: remap Episode-02_config.json to the new chunk lists.
EN lost 4 chunks (merged): positions after 21, 53, 85, 96 shift; 4 tail chunks added in both languages (28-29 Jan).
Also: version v9, text-position page scroll, new photo cues (Jim's flow-file notes), title dates 29 Jan.
Run once on Windows: python remap_config_ep2.py [--go]
"""
import json, sys, shutil, pathlib
sys.stdout.reconfigure(encoding="utf-8")
GO = "--go" in sys.argv
cf = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters\Episode-02_config.json")
C = json.load(open(cf, encoding="utf-8"))
if C.get("version") == "v9": print("already remapped"); sys.exit(0)
DROPS = [21, 53, 85, 96]          # old EN positions removed by merging (merged into the preceding chunk)
def f(e):
    if e in DROPS: return f(e - 1)
    return e - sum(1 for d in DROPS if d < e)

# anchors [en, pl]: remap en; the two old closing anchors [127,103] become the new tail anchors
old = [list(a) for a in C["anchors"]]
assert old[-1] == [127, 103] and old[-2] == [127, 103], old[-3:]
new = [[f(a), b] for a, b in old[:-2]]
new += [[f(127), 103], [f(128), 104], [f(130), 105], [f(131), 106]]
C["anchors"] = new

# events: existing ph1-3 stay (remapped); ph4/ph5 re-timed; new cues for the nativity photos (ph4 = first photo on notebook page 18L, ph5 = second; which is which is Jim's call)
ev = []
for e in C["events"]:
    if e["key"] in ("ph4", "ph5"): continue
    ev.append({**e, "en": [f(e["en"][0]), f(e["en"][1])]})
def add(key, en, pl): ev.append({"key": key, "en": [f(en[0]), f(en[1])], "pl": pl})
add("ph4", [14, 14], [10, 10])      # 23 XII Wigilja: performers
add("ph5", [15, 15], [11, 11])      # play before Raczkiewicz / Sikorski: officials at table (full chunk)
add("ph4", [19, 19], [14, 14])      # EN note: photos at the 'we performed the nativity play' line (PL equivalent chunk 14)
add("ph5", [73, 73], [60, 60])      # 'three photographs ... camp newsletter': re-display
add("ph4", [90, 92], [72, 73])      # Pink-Ponk: fade into the first photo card
add("ph5", [93, 93], [74, 74])      # caption chunk: second photo, then back to the journal
ev.sort(key=lambda e: e["pl"][0]); C["events"] = ev

# music cue covers all EN chunks
for cue in C["music"]["cues"]:
    if cue["en"][1] == 128: cue["en"] = [0, 128]
C["version"] = "v9"; C["scroll"] = "chars"
for L, old_s, new_s in (("en", "27 January 1940", "29 January 1940"), ("pl", "27 stycznia 1940", "29 stycznia 1940")):
    for ln in C["title_lines"][L]:
        ln[0] = ln[0].replace(old_s, new_s)
C["note"] = C.get("note", "") + " | 2026-12-06: Ep2 now ends on 29 I 40 (28-29 Jan added, 4 EN chunks merged, nativity photo cues, text-position page scroll, v9)"
print(json.dumps({"anchors": C["anchors"][-8:], "events": [(e["key"], e["en"], e["pl"]) for e in C["events"]], "titles": C["title_lines"]["en"][2][0]}, ensure_ascii=False))
if GO:
    shutil.copy(cf, str(cf).replace(".json", ".pre-batch-2026-12-06.json"))
    json.dump(C, open(cf, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("WRITTEN")
else: print("dry run")
