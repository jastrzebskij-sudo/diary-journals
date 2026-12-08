#!/usr/bin/env python3
"""mk_flow_ep.py EP  ->  Episode-NN_{EN,PL}_chunks.json + Episode-NN_{EN,PL}_flow.md  (one row per voice chunk)
Run on Windows with HOME=D:\\Claude\\_home, PYTHONUTF8=1, DJV_FONT=...lab\\fonts\\DejaVuSerif.ttf (it execs build_episode.py for the real on-screen timeline).
Never overwrites the JIM / CLAUDE columns: if a flow file already exists, existing notes are carried over by chunk id (a .bak is kept)."""
import sys,os,re,json,difflib,unicodedata,shutil,datetime,csv
EPN=int(sys.argv[1]); HM=os.environ["HOME"]; P=HM+"/mnt/Projects--Diary"; A=HM+"/mnt/Assets--Diary"
sys.path.insert(0,P+"/tools"); import epaths as E
fold=lambda s:"".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))
def toks(t): return [(m.group(),m.start(),m.end()) for m in re.finditer(r"[^\W_]+",t)]
def nrm(w): w=fold(w); return "i" if w=="eye" else w
def mmss(t): t=max(0,t); return f"{int(t//60)}:{t%60:04.1f}" if False else f"{int(t//60)}:{int(t%60):02d}"
def esc(s): return s.replace("|","\\|").replace("\n"," ").strip()
LANGS={"en":"EN","pl":"PL"}
def build_model(L):
    sys.argv=["build_episode.py",str(EPN),L,"none"]; ns={"__name__":"b"}; exec(open(A+"/lab/video/ep1/build_episode.py").read(),ns); return ns
def orig_text(L):
    return open(f"{E.text(EPN)}/script-{L.upper()}.txt",encoding="utf-8-sig").read().replace("\r\n","\n")
def align(chunks,orig):
    """map chunk start/end (in spoken tokens) to char offsets in the original text"""
    spoken=[]; bounds=[]
    for c in chunks: bounds.append(len(spoken)); spoken+= [t[0] for t in toks(c["text"])]
    bounds.append(len(spoken)); ot=toks(orig)
    S=[nrm(w) for w in spoken]; Oo=[nrm(t[0]) for t in ot]
    sm=difflib.SequenceMatcher(None,S,Oo,autojunk=False); ops=sm.get_opcodes()
    def f(i):  # spoken token index -> original token index (float for interpolation inside replaced blocks)
        for tag,i1,i2,j1,j2 in ops:
            if i1<=i<i2 or (i==i2==len(S) and tag=="equal"):
                if tag=="equal": return j1+(i-i1)
                return j1+(j2-j1)*((i-i1)/max(1,i2-i1))
            if i==i2 and tag!="equal" and i2==len(S): return j2
        return len(Oo)
    pos=[]
    for b in bounds:
        x=f(b); pos.append(int(round(x)) if x<len(Oo) else len(Oo))
    pos[0]=0; pos[-1]=len(Oo)
    for k in range(1,len(pos)): pos[k]=max(pos[k],pos[k-1])
    ratio=sm.ratio()
    return pos,ot,ratio,ops,S,Oo
def slice_txt(orig,ot,a,b):
    if a>=b or a>=len(ot): return ""
    s=ot[a][1]; e=ot[min(b,len(ot))-1][2]
    while e<len(orig) and orig[e] in ".,;:!?)”\"’…": e+=1
    return re.sub(r"\s*\n\s*\n\s*"," ¶ ",orig[s:e]).replace("\n"," ").strip()
def changes(chunk_text,orig_seg):
    """orig -> spoken substitutions, informative only"""
    a=toks(orig_seg); b=toks(chunk_text); A_=[nrm(x[0]) for x in a]; B_=[nrm(x[0]) for x in b]; out=[]
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A_,B_,autojunk=False).get_opcodes():
        if tag=="equal": continue
        o=" ".join(x[0] for x in a[i1:i2]); s=" ".join(x[0] for x in b[j1:j2])
        if o.lower()==s.lower(): continue
        out.append(f"{o or '∅'} → {s or '∅'}")
    return out
NUMPL=re.compile(r"^(jeden|jedna|jedno|dwa|dwie|trzy|cztery|piec|szesc|siedem|osiem|dziewiec|dziesiec|jedenast|dwunast|trzynast|czternast|pietnast|szesnast|siedemnast|osiemnast|dziewietnast|dwudziest|trzydziest|czterdziest|piecdziesi|szescdziesi|siedemdziesi|osiemdziesi|dziewiecdziesi|sto|stu|dwiescie|trzysta|czterysta|piecset|szescset|siedemset|osiemset|dziewiecset|tysiac|pierwsz|drugi|trzeci|czwart|piat|szost|siodm|osm|dziewiat|dziesiat|trzech|czterech)\w*$")
NUMEN=re.compile(r"^(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|thirtieth|o|clock)\w*$")
def qa_diff(spoken,heard,lang,partial=False):
    if not heard: return ""
    pat=NUMPL if lang=="pl" else NUMEN; skip={"yes","tak"}
    hy={nrm(w) for m_ in re.finditer(r"\w+(?:-\w+)+",spoken) for w in m_.group().split("-")}
    a=[(w,nrm(w)) for w in [x[0] for x in toks(spoken)]]; b=[(w,nrm(w)) for w in [x[0] for x in toks(heard)]]
    a=[x for x in a if not re.search(r"\d",x[1]) and not pat.match(x[1])]; b=[x for x in b if not re.search(r"\d",x[1]) and not pat.match(x[1]) and x[1] not in skip]
    if partial and b: b=b[:-1]
    out=[]
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[x[1] for x in a],[x[1] for x in b],autojunk=False).get_opcodes():
        if tag=="equal": continue
        sp=" ".join(x[0] for x in a[i1:i2]); hd=" ".join(x[0] for x in b[j1:j2]); sf=nrm(sp); hf=nrm(hd)
        if not sp and not hd: continue
        if partial and j1>=len(b): continue
        if sp and all(x[1] in hy for x in a[i1:i2]): continue
        if sp and hd and difflib.SequenceMatcher(None,sf,hf).ratio()>=0.75: continue
        if sp and not hd and (i2-i1)<2: continue
        if hd and not sp and (j2-j1)<2: continue
        out.append("said \u201c"+(hd or "(nothing)")+"\u201d for \u201c"+(sp or "(extra)")+"\u201d")
    return "; ".join(out[:3])[:220]
def sim(a,b):
    A_=[nrm(x[0]) for x in toks(a)]; B_=[nrm(x[0]) for x in toks(b) if not x[0].isdigit()]
    A_=[w for w in A_ if not w.isdigit()]
    return difflib.SequenceMatcher(None,A_,B_,autojunk=False).ratio() if A_ and B_ else 1.0
def screen_model(ns):
    O,OP,BLK,TOT,CR0=ns["O"],ns["OP"],ns["BLK"],ns["TOTAL"],ns["CRED0"]; pt=ns["ptimes"]; PG=ns["PAGES"]; imgs=ns["imgs"]; absn=ns["absn"]; CAP=ns["CAP"]
    def pageat(t):
        k=0
        for i,x in enumerate(pt[:-1]):
            if x<=t+1e-6: k=i
        return k
    def state(t):
        if t<OP: return "OPENER (newsreel clip + its audio)"
        if t<OP+BLK: return "BLACK"
        if t<O: return "PORTRAIT STILL (full frame, before voice)"
        if t>=CR0: return "CREDITS"
        pos,half=PG[min(pageat(t),len(PG)-1)]; pg=f"journal {pos}{half}"
        for im in imgs:
            if im["a"]-0.5<=t<im["b"]+0.5:
                fn=os.path.basename(CAP[im["key"]][0]); return f"{pg} dimmed + PHOTO CARD {im['key']} ({fn}), avatar out"
        for a,b in absn:
            if a<=t<b: return f"{pg}, avatar out"
        s=f"avatar + {pg}"
        if t<O+2.2: s="avatar → journal transition"
        if O+6<=t<O+16: s+=" + title lower-third"
        return s
    def describe(a,b):
        pts={a,b}
        for x in list(pt)+[O,O+2.2,O+6,O+16,CR0,OP,OP+BLK]+[y for im in imgs for y in (im["a"]-0.5,im["b"]+0.5)]+[y for ab in absn for y in ab]:
            if a<x<b: pts.add(x)
        pts=sorted(pts); runs=[]
        for s0,s1 in zip(pts,pts[1:]):
            st=state((s0+s1)/2)
            if runs and runs[-1][1]==st: continue
            runs.append((s0,st))
        if len(runs)==1: return runs[0][1],[{"t":round(a,2),"state":runs[0][1]}]
        return " → ".join(f"[{mmss(t)}] {st}" if i else st for i,(t,st) in enumerate(runs)),[{"t":round(t,2),"state":st} for t,st in runs]
    return state,describe
def clip(it):
    return f"[▶ play]({os.path.relpath(it['out'],E.epdir(EPN)).replace(chr(92),'/')})" if it.get('out') else ''
def carry_notes(path):
    notes={}
    if os.path.exists(path):
        for l in open(path,encoding="utf-8").read().split("\n"):
            if l.startswith("|"):
                c=[x.strip() for x in re.split(r"(?<!\\)\|",l.strip().strip("|"))]
                if len(c)>=7 and re.match(r"^`?(e\d\d(en|pl)\d{3}|OPEN|BLACK|HOLD|CREDITS)`?$",c[0].strip("`")): notes[c[0].strip("`")]=(c[-2],c[-1])
        shutil.copy2(path,path+".bak")
    return notes
SEED={"e02pl017":("T: at 4:36 it says “brak wpisu” (no entry) but there IS an entry: “Nic ważnego” (nothing important)  [Jim, 2026-12-05]","Diagnosed (held for the batch, as you asked): this is the rule from 2026-12-02, dates with nothing under them say \u201cBrak wpisu\u201d, in mk_jobs_ep.py. The page break leaves the day \u201c27\u201d alone at the end of a paragraph and \u201cXII Nic wa\u017cnego\u201d starts the next, so the 27th was read as an empty date. Fix: join the split date in the Polish script and add a guard to mk_jobs_ep.py so a lone day number followed by a month line is one date. I will also check every other Brak wpisu / No entry row for the same cause.")}
M={}
for L in ("en","pl"):
    ns=build_model(L); VER=ns["C"]["version"]; man=ns["S"]; job=json.load(open(f"{E.jobs(EPN)}/ep{EPN:02d}_{L}2.json",encoding="utf-8")); J={i["id"]:i for i in job["items"]}
    orig=orig_text(L); pos,ot,ratio,ops,S_,O_=align(man,orig)
    M[L]=dict(ns=ns,VER=VER,man=man,J=J,orig=orig,pos=pos,ot=ot,ratio=ratio)
# PL source for EN rows: via config anchors (EN chunk idx <-> PL chunk idx), interpolated, snapped to PL sentences
def pl_source_for_en(i):
    anchors=M["en"]["ns"]["ANCH_RAW"]; ea=[a for a in anchors]; k=0
    for n,(e,p) in enumerate(ea):
        if e<=i: k=n
    e0,p0=ea[k]; e1,p1=(ea[k+1] if k+1<len(ea) else (len(M["en"]["man"]),len(M["pl"]["man"])))
    if e1<=e0: e1=e0+1
    f0=(i-e0)/(e1-e0); f1=(i+1-e0)/(e1-e0); x0=p0+f0*(p1-p0); x1=p0+f1*(p1-p0)
    P_=M["pl"]; pos=P_["pos"]; ot=P_["ot"]
    def at(x):
        c=min(int(x),len(pos)-2); fr=x-c; return pos[c]+fr*(pos[c+1]-pos[c])
    a=int(round(at(x0))); b=int(round(at(x1)))
    starts=[0]+[j+1 for j,(w,s,e) in enumerate(ot[:-1]) if re.search(r"[.!?…]$|\n\s*\n",P_["orig"][e:e+3].split()[0] if P_["orig"][e:e+3].strip() else ".")]
    snap_a=max([s for s in starts if s<=a] or [0]); snap_b=min([s for s in starts if s>=b] or [len(ot)])
    s_=slice_txt(P_["orig"],ot,snap_a,snap_b)
    return s_ if len(s_)<=320 else s_[:320].rsplit(" ",1)[0]+" …"
today=datetime.date.today().isoformat()
for L in ("en","pl"):
    m=M[L]; ns=m["ns"]; man=m["man"]; J=m["J"]; ot=m["ot"]; pos=m["pos"]; orig=m["orig"]; O=ns["O"]
    state,describe=screen_model(ns); LL=LANGS[L]
    ap=f"{E.audio(EPN)}/ep{EPN:02d}_{L}_asr.json"; ASR=json.load(open(ap,encoding="utf-8")) if os.path.exists(ap) else {}
    fpath=E.flow(EPN,L); notes=carry_notes(fpath)
    rows=[]; chunks=[]
    def hdr(id_,start,end,txt,scr,qa=""):
        n=notes.get(id_,("",""))
        rows.append(f"| `{id_}` | {mmss(start)} |  | {esc(txt)} |  | {esc(scr)} | {qa} | {n[0]} | {n[1]} |")
    hdr("OPEN",0,ns["OP"],"(opener: newsreel clip and its own audio)","",describe(0,ns["OP"])[0])
    hdr("BLACK",ns["OP"],ns["OP"]+ns["BLK"],"(one second of black)","",describe(ns["OP"],ns["OP"]+ns["BLK"])[0])
    hdr("HOLD",ns["OP"]+ns["BLK"],O,"(one second of still portrait before the voice and animation start)","",describe(ns["OP"]+ns["BLK"],O)[0])
    low=0
    for i,c in enumerate(man):
        it=J.get(c["id"],{}); ms=O+c["start"]; me=O+c["end"]
        orig_seg=slice_txt(orig,ot,pos[i],pos[i+1]); ch=changes(c["text"],orig_seg)
        heard=(ASR.get(c["id"]) or it.get("heard_full") or it.get("heard") or ""); partial=not (ASR.get(c["id"]) or it.get("heard_full")); sm=sim(c["text"],heard) if heard else 1.0
        qa=qa_diff(c["text"],heard,L,partial)
        if it.get("why"): qa=(qa+" ").strip()+f" (gate: {'; '.join(it['why'])[:60]})"
        scr,runs=describe(ms,me)
        src_pl=pl_source_for_en(i) if L=="en" else ""
        cell_orig=orig_seg if L=="pl" else orig_seg
        n=notes.get(c["id"]); n=n if (n and (n[0] or n[1])) else SEED.get(c["id"],("",""))
        extra=(f"<br>PL source (approx.): {esc(src_pl)}" if L=="en" and src_pl else "")
        rows.append(f"| `{c['id']}` | {mmss(ms)} | {clip(it)} | {esc(cell_orig)}{extra} | {esc(c['text'])} | {esc('; '.join(ch[:8]))} | {esc(scr)} | {esc(qa)} | {n[0]} | {n[1]} |")
        chunks.append({"id":c["id"],"index":i,"lang":L,"paragraph":it.get("par"),"audio_start":c["start"],"audio_end":c["end"],"master_start":round(ms,2),"master_end":round(me,2),"original":orig_seg,"source_pl_approx":src_pl,"spoken":c["text"],"respellings":ch,"heard":heard,"gate_status":it.get("status"),"gate_why":it.get("why"),"seed":it.get("seed"),"on_screen":runs})
    hdr("CREDITS",ns["CRED0"],ns["TOTAL"],"(credits roll, then fade)","",describe(ns["CRED0"]+0.6,ns["CRED0"]+1.0)[0])
    head=f"""# Episode {EPN}: {LL} flow table (one row per voice chunk)

Generated {today} from the **{m['VER']}** build ({os.path.basename(E.config(EPN))} + {os.path.basename(E.jobs(EPN))}\\ep{EPN:02d}_{L}2.json + the compositor timeline). Video times are in the finished {LL} video. Total {mmss(ns['TOTAL'])}.

## How to flag a row
Write in the **JIM** cell, starting with a code, then a short note. Leave it blank if the row is fine. Anything you write there I will pick up as one batch; I answer in the **CLAUDE** cell (fixed / question / won't fix) and never touch your cell.
- `A:` audio (pronunciation, a pop, a pause, voice quality, level), e.g. `A: pop at start`
- `V:` visual (what is on screen, a photo cue, lipsync, a cut), e.g. `V: photo should appear here`
- `T:` text (translation, an expansion, a missing or wrong word), e.g. `T: should say "nothing important"`
- `S:` sync (audio and picture not aligned, timing)
- Do not type the `|` character inside a note (it is the column separator); use `/` instead.
- `?` anything else / not sure. Add `!!` at the start for urgent. For a problem between two rows, flag the first and say "→ next".

Columns: **ID** (chunk id; the OPEN/BLACK/HOLD/CREDITS rows are the fixed intro and outro), **Start** (m:ss in the video), **Clip** (click to play this chunk's audio on its own), **Original** (Stefan's text in this language's script{'; EN rows also show the matching Polish source line, approximate' if L=='en' else ''}), **Spoken** (exactly what the voice was given), **Respellings** (original → spoken changes), **On screen** (from the compositor timeline; `journal 14L` = notebook position 14, left half), **QA** (blank = the speech check matches; otherwise what the speech check heard).

| ID | Start | Clip | Original | Spoken | Respellings | On screen | QA | JIM | CLAUDE |
|---|---|---|---|---|---|---|---|---|---|
"""
    open(fpath,"w",encoding="utf-8",newline="\n").write(head+"\n".join(rows)+"\n")
    import subprocess as _sp; _sp.run([sys.executable, r"D:\Claude\Projects\Diary\tools\add_source_col.py", str(EPN)], check=False)  # Source column (scan links)
    json.dump({"episode":EPN,"lang":L,"version":m["VER"],"generated":today,"total_seconds":ns["TOTAL"],"opener":ns["OP"],"speech_starts":O,"credits_start":ns["CRED0"],"alignment_ratio_original":round(m["ratio"],3),"chunks":chunks},open(E.chunks(EPN,L),"w",encoding="utf-8",newline="\n"),ensure_ascii=False,indent=1)
    print(L,"rows",len(rows),"chunks",len(chunks),"align ratio",round(m["ratio"],3),"->",fpath)