#!/usr/bin/env python3
"""Compute episode scope (2026-11-30 repartition) and cut per-episode scripts.
usage: mk_partition.py [--apply]. Dry run prints boundaries only.
Rules: Ep1 is fixed (pages 1-1..2-2, ends after the sign-off photos). Ep2+ = equal EN word counts (target = Ep1's 2735 words) with boundaries at page level,
then snapped forward to the next dated entry (EN), and mapped to PL by (month,day). Sources: old per-episode scripts concatenated in order."""
import os,re,json,glob,sys,unicodedata
HM=os.environ["HOME"]; P=HM+"/mnt/Projects--Diary"; E=P+"/Episodes"; APPLY="--apply" in sys.argv
part=json.load(open("/tmp/partition.json")); eps=part["eps"]
OLD=sorted(d for d in os.listdir(E) if re.match(r"\d\d-",d))
def cat(fn):
    out=""
    for d in OLD:
        t=open(f"{E}/{d}/{fn}",encoding="utf-8-sig").read().replace("\r","").strip()
        if not out: out=t
        elif t[:1].islower() or not re.search(r"[.!?»”\"…)]$",out): out+=" "+t     # mid-sentence page break
        else: out+="\n\n"+t
    return out
TXT={"EN":cat("script-EN.txt"),"PL":cat("script-PL.txt"),"PLR":cat("script-PL-tts-reflowed.txt")}
MON="January|February|March|April|May|June|July|August|September|October|November|December"; EMON=MON.split("|")
ROM={"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XI":11,"XII":12}
PMON={"stycz":1,"lut":2,"marz":3,"marc":3,"kwie":4,"maj":5,"czerw":6,"lip":7,"sierp":8,"wrze":9,"paźdz":10,"list":11,"grud":12}
def paras(t):
    pos=0; out=[]
    for m in re.finditer(r"[^\n]+(?:\n(?!\s*\n)[^\n]+)*",t): out.append((m.start(),m.group(0)))
    return out
def edate(p):
    m=re.match(rf"(?:[A-Z][a-z]+,?\s+)?({MON})\s+(\d{{1,2}})\b",p) or None
    if m: return (EMON.index(m.group(1))+1,int(m.group(2)))
    m=re.match(rf"(?:[A-Z][a-z]+,?\s+)?(\d{{1,2}})\s+({MON})\b",p)
    return (EMON.index(m.group(2))+1,int(m.group(1))) if m else None
def pdate(p):
    m=re.match(r"(?:[A-ZŁŚŻŹĆ][a-ząćęłńóśźż]+\s+)?(\d{1,2})\s*[./]?\s*([IVX]+)\b",p)
    if m and m.group(2) in ROM: return (ROM[m.group(2)],int(m.group(1)))
    m=re.match(r"(\d{1,2})\s+([a-ząćęłńóśźż]+)",p)
    if m:
        for k,v in PMON.items():
            if m.group(2).startswith(k): return (v,int(m.group(1)))
    return None
def norm(s): return re.sub(r"\s+"," ",s)
def find_anchor(text,page,lang):
    pt=norm(open(f"{P}/Text/{lang}/{page}.txt",encoding="utf-8-sig").read()).strip()
    nt=norm(text)
    for n in (45,30,20):
        a=pt[:n]
        if a and nt.count(a)>=1: 
            # map back to original offset by searching the original (whitespace may differ)
            i=nt.index(a); return len(text)*i//max(1,len(nt)) if False else i, nt
    return None,nt
# entry list
EP_=[(s,p,edate(p)) for s,p in paras(TXT["EN"]) if edate(p)]
PL_=[(s,p,pdate(p)) for s,p in paras(TXT["PL"]) if pdate(p)]
def en_cut(page):
    i,nt=find_anchor(TXT["EN"],page,"EN")
    if i is None: return None
    # position in original text: locate via the same normalized snippet in original with flexible whitespace
    pt=norm(open(f"{P}/Text/EN/{page}.txt",encoding="utf-8-sig").read()).strip()[:30]
    rx=re.compile(r"\s+".join(map(re.escape,pt.split(" "))))
    m=rx.search(TXT["EN"]); 
    if not m: return None
    a=m.start()
    for s,p,d in EP_:
        if s>=a-1: return s,d
def pl_cut(date,page):
    pt=norm(open(f"{P}/Text/PL/{page}.txt",encoding="utf-8-sig").read()).strip()[:25]
    rx=re.compile(r"\s+".join(map(re.escape,pt.split(" ")))); m=rx.search(TXT["PL"]); a=m.start() if m else None
    cands=[(s,p) for s,p,d in PL_ if d==date]
    if a is not None:
        c=[x for x in cands if x[0]>=a-6000]
        if c: return c[0][0]
    return None
cuts=[]
for e in eps:
    r=en_cut(e["first"]); 
    if e["ep"]==2: r=next(((s,d) for s,p,d in EP_ if re.match(r"December 15, 1939",p)),None)
    if not r: print("NO EN ANCHOR for",e); sys.exit(1)
    pc=pl_cut(r[1],e["first"]); 
    if pc is None: print("NO PL CUT for",e["ep"],e["first"],r[1])
    cuts.append(dict(ep=e["ep"],page=e["first"],date=r[1],en=r[0],pl=pc))
for c in cuts: print(c)
json.dump(cuts,open("/tmp/cuts.json","w"))

# ---------------- compute scope + (with --apply) write files
import shutil,csv,bisect
TITLES={2:("Winter Quarters","Zimowe kwatery"),3:("South to the Vaucluse","Na południe, do Vaucluse"),4:("The Storm Breaks","Wybucha burza"),5:("The Fall of France","Upadek Francji"),
 6:("Behind the Wire","Za drutami"),7:("Uncertain Ground","Niepewny grunt"),8:("September 1940 (working title)","Wrzesień 1940 (tytuł roboczy)"),9:("Hendaye and Rumors","Hendaye i plotki"),
 10:("Passage to Africa","Przeprawa do Afryki"),11:("News From Home","Wieści z kraju"),12:("April's Reckonings","Kwietniowe rozrachunki"),13:("May 1941 (working title)","Maj 1941 (tytuł roboczy)"),
 14:("Barbarossa and Paderewski","Barbarossa i Paderewski"),15:("Damascus and the Polish-Soviet Pact","Damaszek i układ polsko-sowiecki"),16:("Fuzeau's Departure","Odjazd Fuzeau"),
 17:("Arrest and the Sahara","Areszt i Sahara"),18:("Christmas in the Desert","Boże Narodzenie na pustyni"),19:("The Hunger Strike","Strajk głodowy")}
SLUG=lambda n,t:f"{n:02d}-"+re.sub(r"[^A-Za-z0-9]+","-",t.replace("'","").replace("(working title)","").strip()).strip("-")
# PLR cut: same date, nearest to scaled position
PLR_=[(s,p,pdate(p)) for s,p in paras(TXT["PLR"]) if pdate(p)]
def plr_cut(date,plpos):
    tgt=plpos*len(TXT["PLR"])/len(TXT["PL"]); c=[(abs(s-tgt),s) for s,p,d in PLR_ if d==date]
    return min(c)[1]
for c in cuts: c["plr"]=plr_cut(tuple(c["date"]),c["pl"])
ends={"EN":[c["en"] for c in cuts]+[len(TXT["EN"])],"PL":[c["pl"] for c in cuts]+[len(TXT["PL"])],"PLR":[c["plr"] for c in cuts]+[len(TXT["PLR"])]}
starts={"EN":[0]+ends["EN"][:-1],"PL":[0]+ends["PL"][:-1],"PLR":[0]+ends["PLR"][:-1]}
# episodes: index 0 = Ep1, 1.. = Ep2..
pages_en={}
def key(p): a,b=p.split("-"); return (int(a),int(b))
PG=sorted([os.path.basename(f)[:-4] for f in glob.glob(P+"/Text/EN/*.txt") if re.fullmatch(r"\d-\d+\.txt",os.path.basename(f))],key=key)
PGT={p:norm(open(f"{P}/Text/EN/{p}.txt",encoding="utf-8-sig").read()) for p in PG}
def page_of(snippet):
    sn=norm(snippet).strip()
    for n in (40,25,15):
        for p in PG:
            if sn[:n] in PGT[p]: return p
    return None
rows=[]
for i in range(len(ends["EN"])):
    en=TXT["EN"][starts["EN"][i]:ends["EN"][i]].strip(); pl=TXT["PL"][starts["PL"][i]:ends["PL"][i]].strip(); plr=TXT["PLR"][starts["PLR"][i]:ends["PLR"][i]].strip()
    n=i+1; t=("Invasion and Flight","Inwazja i ucieczka") if n==1 else TITLES[n]
    fp=page_of(en[:60]) or ("1-1" if n==1 else None); lp=page_of(en[-60:])
    ds=[d for s_,p_,d in EP_ if starts["EN"][i]<=s_<ends["EN"][i]]
    rows.append(dict(ep=n,title_en=t[0],title_pl=t[1],folder=("01-Invasion-and-Flight" if n==1 else SLUG(n,t[0])),first_page=fp,last_page=lp,first_entry=ds[0] if ds else None,last_entry=ds[-1] if ds else None,
        en_words=len(en.split()),pl_words=len(pl.split()),_en=en,_pl=pl,_plr=plr))
for r in rows: print(r["ep"],r["folder"],r["first_page"],r["last_page"],r["first_entry"],r["last_entry"],r["en_words"],r["pl_words"])
if APPLY:
    BK=f"{E}/_backup-2026-11-30-pre-repartition"; os.makedirs(BK,exist_ok=True)
    # old Ep1 scripts -> backup, then trimmed
    d1=f"{E}/01-Invasion-and-Flight"; os.makedirs(BK+"/01-Invasion-and-Flight",exist_ok=True)
    for fn in ("script-EN.txt","script-PL.txt","script-PL-tts-reflowed.txt"): shutil.copy2(f"{d1}/{fn}",f"{BK}/01-Invasion-and-Flight/{fn}")
    for fn,k in (("script-EN.txt","_en"),("script-PL.txt","_pl"),("script-PL-tts-reflowed.txt","_plr")): open(f"{d1}/{fn}","w",encoding="utf-8").write(rows[0][k]+"\n")
    # old TSV rows by page
    tsv={}
    for d in OLD:
        f=f"{E}/{d}/prep-PL-replacements.tsv"
        if os.path.exists(f):
            L=open(f,encoding="utf-8-sig").read().splitlines(); hdr=L[0]
            for l in L[1:]: tsv.setdefault("rows",[]).append(l)
    for d in OLD[1:]: shutil.move(f"{E}/{d}",f"{BK}/{d}")
    ASSET={"pilsudski-portrait-AGAD-1425.jpg":3,"paris-occupation-208-PP-10A-3.jpg":5,"hitler-petain-montoire-handshake-24oct1940.jpg":9,"greek-soldier-captured-italian-tankette-kalamas-nov1940.jpg":9,
     "yugoslav-coup-demonstrations-pancevo-27mar1941.jpg":12,"rommel-north-africa-BA-146-1980-024-27A.jpg":12,"teleki-portrait-1941-NAC-2-16542.jpg":12,"barbarossa-german-troops-crossing-border-june22-1941.jpg":14,
     "paderewski-portrait-62-456.jpg":14,"sikorski-majski-signing-NAC-3210116-58927.jpg":15,"sikorski-portrait-208-PU-186A-1.jpg":15,"polish-carpathian-brigade-tobruk-1941.jpg":16,
     "huntziger-portrait-1941.jpg":17,"kiev-citadel-burning-bridge-BA-183-L20208.jpg":18}
    # new episode index of a page
    def ep_of_page(pg):
        for r in rows[1:]:
            if r["first_page"] and r["last_page"] and key(r["first_page"])<=key(pg)<=key(r["last_page"]): return r["ep"]
    for r in rows[1:]:
        d=f"{E}/{r['folder']}"; os.makedirs(d,exist_ok=True)
        for fn,k in (("script-EN.txt","_en"),("script-PL.txt","_pl"),("script-PL-tts-reflowed.txt","_plr")): open(f"{d}/{fn}","w",encoding="utf-8").write(r[k]+"\n")
        rr=[l for l in tsv.get("rows",[]) if (l.split("\t")[0][:1] in "23" and ep_of_page(l.split("\t")[0])==r["ep"])]
        if rr: open(f"{d}/prep-PL-replacements.tsv","w",encoding="utf-8").write("page\tfind\treplace\tkind\tnote\n"+"\n".join(rr)+"\n")
    for old in OLD[1:]:
        ad=f"{BK}/{old}/archival-images"
        if os.path.isdir(ad):
            for f in os.listdir(ad):
                ep=ASSET.get(f)
                if ep:
                    tr=next(x for x in rows if x["ep"]==ep); os.makedirs(f"{E}/{tr['folder']}/archival-images",exist_ok=True); shutil.copy2(f"{ad}/{f}",f"{E}/{tr['folder']}/archival-images/{f}")
    for r in rows: 
        for k in ("_en","_pl","_plr"): r.pop(k)
    json.dump(rows,open(f"{P}/Episodes/_series/partition.json","w",encoding="utf-8"),ensure_ascii=False,indent=1,default=list)
    print("applied")
