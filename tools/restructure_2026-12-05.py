import os,re,sys,glob,csv,shutil,json
P=r"D:\Claude\Projects\Diary"; A=r"D:\Claude\Assets\Diary"; DRY="--go" not in sys.argv
S=P+r"\Episodes\_series"; rows=[]; conflicts=[]
def mv(src,dst):
    if not os.path.exists(src): return
    if os.path.exists(dst): conflicts.append((src,dst)); return
    rows.append((src,dst))
    if not DRY:
        os.makedirs(os.path.dirname(dst),exist_ok=True); os.rename(src,dst)
def mkd(d):
    if not DRY: os.makedirs(d,exist_ok=True)
EPS={}
for d in sorted(glob.glob(P+r"\Episodes\[0-9][0-9]-*")): EPS[int(os.path.basename(d)[:2])]=d
mkd(S)
for n,F in EPS.items():
    NN=f"{n:02d}"; ep=f"ep{NN}"
    for sub in ("text","images","clips","music","audio","work","FINAL"): mkd(F+"\\"+sub)
    # --- Projects side
    mv(f"{P}\\Storyboards\\Episode-{NN}.md",f"{F}\\Episode-{NN}_storyboard.md")
    mv(f"{P}\\episodes\\{NN}.json",f"{F}\\Episode-{NN}_config.json")
    mv(f"{P}\\episodes\\{NN}.photos.json",f"{F}\\Episode-{NN}_photos.json")
    for f in glob.glob(f"{P}\\episodes\\{NN}.json.*")+glob.glob(f"{P}\\episodes\\{NN}_*.json"): mv(f,f"{F}\\work\\config-backups\\{os.path.basename(f)}")
    # FINAL: move contents of Final\Episode-NN into F\FINAL (FINAL dir already created, empty)
    fd=f"{P}\\Final\\Episode-{NN}"
    if os.path.isdir(fd):
        for f in os.listdir(fd): mv(f"{fd}\\{f}",f"{F}\\FINAL\\{f}")
    for f in glob.glob(F+"\\script-*.txt")+glob.glob(F+"\\trial-*.txt")+glob.glob(F+"\\prep-PL-replacements.tsv"): mv(f,f"{F}\\text\\{os.path.basename(f)}")
    for d in ("prep-ref-en","prep-ref-pl"): mv(f"{F}\\{d}",f"{F}\\text\\{d}")
    mv(f"{F}\\archival-images",f"{F}\\images\\archival")
    mv(f"{F}\\render",f"{F}\\work\\render")
    for lg in ("EN","PL"): mv(f"{F}\\audio\\{lg}",f"{F}\\audio\\legacy-{lg}")
    # --- Assets side
    for f in glob.glob(f"{A}\\lab\\out\\{ep}_*"): mv(f,f"{F}\\audio\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\jobs\\{ep}_*"): mv(f,f"{F}\\audio\\jobs\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\refs\\{ep}_*"): mv(f,f"{F}\\audio\\refs\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\tone_out\\{ep}_*"): mv(f,f"{F}\\audio\\mp3\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\video\\{ep}_*"): mv(f,f"{F}\\work\\video\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\{ep}_*.log")+glob.glob(f"{A}\\lab\\ditto_ep{n}_*.log")+glob.glob(f"{A}\\lab\\ditto_{ep}_*.log"): mv(f,f"{F}\\work\\logs\\{os.path.basename(f)}")
    for f in glob.glob(f"{A}\\lab\\video\\opener\\{ep}_opener_*"): mv(f,f"{F}\\clips\\{os.path.basename(f)}")
# compose dirs (outdir of configs)
mv(A+r"\lab\video\ep2",EPS[2]+r"\work\compose")
mv(A+r"\lab\video\ep1_cut",EPS[1]+r"\work\compose")
mv(A+r"\lab\video\ep1_repro",EPS[1]+r"\work\compose-repro")
mv(A+r"\video\ep01",EPS[1]+r"\work\video-legacy-p1")
# series-level
mv(P+r"\Storyboards\00-Series-Overview.md",S+r"\00-Series-Overview.md")
for f in glob.glob(P+r"\Storyboards\_backup-*"): mv(f,S+"\\storyboards"+os.path.basename(f))
for f in glob.glob(P+r"\episodes\partition*.json")+glob.glob(P+r"\episodes\prep-*"): mv(f,S+"\\"+os.path.basename(f))
mv(P+r"\Final\_superseded",S+r"\_superseded-finals")
for f in glob.glob(P+r"\Episodes\_backup-*"): mv(f,S+"\\"+os.path.basename(f))
with open(S+r"\RESTRUCTURE-MAP-2026-12-05.csv" if not DRY else r"D:\Claude\_home\restructure-map-dry.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["old","new"]); w.writerows(rows)
print("moves",len(rows),"conflicts",len(conflicts),"DRY" if DRY else "EXECUTED")
for c in conflicts[:20]: print("CONFLICT",c)