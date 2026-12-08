#!/usr/bin/env python3
"""mk_pages_ep.py EP PLVER FIRST LAST [--ink-end X]  ->  Episodes/NN-*/work/compose/pages_pl.json   (draft; review)
Half-page cues for the compositor: one entry per half page {pos, half, a, b, t} where a..b = PL chunk range and t = start time (s) of chunk a in the PL audio.
Pages come from Archival-Images/nb1/nb1-page-map.csv (sheet position + half, first_words); FIRST/LAST like 19R 24R. The first half page starts at chunk 0.
A page starts at the first chunk (searching forward only) that contains the first 3 non-date words of the page's first_words. Not matched -> reported, page skipped (fix by hand).
--ink-end X sets ink_end on the last page (fraction of the page where the narrated text ends)."""
import sys, json, csv, re, unicodedata, os
EP = int(sys.argv[1]); PV = sys.argv[2]; F = sys.argv[3]; Lp = sys.argv[4]
ink = float(sys.argv[sys.argv.index("--ink-end") + 1]) if "--ink-end" in sys.argv else None
HM = os.environ.get("HOME", "D:/Claude/_home"); sys.path.insert(0, "D:/Claude/Projects/Diary/tools"); import epaths as E
fold = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
words = lambda s: re.findall(r"[^\W\d_]+", fold(s))
DATEW = set("styczen luty marzec kwiecien maj czerwiec lipiec poniedzialek wtorek sroda czwartek piatek sobota niedziela popielec palmowa wielka noc wielkanoc i ii iii iv v vi vii viii ix x xi xii r roku".split())
man = json.load(open(f"{E.audio(EP)}/ep{EP:02d}_pl_{PV}_manifest.json", encoding="utf-8"))
ctext = [words(m["text"]) for m in man]
rows = [r for r in csv.DictReader(open(r"D:\Claude\Projects\Diary\Archival-Images\nb1\nb1-page-map.csv", encoding="utf-8-sig"))]
def key(r): return (int(r["position"]), 0 if r["half"] == "L" else 1)
p0 = (int(F[:-1]), 0 if F[-1] == "L" else 1); p1 = (int(Lp[:-1]), 0 if Lp[-1] == "L" else 1)
sel = []; seen = set()
for r in sorted(rows, key=key):
    k = key(r)
    if p0 <= k <= p1 and k not in seen: seen.add(k); sel.append(r)
out = []; cur = 0; rep = []
for n, r in enumerate(sel):
    if n == 0: a = 0
    else:
        fw = [w for w in words(r["first_words"]) if w not in DATEW][:3]
        a = None
        for i in range(cur, len(man)):
            flat = " ".join(ctext[i]); nxt = " ".join(ctext[i] + (ctext[i + 1] if i + 1 < len(man) else []))
            if " ".join(fw) in nxt and (fw[0] in ctext[i][:40] or not ctext[i]): a = i; break
        if a is None:
            # fall back: any chunk (forward) containing the whole phrase
            for i in range(cur, len(man)):
                if " ".join(fw) in " ".join(ctext[i]): a = i; break
        if a is None and len(fw) >= 2:  # two-word fallback (spelling variants between page map and transcript)
            for i in range(cur, len(man)):
                if " ".join(fw[:2]) in " ".join(ctext[i]): a = i; break
        if a is None:
            rep.append(f"INTERPOLATED {r['position']}{r['half']}: {r['first_words'][:50]} (no text match; placed by text share, CHECK)")
            out.append({"pos": int(r["position"]), "half": r["half"], "a": None, "b": None, "t": None, "_interp": True}); continue
    cur = a
    out.append({"pos": int(r["position"]), "half": r["half"], "a": a, "b": a, "t": round(man[a]["start"], 2)})
# interpolate unmatched pages between their matched neighbours by character share
if any(x.get("_interp") for x in out):
    cum = [0]
    for m in man: cum.append(cum[-1] + len(m["text"]))
    for i, x in enumerate(out):
        if not x.get("_interp"): continue
        j0 = i - 1
        while j0 >= 0 and out[j0].get("_interp"): j0 -= 1
        j1 = i + 1
        while j1 < len(out) and out[j1].get("_interp"): j1 += 1
        a0 = out[j0]["a"] if j0 >= 0 else 0
        a1 = out[j1]["a"] if j1 < len(out) else len(man)
        frac = (i - j0) / float(j1 - j0)
        tgt = cum[a0] + frac * (cum[a1] - cum[a0])
        a = next((k for k in range(a0, a1) if cum[k + 1] >= tgt), a0)
        a = max(a, a0 + 1) if a1 - a0 > 1 else a0
        x["a"] = a; x["b"] = a; x["t"] = round(man[a]["start"], 2); del x["_interp"]
for i in range(len(out) - 1): out[i]["b"] = out[i + 1]["a"]
if out: out[-1]["b"] = len(man)
if out and ink is not None: out[-1]["ink_end"] = ink
pth = f"{E.compose(EP)}/pages_pl.json"; os.makedirs(os.path.dirname(pth), exist_ok=True)
if os.path.exists(pth): os.replace(pth, pth + ".bak")
json.dump(out, open(pth, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", pth, len(out), "pages"); [print(" ", x) for x in out]; [print(" ", x) for x in rep]
