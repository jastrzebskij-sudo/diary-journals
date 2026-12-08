#!/usr/bin/env python3
"""add_clip_links.py EP LANG  -- insert a 'Clip' column (after Start) into an existing flow file: a link to the single-chunk audio file (job 'out' path, relative to the episode folder),
so each row can be played standalone. Idempotent. Rows without a chunk id (OPEN/BLACK/HOLD/CREDITS) get an empty cell."""
import sys, os, re, json, glob
EP, L = int(sys.argv[1]), sys.argv[2].lower(); sys.path.insert(0, "D:/Claude/Projects/Diary/tools"); import epaths as E
ed = E.epdir(EP); fp = E.flow(EP, L.upper()); jf = f"{E.jobs(EP)}/ep{EP:02d}_{L}2.json"
out = {i["id"]: os.path.relpath(i["out"], ed).replace("\\", "/") for i in json.load(open(jf, encoding="utf-8"))["items"]}
lines = open(fp, encoding="utf-8").read().split("\n"); res = []; done = False
for l in lines:
    if l.startswith("| ID | Start |") and "| Clip |" not in l:
        l = l.replace("| ID | Start |", "| ID | Start | Clip |", 1); done = True
    elif l.startswith("|---|---|") and done and l.count("|") == 10 and "|---|---|---|---|---|---|---|---|---|" == l.replace(" ", ""):
        l = "|---|---|---|---|---|---|---|---|---|---|"
    elif l.startswith("| `") and done:
        c = re.split(r"(?<!\\)\|", l)   # ['', ' `id` ', ' start ', ...]
        cid = c[1].strip().strip("`"); link = f"[▶ play]({out[cid]})" if cid in out else ""
        c.insert(3, f" {link} "); l = "|".join(c)
    res.append(l)
txt = "\n".join(res)
if done:
    txt = txt.replace("**Start** (m:ss in the video)", "**Start** (m:ss in the video), **Clip** (click to play this chunk's audio on its own)", 1)
    txt = txt.replace("**Start** (filled later)", "**Start** (filled later), **Clip** (click to play this chunk's audio on its own; exists once the voice is generated)", 1)
    open(fp + ".preclip.bak", "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    open(fp, "w", encoding="utf-8", newline="\n").write(txt); print("clip column added:", fp, len(out), "clips")
else: print("already has a Clip column or no table:", fp)
