#!/usr/bin/env python3
"""clear_flow_notes.py FILE.md [FILE2.md ...] -- blank the JIM and CLAUDE cells (last two columns) of every table row; keeps a .with-notes backup next to it unless one exists."""
import sys, re, shutil, os
for f in sys.argv[1:]:
    b = f.replace(".md", ".with-notes-%s.md" % __import__("datetime").date.today().isoformat())
    if not os.path.exists(b): shutil.copy(f, b)
    out = []; n = 0
    for line in open(f, encoding="utf-8").read().split("\n"):
        if re.match(r"^\| (`|\*\*)?(e02|e03|OPEN|BLACK|HOLD|CREDITS)", line):
            c = re.split(r"(?<!\\)\|", line)
            if len(c) >= 11:
                if c[-3].strip() or c[-2].strip(): n += 1
                c[-3] = "  "; c[-2] = "  "; line = "|".join(c)
        out.append(line)
    open(f, "w", encoding="utf-8", newline="").write("\n".join(out)); print(f, "cleared", n)
