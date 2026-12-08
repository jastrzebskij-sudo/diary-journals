#!/usr/bin/env python3
"""seed_flags_ep.py EP  -- put the questions for an episode ON THE FLOW ROWS they concern (CLAUDE cell), so Jim answers in the JIM cell next to the text, scan link and clip.
Sources: (1) the episode's section in _series/prep-PL-flags-ep2-4.md (placed by the quoted source text), (2) automatic lint of the spoken text (checks learned from Ep2).
Marks:  `Q:` blocks production until Jim answers in the JIM cell (any text, e.g. `A: yes` / `A: ok`).  `C:` = confirmation, default YES unless Jim writes in the JIM cell.  Seeded text ends with [auto];
re-running removes the old seeded text and writes it again (Jim's JIM cells and Claude's own answers are never touched; only text ending [auto] is replaced)."""
import sys, os, re, json, glob, unicodedata
EP = int(sys.argv[1]); sys.path.insert(0, "D:/Claude/Projects/Diary/tools"); import epaths as E
ed = E.epdir(EP); N = f"{EP:02d}"
fold = lambda s: re.sub(r"[^a-z0-9]", "", "".join(c for c in unicodedata.normalize("NFKD", s.lower().replace("ł", "l")) if not unicodedata.combining(c)))
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
SPLIT = re.compile(r"(?<!\\)\|")
def load(L):
    p = E.flow(EP, L.upper()); lines = open(p, encoding="utf-8").read().split("\n"); return p, lines
def cells(l): return [x for x in SPLIT.split(l)]   # keeps leading '' and trailing ''
def row_id(l):
    c = cells(l); return c[1].strip().strip("`") if len(c) > 5 else None
def esc(s): return s.replace("|", "/").replace("\n", " ").strip()
AUTO = re.compile(r"(?:Q|C): .*?\[auto\](?:<br>)?", re.S)
# ---- master flags
def master_flags():
    src = open(E.SERIES + "/prep-PL-flags-ep2-4.md", encoding="utf-8").read().split("\n"); out = []; on = False; cur = None
    for l in src:
        if l.startswith("## "): on = l.startswith(f"## Episode {EP}:"); cur = None; continue
        if not on: continue
        if l.startswith("- "): cur = {"text": l[2:].strip(), "scans": []}; out.append(cur)
        elif cur is not None and "Original page scans" in l: cur["scans"] = re.findall(r"\[(\d-\d+)\]", l)
    return out
def classify(t):
    if re.search(r"\bA:", t): return None   # already answered in the master file
    if "stray page number" in t.lower(): return "C"   # skipped by default (page numbers are not read)
    if "OK?" in t and t.count("?") == 1: return "C"
    if "?" in t or "not decided" in t or "how to narrate" in t.lower(): return "Q"
    return "C"
def snippets(t): return [s for s in (a or b for a, b in re.findall(r'"([^"]{3,45})"|“([^”]{3,45})”', t)) if len(fold(s)) >= 4]
pl_p, pl_lines = load("pl"); en_p, en_lines = load("en")
def orig_of(l): c = cells(l); return c[4] if len(c) > 9 else ""
def spoken_of(l): c = cells(l); return c[5] if len(c) > 9 else ""
pl_rows = [(i, row_id(l)) for i, l in enumerate(pl_lines) if l.startswith("| `e")]
add = {"pl": {}, "en": {}}      # (line index) -> list of texts
def put(lang, idx, kind, text): add[lang].setdefault(idx, []).append(f"{kind}: {esc(text)} [auto]")
first_pl = pl_rows[0][0]
# ---- 1) master flags
unplaced = 0
for f in master_flags():
    kind = classify(f["text"])
    if not kind: continue
    scans = " ".join(f"[scan {p}](../../Images/{p}.jpg)" for p in f["scans"])
    placed = None
    for sn in snippets(f["text"]):
        fs = fold(sn)
        for i, rid in pl_rows:
            if fs in fold(orig_of(pl_lines[i]).replace("<br>", " ").translate(SUP)): placed = i; break
        if placed is not None: break
    if placed is None: placed = first_pl; unplaced += 1; txt = "(episode-level, chunk not located) " + f["text"]
    else: txt = f["text"]
    put("pl", placed, kind, txt + (" — " + scans if scans else ""))
# ---- 2) lint on spoken/original text (PL rows) and EN rows
MON = r"(?:stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia|lipiec|luty|maj|czerwiec)"
for i, rid in pl_rows:
    o = orig_of(pl_lines[i]).replace("<br>", " "); s = spoken_of(pl_lines[i])
    if re.search(r"(Brak wpisu)\.?\s*$", s): put("pl", i, "Q", f"spoken as “Brak wpisu” (nothing under the date). Check the page: is there really no entry, or is it split by a page break?")
    if re.search(MON + r"\s+(czterdzie|trzydzie)\w*\s", s) and "tysiąc" not in s.split(MON[:0] or "xx")[0][-60:]: put("pl", i, "Q", "a date inside this chunk was not read as a date (year read as a number?): " + re.search(r".{0,40}" + MON + r"\s+(czterdzie|trzydzie)\w*.{0,20}", s).group(0))
    if re.search(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]", o): put("pl", i, "C", "time written with superscript minutes, spoken as written (e.g. “szóstej trzydzieści”); confirm")
    if re.search(r"\.\.|…", o): put("pl", i, "Q", "gap or unfinished word in the original (“…” / “..”): how should it be narrated?")
    if re.search(r"\b\d{4,}\b", o) and "tysiąc" not in s: put("pl", i, "Q", "long number in the original: speak as one number or digit by digit?")
    for m in re.finditer(r"\b(komp|kpr|kpt|por|ppor|mjr|plut|sierż|szer|płk|ppłk|gen|zaw|d-ca|dca|bryg|dyw|bat|baon|panc|kaw|ob|kw|nr)\.", s, re.I): put("pl", i, "Q", f"abbreviation left unexpanded in the spoken text: “{m.group(0)}”"); break
    if re.search(r"\bS(?:te|t|-te|aint)\.?\s+[A-ZŁŚŻŹ]|\bSt̶e̶", o): put("pl", i, "C", "saint's name (Ste/S-te …) spoken as “Sainte …”; confirm")
    if re.search(r"\d", s): put("pl", i, "Q", "digits left in the spoken text: " + ", ".join(re.findall(r"\S*\d\S*", s)[:3]))
for l_i, l in enumerate(en_lines):
    if not l.startswith("| `e"): continue
    s = spoken_of(l)
    if re.search(r"\d", s): put("en", l_i, "Q", "digits left in the spoken text: " + ", ".join(re.findall(r"\S*\d\S*", s)[:3]))
    if re.search(r"(No entry)\.?\s*$", s): put("en", l_i, "Q", "spoken as “No entry” (nothing under the date); check the page for a split date")

import datetime
_MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
_WD = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
def _year(ep, mo):
    if ep == 1: return 1939
    if ep == 2: return 1939 if mo == 12 else 1940
    if ep <= 9: return 1940
    if ep == 10: return 1941 if mo == 1 else 1940
    if ep == 19: return 1942 if mo == 1 else 1941
    return 1941
def date_lint():
    prev = None
    for l_i, l in enumerate(en_lines):
        if not l.startswith("| `e"): continue
        o = orig_of(l).replace("<br>", " ").strip()
        m = re.match(r"^(?:(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),?\s+)?(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})(?:,? (\d{4}))?(?:,?\s*(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday))?\b", o)
        if not m: continue
        wd = m.group(1) or m.group(5); mo = _MON[m.group(2)]; d = int(m.group(3)); y = int(m.group(4) or _year(EP, mo))
        try: dt = datetime.date(y, mo, d)
        except ValueError: put("en", l_i, "Q", f"impossible date {m.group(2)} {d}, {y}"); continue
        if prev and dt < prev[0] and (prev[0] - dt).days < 300:
            put("en", l_i, "Q", f"date out of sequence: {m.group(2)} {d} comes after {prev[0].strftime('%B')} {prev[0].day} (typo in the diary or in the transcription? check the scan)")
        elif wd and _WD[dt.weekday()] != wd:
            alt = [x for x in (datetime.date(y, mo - 1 if mo > 1 else 12, d) if True else None,) if False]
            put("en", l_i, "Q", f"weekday “{wd}” does not match {m.group(2)} {d}, {y} (a {_WD[dt.weekday()]}); typo in the diary or the transcription? check the scan")
        prev = (dt, l_i)
date_lint()
# ---- 3) write back (replace old [auto] text, keep everything else)
def write(path, lines, lang):
    out = []; n = {"Q": 0, "C": 0}
    for i, l in enumerate(lines):
        if l.startswith("| `e"):
            c = cells(l)
            if len(c) > 9:
                last = AUTO.sub("", c[-2]).strip(); last = re.sub(r"(<br>)+$", "", last).strip()
                new = add[lang].get(i, [])
                for t in new: n[t[0]] += 1
                if new: last = (last + "<br>" if last else "") + "<br>".join(new)
                c[-2] = " " + last + " " if last else "  "; l = "|".join(c)
        out.append(l)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return n
npl = write(pl_p, pl_lines, "pl"); nen = write(en_p, en_lines, "en")
print(f"Ep{EP}: PL Q={npl['Q']} C={npl['C']} | EN Q={nen['Q']} C={nen['C']} | master flags unplaced={unplaced}")
