#!/usr/bin/env python3
"""usage: fill_storyboard_times.py EP   Fills 'Start EN' / 'Start PL' in Storyboards/Episode-NN.md from Final/Episode-NN/subtitles (EN-video.en.srt, PL-video.pl.srt).
A page's start = the first subtitle cue (at/after the previous page's cue) whose text contains the first words of that page's text. '~' = page starts mid-cue."""
import os,re,sys,unicodedata,glob
HM=os.environ["HOME"]; P=HM+"/mnt/Projects--Diary"; sys.path.insert(0,P+"/tools"); import epaths as E; EPN=int(sys.argv[1])
fold=lambda s:re.sub(r"[^a-z0-9 ]","","".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))).strip()
def cues(f):
    out=[]
    for b in open(f,encoding="utf-8").read().strip().split("\n\n"):
        l=b.split("\n"); m=re.match(r"(\d+):(\d+):(\d+),(\d+) -->",l[1]); t=int(m[1])*3600+int(m[2])*60+int(m[3])+int(m[4])/1000
        out.append((t,fold(" ".join(l[2:]))))
    return out
D=glob.glob(f"{E.final(EPN)}/subtitles")[0]
C={"en":cues(glob.glob(f"{D}/*EN-video.en.srt")[0]),"pl":cues(glob.glob(f"{D}/*PL-video.pl.srt")[0])}
path=E.storyboard(EPN); L=open(path,encoding="utf-8").read().split("\n"); out=[]; last={"en":0,"pl":0}; n=0
def mmss(t): return f"{int(t//60)}:{int(t%60):02d}"
for l in L:
    m=re.match(r"^\|\s*\d+\s*\|\s*(\d-\d+)\s*\|",l)
    if m:
        p=m.group(1); c=l.split("|"); cells=[]
        for k,lang,col in (("en","EN",7),("pl","PL",8)):
            txt=fold(open(f"{P}/Text/{lang}/{p}.txt",encoding="utf-8-sig").read())
            words=txt.split(); val=""
            S_=" ".join(x[1] for x in C[k]); offs=[]; o=0
            for t_,ct in C[k]: offs.append(o); o+=len(ct)+1
            import bisect
            for skip in (0,1,2,3,4):
                for nw in (7,5,4):
                    snip=" ".join(words[skip:skip+nw])
                    if len(snip)<10: continue
                    pos0=offs[last[k]] if last[k]<len(offs) else 0
                    q=S_.find(snip,pos0)
                    if q>=0:
                        hit=bisect.bisect_right(offs,q)-1; t,ct=C[k][hit]; val=("" if (q==offs[hit] and skip==0) else "~")+mmss(t); last[k]=hit; break
                if val: break
            c[col]=f" {val} "
        l="|".join(c); n+=1
    out.append(l)
open(path,"w",encoding="utf-8").write("\n".join(out)); print("pages",n)
