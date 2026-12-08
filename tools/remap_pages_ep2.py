#!/usr/bin/env python3
"""Ep2 v9: remap work\\compose\\pages_pl.json flip times (PL audio seconds) from the v7 manifest to the v9 manifest,
force 18L to flip at the start of pl071 (Jim: 17R holds through pl068-070), add page 20L (29 I 40 entry) flipping inside pl105."""
import json, shutil, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
ED = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters")
pf = ED / "work" / "compose" / "pages_pl.json"
old = json.load(open(ED / "audio" / "ep02_pl_v7_manifest.json", encoding="utf-8"))
new = json.load(open(ED / "audio" / "ep02_pl_v9_manifest.json", encoding="utf-8"))
N = {r["id"]: r for r in new}
def conv(t):
    for r in old:
        if r["start"] <= t < r["end"] + 1e-6 or r is old[-1]:
            if r["id"] in N:
                n = N[r["id"]]; return round(n["start"] + min(t - r["start"], n["end"] - n["start"]), 2)
    return t
segs = json.load(open(pf, encoding="utf-8"))
if segs and segs[-1].get("pos") == 20: print("already done"); sys.exit(0)
shutil.copy(pf, str(pf) + ".pre-v9.bak")
for s in segs[1:]:
    s["t"] = conv(s["t"])
for s in segs:
    if (s["pos"], s["half"]) == (18, "L"): s["t"] = N["e02pl071"]["start"]
r105 = N["e02pl105"]
segs.append({"pos": 20, "half": "L", "a": 228, "b": 240, "t": round(r105["start"] + 0.5 * (r105["end"] - r105["start"]), 2), "ink_end": 0.36})
json.dump(segs, open(pf, "w", encoding="utf-8"), indent=1)
print([(s["pos"], s["half"], round(s["t"], 1)) for s in segs])
