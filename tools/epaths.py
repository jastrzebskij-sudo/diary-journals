"""Single source of path truth for per-episode material (restructure 2026-12-05).
Episodes/NN-Title/{Episode-NN_storyboard.md, Episode-NN_config.json, Episode-NN_photos.json, Episode-NN_{EN,PL}_chunks.json, Episode-NN_{EN,PL}_flow.md, Episode-NN_retro.md,
  text/, images/, clips/, music/, audio/{jobs,refs,mp3}, work/{video,compose,logs,config-backups}, FINAL/}
Works on Windows (D:/Claude/...) and on the Linux mount ($HOME/mnt/...)."""
import os,glob,re
if os.name=="nt": P="D:/Claude/Projects/Diary"; A="D:/Claude/Assets/Diary"
else: _H=os.environ["HOME"]; P=_H+"/mnt/Projects--Diary"; A=_H+"/mnt/Assets--Diary"
def num(x):
    m=re.search(r"ep0*(\d+)",str(x)); return int(m.group(1)) if m else int(x)
def epdir(x): return glob.glob(f"{P}/Episodes/{num(x):02d}-*")[0].replace("\\","/")
def _s(x,s): return epdir(x)+"/"+s
def text(x): return _s(x,"text")
def audio(x): return _s(x,"audio")
def jobs(x): return _s(x,"audio/jobs")
def refs(x): return _s(x,"audio/refs")
def mp3(x): return _s(x,"audio/mp3")
def work(x): return _s(x,"work")
def video(x): return _s(x,"work/video")
def compose(x): return _s(x,"work/compose")
def logs(x): return _s(x,"work/logs")
def final(x): return _s(x,"FINAL")
def clips(x): return _s(x,"clips")
def images(x): return _s(x,"images")
def config(x): return _s(x,f"Episode-{num(x):02d}_config.json")
def photos(x): return _s(x,f"Episode-{num(x):02d}_photos.json")
def storyboard(x): return _s(x,f"Episode-{num(x):02d}_storyboard.md")
def chunks(x,lang): return _s(x,f"Episode-{num(x):02d}_{lang.upper()}_chunks.json")
def flow(x,lang): return _s(x,f"Episode-{num(x):02d}_{lang.upper()}_flow.md")
def retro(x): return _s(x,f"Episode-{num(x):02d}_retro.md")
SERIES=P+"/Episodes/_series"
def partition(): return SERIES+"/partition.json"
def res(p):
    """config-relative path: 'Episodes/...' is relative to the project, anything else to the assets root"""
    q=p.replace("\\","/"); return (P+"/"+q) if q.startswith("Episodes/") else (A+"/"+q)