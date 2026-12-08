#!/usr/bin/env python
"""emit.py "message" [--level info|warn|error] [--source name]  -> appends one JSON line to status/events.jsonl
Dependency-free, never raises (a failing emit must not break a pipeline script)."""
import sys, os, json, time
from datetime import datetime
F = os.environ.get("DIARY_EVENTS", "D:/Claude/Projects/Diary/status/events.jsonl")
def emit(msg, level="info", source="pipeline"):
    try:
        t = time.time()
        line = json.dumps({"ts": datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds"), "epoch": int(t),
                           "level": level, "source": source, "msg": str(msg)}, ensure_ascii=False) + "\n"
        os.makedirs(os.path.dirname(F), exist_ok=True)
        with open(F, "ab") as f: f.write(line.encode("utf-8"))   # single append write, UTF-8, no BOM
    except Exception: pass
if __name__ == "__main__":
    a = sys.argv[1:]; lvl = "info"; src = "pipeline"; msg = []
    i = 0
    while i < len(a):
        if a[i] == "--level" and i + 1 < len(a): lvl = a[i + 1]; i += 2
        elif a[i] == "--source" and i + 1 < len(a): src = a[i + 1]; i += 2
        else: msg.append(a[i]); i += 1
    emit(" ".join(msg), lvl, src)
