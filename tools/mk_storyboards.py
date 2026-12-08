#!/usr/bin/env python3
"""Generate Storyboards/Episode-NN.md (one source of truth per episode) + 00-Series-Overview.md from episodes/partition.json.
Timestamps columns are left blank except where tools/fill_storyboard_times.py has filled them (it preserves them on regeneration)."""
import os,re,json,glob,datetime
HM=os.environ["HOME"]; P=HM+"/mnt/Projects--Diary"; SB=P+"/Episodes/_series"; sys.path.insert(0,P+"/tools"); import epaths as E
rows=json.load(open(E.partition(),encoding="utf-8"))
def key(p): a,b=p.split("-"); return (int(a),int(b))
PG=sorted([os.path.basename(f)[:-4] for f in glob.glob(P+"/Text/EN/*.txt") if re.fullmatch(r"\d-\d+\.txt",os.path.basename(f))],key=key)
norm=lambda s:re.sub(r"\s+"," ",s).strip()
EN={p:norm(open(f"{P}/Text/EN/{p}.txt",encoding="utf-8-sig").read()) for p in PG}
PL={p:norm(open(f"{P}/Text/PL/{p}.txt",encoding="utf-8-sig").read()) for p in PG}
# old storyboard: notable rows by page, titles of notes
NOT={}
OLD=sorted(glob.glob(SB+"/Episode-[0-9][0-9]-storyboard.md")+glob.glob(SB+"/_backup-2026-11-30/Episode-[0-9][0-9]-storyboard.md"))
for f in OLD:
    for l in open(f,encoding="utf-8"):
        m=re.match(r"^\|\s*(\d-\d+)(?:\s*\(~[^)]*\))?\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$",l)
        if m and m.group(1) in EN and not m.group(2).startswith("-"): NOT[m.group(1)]=(m.group(2),m.group(3))
# dates with years
def years(rows):
    y=1939; prev=9; out=[]
    for r in rows:
        fe=tuple(r["first_entry"]) if r["first_entry"] else None
        if r["ep"]==1: out.append((datetime.date(1939,9,1),None)); continue
        if fe[0]<prev and prev-fe[0]>5: y+=1
        prev=fe[0]; out.append((datetime.date(y,fe[0],fe[1]),None))
    return out
st=[x[0] for x in years(rows)]
MN="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
fmt=lambda d:f"{d.day} {MN[d.month-1]} {d.year}"
def rng(i):
    a=st[i]
    if i==0: return "1 Sep 1939 – 14 Dec 1939"
    b=(st[i+1]-datetime.timedelta(days=1)) if i+1<len(rows) else datetime.date(1942,1,30)
    return f"{fmt(a)} – {fmt(b)}"
WPM={"en":137,"pl":119}; OVER=101   # Ep1 measured: speech pace 137 / 119 wpm; ~101 s opener+credits+pauses
def est(w,l): s=w/WPM[l]*60+OVER; return f"{int(s//60)}:{int(s%60):02d}"
def old_times(path):
    t={}
    if os.path.exists(path):
        for l in open(path,encoding="utf-8"):
            m=re.match(r"^\|\s*\d+\s*\|\s*(\d-\d+)\s*\|.*\|\s*([0-9:~]*)\s*\|\s*([0-9:~]*)\s*\|\s*[^|]*\|\s*$",l)
            if m: t[m.group(1)]=(m.group(2),m.group(3))
    return t
def portion(p,snip,after):
    t=EN[p]; i=t.find(norm(snip)[:30])
    if i<0: return None
    return len(t[i:].split()) if after else len(t[:i].split())
out_links=[]
for idx,r in enumerate(rows):
    n=r["ep"]; fp,lp=r["first_page"],r["last_page"]; pages=[p for p in PG if key(fp)<=key(p)<=key(lp)]
    nxt=rows[idx+1] if idx+1<len(rows) else None; prv=rows[idx-1] if idx>0 else None
    path=f"{P}/Episodes/{r['folder']}/Episode-{n:02d}_storyboard.md"; tm=old_times(path)
    firstsnip=None
    STATUS=('FINAL (cut version released 2026-11-30; see Final\\Episode-01)' if n==1 else ("Scripts cut; Ep2 job files generated; awaiting Jim's answers (Episodes\\prep-PL-flags-ep2-4.md)" if n==2 else 'Scope set 2026-12-02 (page-aligned); script cut; production not started'))
    L=[f"# Episode {n}: {r['title_en']} / {r['title_pl']}",""]
    L+=[f"- **Scope:** {rng(idx)} · pages {fp} → {lp} · folder `Episodes\\{r['folder']}\\`",
        f"- **Words:** EN {r['en_words']} | PL {r['pl_words']} · **Estimated runtime** EN ~{est(r['en_words'],'en')} | PL ~{est(r['pl_words'],'pl')} (Ep1 measured: EN 21:34, PL 19:27; target for every episode is ~Ep1)",
        f"- **Starts at:** {'the first page of the notebook (title, then the opening summary)' if n==1 else 'the dated entry of '+fmt(st[idx])}"+("" if n==1 else f" (continues from Episode {n-1}'s last entry)"),
        f"- **Ends at:** {'the sign-off of the summary and the first two captioned photographs; the first dated entry (15 Dec 1939) opens Episode 2' if n==1 else ('the last entry before Episode '+str(n+1)+' ('+fmt(st[idx+1])+')' if nxt else 'the end of the diary (30 Jan 1942)')}",
        "- **Status:** "+STATUS,"",
        "## Page sequence","",
        "Start EN / Start PL = time in the finished video (m:ss), filled during production by `tools\\fill_storyboard_times.py` from the subtitle files. `~` = page begins mid-sentence/mid-cue. Pages shared with a neighbouring episode show the whole page's words and are marked partial.","",
        "| # | Page | Scan | EN words | PL words | First line (EN) | Start EN | Start PL | Notes |","|--:|------|------|---------:|---------:|-----------------|---------:|---------:|-------|"]
    for k,p in enumerate(pages,1):
        ew,pw=len(EN[p].split()),len(PL[p].split()); note=""
        if k==1 and prv and prv["last_page"]==p:
            a=portion(p,r["_first_en"],True) if "_first_en" in r else None
            note="partial page: starts mid-page"
        if k==len(pages) and nxt and nxt["first_page"]==p: note="partial page: ends mid-page"
        if n==1 and p in("2-1","2-2"): note="sign-off and first captioned photographs"
        L.append(f"| {k} | {p} | [{p}.jpg](../../Images/{p}.jpg) | {ew} | {pw} | {EN[p][:70]} | {tm.get(p,('',''))[0]} | {tm.get(p,('',''))[1]} | {note} |")
    nl=[(p,NOT[p]) for p in pages if p in NOT and not (n>1 and p==fp and prv and prv['last_page']==p and False)]
    L+=["","## Notable pages: supplemental imagery candidates",""]
    if nl: L+=["| Page | Event | Suggested image subject |","|------|-------|--------------------------|"]+[f"| {p} | {e} | {s} |" for p,(e,s) in nl]
    else: L.append("*No strong notable-event candidate identified in this range (routine camp life): the diary page images carry the episode.*")
    ad=f"{P}/Episodes/{r['folder']}/images/archival"; fl=sorted(os.listdir(ad)) if os.path.isdir(ad) else []
    L+=["","## Assets on hand",""]
    L+=([f"- `Episodes\\{r['folder']}\\archival-images\\{f}`" for f in fl] if fl else ["- none yet in the episode folder (see `Archival-Images\\` research files and `credits.csv`)"])
    if n==1: L+=["- Ep1 on-screen images are listed in `episodes\\01.json` (`images`) and credited in `Final\\Episode-01\\description-*.txt`."]
    L+=["","## Open questions / flags",""]
    L+=["- Spoken-form and transcription questions: `Episodes\\prep-PL-flags-ep2-4.md` (links to scans and script lines)." if n in (2,3,4,5) else "- none logged yet."]
    open(path,"w",encoding="utf-8").write("\n".join(L)+"\n")
# overview
O=["# Stefan Pisulewski's Diary: Series Overview (19 episodes)","",
 "**Single source of truth for episode scope: `episodes\\partition.json`** (generated by `tools\\mk_partition.py`; this table is generated from it by `tools\\mk_storyboards.py`). Per-episode detail: `Storyboards\\Episode-NN.md`. Pipeline and gates: `PRODUCTION-SPEC.md`.","",
 "Scope was reset on 2026-11-30 after Episode 1 was cut to the summary (1 Sep – mid-Dec 1939). Episodes 2-19 each carry about as many words as Episode 1 (2735 EN words, 21:34 EN / 19:27 PL on screen), so every episode runs ~20-22 minutes. Boundaries are at dated entries (page-level targets snapped forward to the next entry); an episode may start or end mid-page. Titles marked *working title* are placeholders.","",
 "| Ep | Title (EN) | Title (PL) | Dates | Pages | EN words | PL words | Est. EN | Est. PL |","|---:|-----------|-----------|-------|-------|--------:|--------:|--------:|--------:|"]
for i,r in enumerate(rows):
    O.append(f"| {r['ep']} | {r['title_en']} | {r['title_pl']} | {rng(i)} | {r['first_page']} → {r['last_page']} | {r['en_words']} | {r['pl_words']} | {est(r['en_words'],'en')} | {est(r['pl_words'],'pl')} |")
tot_en=sum(r["en_words"] for r in rows); tot_pl=sum(r["pl_words"] for r in rows)
O+=["",f"Totals: {tot_en} EN words, {tot_pl} PL words. Estimated EN runtime ≈ {sum(int(est(r['en_words'],'en').split(':')[0]) for r in rows)//60} h {sum(int(est(r['en_words'],'en').split(':')[0]) for r in rows)%60} min (Ep1 measured; others estimated at 137 EN / 119 PL words per minute plus ~100 s of opener, credits and pauses).","",
 "## Research files keyed to the old 16-episode scope","",
 "`Archival-Images\\ep01..ep04\\` (landmarks, candidates, thumbs) and the `episode` column of `Archival-Images\\manifest.csv` use the OLD episode numbers. Old Ep2 research (1 Jan – 24 Feb 1940) now spans new Episodes 2-3; old Ep3 (Mar–May 1940) spans new 4-5; old Ep4 (May–Jun 1940) spans new 5-6. Use the dates in those files, not the episode number. Old episode folders and storyboards are in the `_backup-2026-11-30*` folders.","",
 "## Visual concept: dual imagery","",
 "At ~20 minutes per episode the diary page stays the visual anchor throughout, and archival photographs supplement it (the Ep1 compositor shows the page with the avatar and cuts image cards in at notable events). Most episodes should carry several archival images by the end of sourcing. Episodes with no notable event (routine camp life) rely on the page images alone; that is a finding, not a gap to fill.","",
 "## Archival sourcing notes","",
 "- The Polish National Digital Archive (szukajwarchiwach.gov.pl) outperformed NARA for this diary's subjects; see `Archival-Images\\manifest.csv` and `credits.csv`.",
 "- `Archival-Images\\General\\` holds equipment, uniform and insignia reference images used across episodes.",
 "- Ep3-Ep4 imagery remains an open search (see `Archival-Images\\ep03-ep04-search-report-2026-11-25.md`); no museum outreach without Jim's go-ahead."]
open(SB+"/00-Series-Overview.md","w",encoding="utf-8").write("\n".join(O)+"\n")
print("written",len(rows),"storyboards")
