#!/usr/bin/env python3
"""Preflight for 'Let's build Episode N'. usage: preflight_episode.py N  (exit 1 if any BLOCKER).
Prints BLOCKER / WARN / OK lines. A BLOCKER needs Jim or a fix before the autonomous run."""
import os,re,sys,json,glob
N=int(sys.argv[1]); P=os.environ["HOME"]+"/mnt/Projects--Diary"; A=os.environ["HOME"]+"/mnt/Assets--Diary"; sys.path.insert(0,P+"/tools"); import epaths as E
B=[];W=[];O=[]
def ok(m): O.append(m)
def blk(m): B.append(m)
def warn(m): W.append(m)
part=json.load(open(E.partition(),encoding="utf-8")); r=next((x for x in part if x["ep"]==N),None)
if not r: blk(f"Ep{N} not in episodes/partition.json"); r={}
else: ok(f"scope: {r['first_page']}..{r['last_page']} EN {r['en_words']}w / PL {r['pl_words']}w; title '{r['title_en']}'" + ("  [WORKING TITLE: confirm]" if "working" in r["title_en"] else ""))
if "working" in r.get("title_en",""): warn("title is a working title (confirm with Jim)")
F=glob.glob(f"{P}/Episodes/{N:02d}-*")
if not F: blk("no Episodes folder"); F=[""]
d=F[0]
for fn in ("script-EN.txt","script-PL.txt","script-PL-tts-reflowed.txt","prep-PL-replacements.tsv"):
    (ok if os.path.exists(f"{d}/text/{fn}") else (warn if fn.endswith("tsv") else blk))(f"{fn} {'present' if os.path.exists(f'{d}/text/{fn}') else 'MISSING'}")
# previous episode scope sanity: starts where previous ended
prev=next((x for x in part if x["ep"]==N-1),None)
if prev and prev.get("last_page") and r.get("first_page"):
    ok(f"previous Ep{N-1} ends {prev['last_page']}, this starts {r['first_page']}")
# flags: bullets in this episode's section lacking an A:
fl=open(P+"/Episodes/_series/prep-PL-flags-ep2-4.md",encoding="utf-8").read().split("\n")
sec=None;un=[]
for l in fl:
    m=re.match(r"## Episode (\d+)",l)
    if m: sec=int(m.group(1)); continue
    if l.startswith("## "): sec=None
    if sec==N and l.startswith("- ") and not re.search(r"\bA:",l): un.append(l[:90])
    if sec is None and l.startswith("- ") and "Global" not in l: pass
(blk if un else ok)(f"flags: {len(un)} unanswered" + ("".join("\n      "+u for u in un)))
if N>=6: warn("no flag review exists yet for Ep>=6 (prep-PL-flags covers Ep2-5): generate it first")
# replacements unmatched?
rep=f"{E.jobs(N)}/ep{N:02d}_build_report.json"
if os.path.exists(rep):
    R=json.load(open(rep,encoding="utf-8-sig")); 
    for L in ("en","pl"):
        if R[L].get("digits_left"): blk(f"{L}: digits left in spoken text {R[L]['digits_left']}")
    um=R.get("pl_replacements",{}).get("unmatched",[])
    (warn if um else ok)(f"PL replacements unmatched: {len(um)} {um[:3]}")
else: warn("jobs not generated yet: run mk_jobs_ep.py N (Windows python)")
# production inputs
cfg=E.config(N)
(ok if os.path.exists(cfg) else warn)(f"episodes/{N:02d}.json {'exists' if os.path.exists(cfg) else 'missing (config generator must create)'}")
if not os.path.isdir(d+"/images/archival"): warn("no archival-images for this episode (card-less episode or still to source)")
sb=E.storyboard(N); (ok if os.path.exists(sb) else warn)("storyboard "+("present" if os.path.exists(sb) else "missing"))
if N>1:
    pf=E.final(N-1); (ok if bool(os.path.isdir(pf) and os.listdir(pf)) else warn)(f"previous episode packaged: {bool(os.path.isdir(pf) and os.listdir(pf))}")
for m in O: print("OK     ",m)
for m in W: print("WARN   ",m)
for m in B: print("BLOCKER",m)
print(f"\n{'NOT READY' if B else 'READY'}: {len(B)} blockers, {len(W)} warnings"); sys.exit(1 if B else 0)
