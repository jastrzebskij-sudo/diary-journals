#!/usr/bin/env python3
"""add_source_col.py [EP ...]   add/refresh a `Source` column (links to the scan images of the original text) in Episode-NN_{PL,EN}_flow.md (Ep2-19 by default).
The column sits just before JIM (so Original/Spoken/JIM/CLAUDE positions used by other tools do not move). Safe to re-run: an existing Source column is recomputed.
Links: ../../Images/<label>.jpg (same as the flag links). Labels: partition.json first_page..last_page.
Accuracy:
  - Episodes covered by Archival-Images\\nb1\\nb1-page-map.csv (first words of every half page; currently Ep2-Ep5): PL rows are matched to the real half pages by those words
    (exact: no mark; a row with a page break inside lists both pages). EN rows use the same page boundaries by share of text (close, marked ≈).
  - Other episodes: every row is an ESTIMATE from its share of the episode's text spread over the episode's pages (marked ≈; expect +/- 1 page).
Page labels from the page map: sequential from 13R = 2-3, skipping duplicate scans and whole-page clippings (checked: 25L = 2-26, 34R = 2-39)."""
import sys, os, re, json, math, csv, unicodedata
sys.path.insert(0, "D:/Claude/Projects/Diary/tools"); import epaths as E
IMG = r"D:\Claude\Projects\Diary\Images"
key = lambda s: tuple(int(x) for x in s.split("-"))
labels = sorted([f[:-4] for f in os.listdir(IMG) if re.fullmatch(r"\d-\d+\.jpg", f)], key=key)
LAB = {l: i for i, l in enumerate(labels)}
PART = json.load(open(E.partition(), encoding="utf-8")); PART = PART["value"] if isinstance(PART, dict) else PART
SPLIT = re.compile(r"(?<!\\)\|")
fold = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
words = lambda s: re.findall(r"[^\W\d_]+", fold(s))
DATEW = set("styczen luty marzec kwiecien maj czerwiec lipiec poniedzialek wtorek sroda czwartek piatek sobota niedziela popielec palmowa wielka noc wielkanoc i ii iii iv v vi vii viii ix x xi xii r roku".split())
def page_seq():
    rows = list(csv.DictReader(open(r"D:\Claude\Projects\Diary\Archival-Images\nb1\nb1-page-map.csv", encoding="utf-8-sig")))
    rows = [r for r in rows if r["half"] in ("L", "R") and 13 <= int(r["position"]) < 100 and not r["notes"].upper().startswith("DUPLICATE")]
    rows.sort(key=lambda r: (int(r["position"]), 0 if r["half"] == "L" else 1))
    out = []; seen = set(); n = 3
    for r in rows:
        k = (int(r["position"]), r["half"])
        if k in seen: continue
        seen.add(k)
        if k < (13, "R"): continue
        out.append((f"2-{n}", r["first_words"].strip())); n += 1
    return out
PSEQ = page_seq()
def ep_labels(n):
    p = next(x for x in PART if x["ep"] == n)
    a, b = LAB.get(p["first_page"]), LAB.get(p["last_page"])
    if a is None: a = next(i for i, l in enumerate(labels) if key(l) >= key(p["first_page"]))
    if b is None: b = max(i for i, l in enumerate(labels) if key(l) <= key(p["last_page"]))
    return labels[a:b + 1]
def link(l): return f"[{l}](../../Images/{l}.jpg)"
def parse(path):
    lines = open(path, encoding="utf-8").read().split("\n"); rows = []
    for i, ln in enumerate(lines):
        if ln.startswith("| `e"): rows.append((i, SPLIT.split(ln)))
    return lines, rows
def shares(rows):
    ln = [max(1, len(re.sub(r"<br>|`", " ", cs[4]).strip())) for _, cs in rows]
    tot = float(sum(ln)); c = 0; out = []
    for x in ln: out.append((c / tot, (c + x) / tot)); c += x
    return out
def _find(ow, fwl, start):
    for i in range(start, len(ow)):
        rw = [w for w in ow[i] if w not in DATEW]
        for j in range(len(rw) - len(fwl) + 1):
            if rw[j:j + len(fwl)] == fwl: return (i, j)
    return None
def match_pages(n, labs, plrows):
    """-> list of boundaries [(row_index, label, mid)] or None if the page map does not cover this episode.
    Pages whose first words are not found (spelling differences, photo pages) get an interpolated boundary between their matched neighbours."""
    seq = [(l, fw) for l, fw in PSEQ if l in labs or (labs and key(l) == (key(labs[-1])[0], key(labs[-1])[1] + 1))]
    if len(seq) < 3 or not all(l in dict(PSEQ) for l in labs[:2]): return None
    if key(labs[-1]) > key(PSEQ[-1][0]) or key(labs[0]) < key(PSEQ[0][0]): return None
    ow = [words(cs[4]) for _, cs in plrows]
    sh = shares(plrows)
    hits = []; cur = 0
    for l, fw in seq:
        allw = [w for w in words(fw) if w not in DATEW]
        hit = None
        for k in (3, 2):
            if len(allw) >= k and hit is None: hit = _find(ow, allw[:k], cur)
        if hit: cur = hit[0]
        hits.append((l, hit))
    miss = sum(1 for l, h in hits if h is None and l != labs[0])
    if miss > len(seq) * 0.5: return None
    # interpolate missed boundaries by text share between matched neighbours
    rowsn = len(plrows); known = [(l, h[0] if h else None, (h[1] > 2) if h else False) for l, h in hits]
    lastk = max((k for k, x in enumerate(known) if x[1] is not None), default=0)
    trailing = known[lastk + 1:]; known = known[:lastk + 1]
    for idx, (l, r, mid) in enumerate(known):
        if r is not None or l == labs[0]: continue
        a = next((known[k][1] for k in range(idx - 1, -1, -1) if known[k][1] is not None), 0)
        b = next((known[k][1] for k in range(idx + 1, len(known)) if known[k][1] is not None), rowsn)
        na = sum(1 for k in range(idx) if known[k][1] is None) - sum(1 for k in range(idx) if known[k][1] is None and known[k][1] is not None)
        # position among the consecutive misses
        left = idx - 1
        while left >= 0 and known[left][1] is None and known[left][0] != labs[0]: left -= 1
        right = idx + 1
        while right < len(known) and known[right][1] is None: right += 1
        frac = (idx - left) / float(right - left)
        fa = sh[min(a, rowsn - 1)][0]; fb = sh[min(b, rowsn - 1)][0] if b < rowsn else 1.0
        tgt = fa + frac * (fb - fa)
        rr = next((q for q in range(rowsn) if sh[q][1] >= tgt), rowsn - 1)
        known[idx] = (l, max(a, min(rr, rowsn - 1)), False)
    bounds = [(0, labs[0], False)]
    for l, r, mid in known:
        if l == labs[0]: continue
        bounds.append((r, l, mid))
    return bounds
def row_pages_exact(i, bounds, labs):
    prev = bounds[0][1]; ls = []
    for bi, l, mid in bounds:
        if bi < i: prev = l
        elif bi == i:
            if mid: ls = [prev, l]
            else: ls = [l]
            prev = l
    if not ls: ls = [prev]
    return ls
def run(n):
    labs = ep_labels(n); np_ = len(labs); data = {}
    for L in ("PL", "EN"):
        p = E.flow(n, L)
        if os.path.exists(p): data[L] = (p,) + parse(p)
    if not data: return
    bounds = match_pages(n, labs, data["PL"][2]) if "PL" in data else None
    # boundary shares (PL text share at the boundary row) for EN rows
    bsh = None
    if bounds:
        psh = shares(data["PL"][2]); bsh = [(l, psh[bi][0]) for bi, l, _ in bounds]
    for L, (path, lines, rows) in data.items():
        sh = shares(rows); new = {}
        for k, ((i, cs), (f0, f1)) in enumerate(zip(rows, sh)):
            if bounds and L == "PL": ls = row_pages_exact(k, bounds, labs); mark = ""
            elif bounds:
                def at(f):
                    cur = bsh[0][0]
                    for l, b in bsh:
                        if f + 1e-9 >= b: cur = l
                    return cur
                a = at(f0 + 1e-6); b = at(max(f0, f1 - 1e-6)); ls = [l for l in labels if key(a) <= key(l) <= key(b)]; mark = "≈ "
            else:
                i0 = min(np_ - 1, int(f0 * np_ + 1e-6)); i1 = min(np_ - 1, max(i0, int(math.ceil(f1 * np_ - 1e-6)) - 1)); ls = labs[i0:i1 + 1]; mark = "≈ "
            new[i] = mark + " ".join(link(l) for l in ls)
        hdr_line = next(x for x in lines if x.startswith("| ID")); hdr_cols = len(SPLIT.split(hdr_line))
        hdr_has = any(c.strip() == "Source" for c in SPLIT.split(hdr_line))
        out = []
        for i, ln in enumerate(lines):
            cs = SPLIT.split(ln)
            if ln.startswith("| ID"):
                if not hdr_has: cs.insert(len(cs) - 3, " Source ")
                out.append("|".join(cs)); continue
            if re.match(r"^\|[-: |]+\|$", ln):
                if not hdr_has and len(cs) == hdr_cols: cs.insert(len(cs) - 3, "---")
                out.append("|".join(cs)); continue
            if i in new:
                if hdr_has: cs[len(cs) - 4] = " " + new[i] + " "
                else: cs.insert(len(cs) - 3, " " + new[i] + " ")
                out.append("|".join(cs)); continue
            out.append(ln)
        open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
        print(f"Ep{n} {L}: {len(rows)} rows, {'page-map match (' + str(len(bounds)) + ' pages)' if bounds else 'estimate'}, pages {labs[0]}..{labs[-1]}")
def main():
    eps = [int(x) for x in sys.argv[1:]] or list(range(2, 20))
    for n in eps:
        try: run(n)
        except Exception as ex: print(f"Ep{n}: FAILED {ex!r}")
main()
