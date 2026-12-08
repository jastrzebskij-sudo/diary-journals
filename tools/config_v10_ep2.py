#!/usr/bin/env python3
"""Ep2 PL-only rebuild 2026-12-07: version v10 for the shared config; EN keeps its v9 audio (manifest copied to v10 so the compositor can read it);
adds image ph6 (Ep1 notebook scan s033_W_i1.jpg, Jim) for the 'three photographs from the nativity play' cue (PL 60 / EN 73)."""
import json, shutil, pathlib, sys
ED = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters"); cf = ED / "Episode-02_config.json"
C = json.load(open(cf, encoding="utf-8"))
if C["version"] == "v10": print("already"); sys.exit(0)
shutil.copy(cf, str(cf).replace(".json", ".pre-v10.json"))
C["images"]["ph6"] = {"file": "Episodes/01-Invasion-and-Flight/images/notebook/s033_W_i1.jpg", "crop": None, "en": "Photograph pasted into Stefan's notebook", "pl": "Fotografia wklejona do zeszytu Stefana", "rotate": 0}
hit = 0
for e in C["events"]:
    if e["key"] == "ph5" and e["pl"] == [60, 60]: e["key"] = "ph6"; hit += 1
assert hit == 1, hit
C["version"] = "v10"
json.dump(C, open(cf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
A = ED / "audio"; shutil.copy(A / "ep02_en_v9_manifest.json", A / "ep02_en_v10_manifest.json"); print("ok v10, ph6 cue set")
