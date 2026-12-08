#!/usr/bin/env python
"""Diary production status collector (stdlib only). Writes status/status.json every 20 s.
Run: D:\\AI\\envs\\ditto\\Scripts\\python.exe -X utf8 collect_status.py [--once]
Read-only on Episodes\\ and Assets; writes only status\\status.json, status\\events.jsonl, tools\\status\\*."""
import os, sys, re, json, time, math, glob, subprocess, shutil, ctypes, traceback
from datetime import datetime

ROOT = "D:/Claude/Projects/Diary"
EPS = ROOT + "/Episodes"
SDIR = ROOT + "/status"
TDIR = ROOT + "/tools/status"
STATUS = SDIR + "/status.json"
EVENTS = SDIR + "/events.jsonl"
PIDFILE = TDIR + "/collector.pid"
STATEF = TDIR + "/collector_state.json"
LOGF = TDIR + "/collector.log"
INTERVAL = 20
STALL_S = 15 * 60
ERR_WINDOW_S = 30 * 60
HOME_DIR = "D:/Claude/_home"
LANGS = ("en", "pl")
STAGES = ("voice", "master", "lipsync", "compose", "final")

# ---------------------------------------------------------------- helpers
def now(): return time.time()
def iso(t): return datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")
def hms(s):
    s = int(max(0, s)); return f"{s//3600}:{s%3600//60:02d}:{s%60:02d}" if s >= 3600 else f"{s//60}:{s%60:02d}"
def log(msg):
    try:
        with open(LOGF, "a", encoding="utf-8") as f: f.write(f"{iso(now())} {msg}\n")
        if os.path.getsize(LOGF) > 500000:
            os.replace(LOGF, LOGF + ".old")
    except Exception: pass
def mtime(p):
    try: return os.stat(p).st_mtime
    except OSError: return None
def size(p):
    try: return os.stat(p).st_size
    except OSError: return -1
def scan(d):
    try: return list(os.scandir(d))
    except OSError: return []
def read_tail(p, n=6000):
    try:
        with open(p, "rb") as f:
            f.seek(0, 2); sz = f.tell(); f.seek(max(0, sz - n))
            s = f.read().decode("utf-8", "replace")
            return s.replace("\x00", "") if "\x00" in s else s   # PowerShell *> logs are UTF-16
    except OSError: return ""
def tail_lines(p, n=40, nbytes=12000):
    txt = read_tail(p, nbytes).replace("\r\n", "\n")
    out = []
    for ln in txt.split("\n"):
        if "\r" in ln:
            parts = [x for x in ln.split("\r") if x.strip()]
            ln = parts[-1] if parts else ""     # tqdm: keep last refresh
        ln = ln.rstrip()
        if ln: out.append(ln)
    return out[-n:]
_jcache = {}
def load_json(p):
    """cached JSON load, tolerant of partial writes (keeps previous good value)"""
    try: st = os.stat(p)
    except OSError: return None
    key = (st.st_mtime, st.st_size); c = _jcache.get(p)
    if c and c[0] == key: return c[1]
    try:
        with open(p, "r", encoding="utf-8-sig") as f: v = json.load(f)
        _jcache[p] = (key, v); return v
    except Exception:
        return c[1] if c else None

def append_event(level, source, msg, ts=None):
    ts = ts or now()
    line = json.dumps({"ts": iso(ts), "epoch": int(ts), "level": level, "source": source, "msg": msg}, ensure_ascii=False) + "\n"
    try:
        with open(EVENTS, "ab") as f: f.write(line.encode("utf-8"))
    except Exception as e: log(f"event write failed {e}")

def read_events(n=40):
    txt = read_tail(EVENTS, 80000)
    ev = []
    for ln in txt.split("\n")[1 if len(txt) >= 80000 else 0:]:
        ln = ln.strip().lstrip("\ufeff")
        if not ln: continue
        try:
            o = json.loads(ln)
            if isinstance(o, dict): ev.append(o)
        except Exception: pass
    return ev

def ev_epoch(o):
    if isinstance(o.get("epoch"), (int, float)): return float(o["epoch"])
    try: return datetime.fromisoformat(str(o.get("ts"))).timestamp()
    except Exception: return None

def pid_alive(pid):
    try:
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))   # QUERY_LIMITED_INFORMATION
        if not h: return False
        code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h); return code.value == 259
    except Exception: return False

class _FT(ctypes.Structure): _fields_ = [("lo", ctypes.c_ulong), ("hi", ctypes.c_ulong)]
class _IOC(ctypes.Structure): _fields_ = [(n, ctypes.c_ulonglong) for n in ("ro", "wo", "oo", "rb", "wb", "ob")]
def proc_counters(pid):
    """cumulative CPU seconds and I/O bytes of a process (stdlib ctypes); None if unreadable"""
    try:
        k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return None
        c, e, kt, ut = _FT(), _FT(), _FT(), _FT(); io = _IOC()
        ok = k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut))
        ok2 = k.GetProcessIoCounters(h, ctypes.byref(io)); k.CloseHandle(h)
        if not ok: return None
        return {"cpu": (((kt.hi << 32) | kt.lo) + ((ut.hi << 32) | ut.lo)) / 1e7, "io": (io.rb + io.wb + io.ro + io.wo) if ok2 else 0}
    except Exception: return None
_live = {}
def update_liveness(j, t):
    """seconds since this job's processes last used CPU or did I/O (all processes sharing its command line)"""
    cpu = io = 0.0; got = False
    for pid in j.get("pids", [j["pid"]]):
        c = proc_counters(pid)
        if c: cpu += c["cpu"]; io += c["io"]; got = True
    if not got: return
    key = j["sig"]; p = _live.get(key)
    if p is None or cpu - p["cpu"] > 0.5 or io - p["io"] > 4096: _live[key] = {"cpu": cpu, "io": io, "chg": t}
    else: _live[key].update(cpu=max(cpu, p["cpu"]), io=max(io, p["io"]))
    j["live_age_s"] = int(t - _live[key]["chg"])
def home_log_mtime():
    best = None
    for e in scan(HOME_DIR):
        try:
            if e.is_file() and e.name.lower().endswith((".log", ".out", ".err")):
                m = e.stat().st_mtime
                if best is None or m > best: best = m
        except OSError: pass
    return best

def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f: f.write(text)
    for i in range(8):
        try: os.replace(tmp, path); return
        except PermissionError: time.sleep(0.1)
    os.replace(tmp, path)

# ---------------------------------------------------------------- processes
NOWIN = 0x08000000
PS_Q = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe' or Name='pythonw.exe' or Name='ffmpeg.exe' or Name='powershell.exe' or Name='pwsh.exe'\" | "
        "ForEach-Object { '{0}|{1}|{2}|{3}' -f $_.ProcessId,$_.Name,[int64]([DateTimeOffset]$_.CreationDate).ToUnixTimeSeconds(),($_.CommandLine -replace '\\s+',' ') }")
_proc_cache = {"pids": None, "procs": []}
def watched_pids():
    try:
        out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=20, creationflags=NOWIN).stdout
    except Exception: return None
    s = set()
    for ln in out.splitlines():
        p = ln.strip('"').split('","')
        if len(p) > 1 and p[0].lower() in ("python.exe", "pythonw.exe", "ffmpeg.exe", "powershell.exe", "pwsh.exe"):
            s.add(p[1])
    return frozenset(s)
def list_procs():
    """process list with command lines; the (slow) CIM query only runs when the set of candidate PIDs changed"""
    pids = watched_pids()
    if pids is not None and pids == _proc_cache["pids"]: return _proc_cache["procs"]
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_Q], capture_output=True, timeout=40, creationflags=NOWIN).stdout.decode("utf-8", "replace")
    except Exception as e:
        log(f"proc query failed {e}"); return _proc_cache["procs"]
    procs = []
    for ln in out.splitlines():
        p = ln.strip().split("|", 3)
        if len(p) == 4 and p[0].isdigit():
            procs.append({"pid": int(p[0]), "name": p[1], "start": int(p[2]) if p[2].lstrip("-").isdigit() else 0, "cmd": p[3]})
    _proc_cache["pids"] = pids; _proc_cache["procs"] = procs
    return procs

CLASSES = [  # (type, label, regex on command line)
    ("tts", "TTS", r"tts_jobs2\.py|drive2\.py"),
    ("qa", "QA check", r"check_jobs2\.py"),
    ("asr", "ASR check", r"asr_chunks_ep\.py|c_asr_check\.py|c_brokkr_asr\.py"),
    ("concat", "Paced concat (master)", r"concat_paced\.py"),
    ("lipsync-plan", "Lipsync plan", r"ditto_plan2\.py"),
    ("lipsync", "Lipsync (Ditto)", r"ditto_run2\.py"),
    ("compose", "Compose", r"build_episode\.py|run_ep_video\.ps1"),
    ("verify", "Voice verify/trim", r"verify_loop\.py|trim_edges\.py|fixok_(?:any|ep)\.py|cut_yes\.py"),
    ("flow", "Flow/page build", r"mk_flow_ep|mk_flow_text_ep|add_source_col|mk_pages_ep|clear_flow_notes|remap_pages"),
    ("batch", "Batch script", r"[\\/]run_[\w.-]+\.ps1"),
    ("other", "Other pipeline script", r"Claude[\\/]+(?:Projects[\\/]+Diary[\\/]+(?:tools|Episodes)|Assets[\\/]+Diary[\\/]+lab|_home)[\\/]"),
    ("ffmpeg", "ffmpeg", r""),
]
def classify(procs, recent_jobfiles):
    jobs = []
    me = os.getpid()
    for p in procs:
        cmd = p["cmd"]
        if p["pid"] == me or "collect_status" in cmd or "Get-CimInstance" in cmd: continue
        for typ, label, rx in CLASSES:
            if typ == "ffmpeg":
                if p["name"].lower() != "ffmpeg.exe": continue
            elif not re.search(rx, cmd, re.I): continue
            if p["name"].lower() in ("powershell.exe", "pwsh.exe") and typ not in ("compose", "batch"): continue
            if typ == "other" and re.search(r"tools[\\/]+status[\\/]", cmd, re.I): continue   # shells that merely mention a script
            if p["name"].lower() == "ffmpeg.exe" and typ != "ffmpeg": continue
            ep = lang = None; extra = ""; ks = []
            m = re.search(r"ditto_(?:run|plan)2\.py\s+(\d+)\s+(\S+)\s+(en|pl)\b\s*(.*)$", cmd, re.I)
            if m:
                ep, lang = int(m.group(1)), m.group(3).lower(); extra = "ver " + m.group(2)
                ks = [int(x) for x in re.findall(r"\b\d+\b", m.group(4))]
                if typ == "lipsync-plan": ks = []
                if ks: extra += " seg " + ",".join(map(str, ks))
            else:
                m = re.search(r"ep0*(\d+)_(en|pl)", cmd, re.I)
                if m: ep, lang = int(m.group(1)), m.group(2).lower()
                else:
                    m2 = re.search(r"(?:-ep\w*|--ep\w*|build_episode\.py|run_ep_video\.ps1|asr_chunks_ep\.py|c_asr_check\.py)\s*[= ]?\s*0*(\d+)\b", cmd, re.I)
                    if m2: ep = int(m2.group(1))
                    m3 = re.search(r"(?:-lang\w*|--lang\w*)\s*[= ]?\s*(en|pl)\b|\s(en|pl)\b", cmd, re.I)
                    if m3: lang = (m3.group(1) or m3.group(2)).lower()
                if typ == "tts" and ep is None and recent_jobfiles:
                    ep, lang = recent_jobfiles[0]; extra = "(inferred from newest job file)"
            if typ == "batch":
                m4 = re.search(r"([\w.-]+\.ps1)", cmd); extra = m4.group(1) if m4 else ""
            sig = (typ, re.sub(r'^"[^"]*"\s*|^\S+\s*', "", cmd))     # venv launcher + its child share the same args: count once
            dup = next((x for x in jobs if x.get("sig") == sig), None)
            if dup: dup["pids"].append(p["pid"]); break
            jobs.append({"pids": [p["pid"]], "sig": sig, "type": typ, "label": label, "pid": p["pid"], "ep": ep, "lang": lang, "detail": extra, "ks": ks,
                         "start_epoch": p["start"], "runtime_s": int(max(0, now() - p["start"])) if p["start"] else None,
                         "cmd": cmd[:220]})
            break
    return jobs

# ---------------------------------------------------------------- episodes
def ep_list():
    out = []
    for e in scan(EPS):
        m = re.match(r"^(\d\d)-(.+)$", e.name)
        if m and e.is_dir(): out.append((int(m.group(1)), m.group(2).replace("-", " "), e.path.replace("\\", "/")))
    return sorted(out)

def stage(state, done=None, total=None, detail="", mt=None, implied=False):
    return {"state": state, "done": done, "total": total, "detail": detail, "mtime": mt, "implied": implied}

def latest_version(names, rx):
    best = None
    for nme in names:
        m = re.match(rx, nme)
        if m:
            k = int(m.group(1))
            if best is None or k > best: best = k
    return best

def ditto_log_for(d, n, lang, since=None):
    """newest Ditto stdout log for this language written during the running job (episode log dir or _home)"""
    best = None
    for e in scan(d + "/work/logs") + scan(HOME_DIR):
        if re.search(rf"ditto.*{lang}", e.name, re.I) and e.name.lower().endswith((".log", ".out", ".err")):
            try: m = e.stat().st_mtime
            except OSError: continue
            if since and m < since - 60: continue
            if best is None or m > best[0]: best = (m, e.path)
    return best[1] if best else None

def lipsync_progress(logp, seg_dur, ks, firstmissing):
    """best effort: parse tqdm writer lines at the log tail"""
    if not logp: return None
    txt = read_tail(logp, 8000)
    m = re.findall(r"writer:\s*(\d+)it\s*\[([\d:]+),\s*([\d.]+)it/s\]", txt.replace("\r", "\n"))
    if not m:
        m2 = re.findall(r"dit:\s*(\d+)it\s*\[([\d:]+),\s*([\d.]+)s/it\]", txt.replace("\r", "\n"))
        if not m2: return None
        return {"seg": ks[0] if ks else firstmissing, "steps": int(m2[-1][0]), "elapsed": m2[-1][1], "s_per_it": float(m2[-1][2]), "pct": None, "rate": None}
    it, el, rate = int(m[-1][0]), m[-1][1], float(m[-1][2])
    seg = ks[0] if ks else firstmissing
    dur = seg_dur.get(seg)
    if not dur: return {"seg": seg, "frames": it, "pct": None, "rate": rate}
    tot = dur * 25.0
    return {"seg": seg, "frames": it, "frames_total": int(tot), "pct": min(99.0, 100.0 * it / tot), "rate": rate,
            "eta_s": int(max(0, (tot - it) / rate)) if rate > 0 else None}

def episode_status(n, title, d, jobs, tnow):
    A, J, V, C, L, F = (d + "/audio", d + "/audio/jobs", d + "/work/video", d + "/work/compose", d + "/work/logs", d + "/FINAL")
    audio_names = [e.name for e in scan(A) if e.is_file()]
    vid = scan(V); vid_names = [e.name for e in vid]
    comp = {e.name: e for e in scan(C) if e.is_file()}
    final_files = [e for e in scan(F) if e.is_file() and e.name.lower().endswith(".mp4")]
    res = {"n": n, "title": title, "config": os.path.isfile(f"{d}/Episode-{n:02d}_config.json"), "langs": {}, "activity": None, "progress": {}}
    acts = []
    for e in (scan(J) + scan(L)):
        if e.is_file() and not e.name.endswith((".bak", ".tmp")) and ".bak" not in e.name: acts.append(e.stat().st_mtime)
    acts += [c.stat().st_mtime for c in comp.values()]
    for lang in LANGS:
        L_ = lang.upper()
        myjobs = [j for j in jobs if j["ep"] == n and (j["lang"] in (lang, None))]
        run = lambda *types: [j for j in myjobs if j["type"] in types]
        st = {}
        # ---- voice
        jf = None
        for cand in (f"ep{n:02d}_{lang}2.json", f"ep{n:02d}_{lang}.json"):
            if os.path.isfile(f"{J}/{cand}"): jf = f"{J}/{cand}"; break
        jmt = mtime(jf) if jf else None
        if jf:
            js = load_json(jf); items = (js or {}).get("items", []) if isinstance(js, dict) else []
            tot = len(items); ok = sum(1 for i in items if isinstance(i, dict) and i.get("status") == "ok")
            fail = sum(1 for i in items if isinstance(i, dict) and i.get("status") == "fail")
            det = f"{ok}/{tot} chunks" + (f", {fail} fail" if fail else "")
            if tot == 0 and js is None: st["voice"] = stage("todo", detail="job file unreadable", mt=jmt)
            elif run("tts", "qa"): st["voice"] = stage("running", ok, tot, det, jmt)
            elif tot and ok == tot: st["voice"] = stage("done", ok, tot, det, jmt)
            elif ok == 0 and fail == 0: st["voice"] = stage("todo", ok, tot, det, jmt)
            else: st["voice"] = stage("stale", ok, tot, det, jmt)
        else: st["voice"] = stage("running" if run("tts", "qa") else "todo", detail="no job file")
        # ---- master (plain numeric versions only; letter suffixes like v8t are test builds)
        mk = latest_version(audio_names, rf"ep{n:02d}_{lang}_v(\d+)_48k\.wav$")
        mwav = f"{A}/ep{n:02d}_{lang}_v{mk}_48k.wav" if mk is not None else None
        mman = f"{A}/ep{n:02d}_{lang}_v{mk}_manifest.json" if mk is not None else None
        mmt = mtime(mwav) if mwav else None
        manifest_end = None
        if mman:
            mj = load_json(mman)
            if isinstance(mj, list) and mj: manifest_end = (mj[-1] or {}).get("end")
        if mk is not None:
            if run("concat"): st["master"] = stage("running", detail=f"v{mk}", mt=mmt)
            else: st["master"] = stage("done", detail=f"v{mk}" + (f" {hms(manifest_end)}" if manifest_end else ""), mt=mmt)
        else: st["master"] = stage("running" if run("concat") else "todo")
        # ---- lipsync
        segdirs = {}
        for e in vid:
            m = re.match(rf"ep{n:02d}_{lang}_v(\d+)_C_segs$", e.name)
            if m and e.is_dir(): segdirs[int(m.group(1))] = e.path.replace("\\", "/")
        joined = {}
        for nme in vid_names:
            m = re.match(rf"ep{n:02d}_{lang}_v(\d+)_ditto_C\.mp4$", nme)
            if m: joined[int(m.group(1))] = f"{V}/{nme}"
        lk = max(list(segdirs) + list(joined), default=None)
        lipprog = None
        if lk is None:
            st["lipsync"] = stage("running" if run("lipsync", "lipsync-plan") else "todo")
        else:
            sd = segdirs.get(lk); total = done = None; seg_dur = {}; firstmissing = 0
            if sd:
                plan = load_json(sd + "/plan.json"); segs = (plan or {}).get("segs", []) if isinstance(plan, dict) else []
                total = len(segs) or None
                dn = 0; firstmissing = None
                for s in segs:
                    k = s.get("k"); seg_dur[k] = s.get("dur") or ((s.get("end") or 0) - (s.get("start") or 0))
                    if size(f"{sd}/seg{k}.mp4") > 100000: dn += 1
                    elif firstmissing is None: firstmissing = k
                done = dn
                for e in scan(sd): acts.append(e.stat().st_mtime)
            jmt2 = mtime(joined[lk]) if lk in joined else None
            det = f"v{lk} " + (f"{done}/{total} segs" if total else "joined" if lk in joined else "plan missing")
            r = run("lipsync", "lipsync-plan")
            if r:
                lp = lipsync_progress(ditto_log_for(d, n, lang, r[0]["start_epoch"]), seg_dur, r[0]["ks"], firstmissing)
                lipprog = lp
                st["lipsync"] = stage("running", done, total, det + (f" (seg {lp['seg']} {lp['pct']:.0f}%)" if lp and lp.get("pct") is not None else f" (seg {lp['seg']} step {lp['steps']}, {lp['s_per_it']:.0f} s/step)" if lp and lp.get("steps") else ""), jmt2)
                st["lipsync"]["live"] = lp
            elif lk in joined or (total and done == total): st["lipsync"] = stage("done", done, total, det, jmt2)
            elif done: st["lipsync"] = stage("stale", done, total, det, jmt2)
            else: st["lipsync"] = stage("todo", done, total, det, jmt2)
            if mk is not None and lk < mk and st["lipsync"]["state"] == "done" and not run("lipsync"):
                st["lipsync"]["detail"] += f" (master is v{mk})"; st["lipsync"]["state"] = "stale"
        # ---- compose
        cand = comp.get(f"ep{n:02d}_{lang}_candidate.mp4")
        cmt = cand.stat().st_mtime if cand else None
        chunks = []
        for nme, e in comp.items():
            m = re.match(rf"seg_{lang}_(\d+)\.mp4$", nme)
            if m: chunks.append((int(m.group(1)), e))
        clog = f"{L}/ep{n:02d}_video_{lang}.log"
        total_s = None; ctotal = None
        txt = read_tail(clog, 20000) if os.path.isfile(clog) else ""
        mt_ = re.findall(r"\btotal\s+([\d.]+)", txt)
        if mt_: total_s = float(mt_[-1])
        elif manifest_end: total_s = manifest_end + 45
        if total_s: ctotal = math.ceil(total_s / 100.0)
        crun = run("compose")
        if crun:
            t0 = min((j["start_epoch"] for j in crun), default=0)
            fresh = sum(1 for k, e in chunks if e.stat().st_mtime >= t0 - 2)
            st["compose"] = stage("running", fresh, ctotal, f"{fresh}/{ctotal or '?'} chunks", cmt)
        elif cand:
            ljm = mtime(joined[lk]) if (lk is not None and lk in joined) else None
            if ljm and cmt < ljm - 60: st["compose"] = stage("stale", len(chunks), ctotal, "candidate older than lipsync join", cmt)
            else: st["compose"] = stage("done", len(chunks), len(chunks), f"{len(chunks)} chunks + candidate", cmt)
        elif chunks: st["compose"] = stage("stale", len(chunks), ctotal, f"{len(chunks)}/{ctotal or '?'} chunks, no candidate", max(e.stat().st_mtime for k, e in chunks))
        else: st["compose"] = stage("todo", 0, ctotal)
        # ---- final
        ff = [e for e in final_files if re.match(rf"Episode-{n:02d}_{L_}_", e.name)]
        if ff:
            e = max(ff, key=lambda x: x.stat().st_mtime); fmt = e.stat().st_mtime
            if cmt and cmt > fmt + 60 and cand.stat().st_size != e.stat().st_size: st["final"] = stage("stale", detail="candidate newer than FINAL", mt=fmt)
            else: st["final"] = stage("done", detail=e.name, mt=fmt)
            st["final"]["file"] = e.name; acts.append(fmt)
        else: st["final"] = stage("todo")
        # implied: a released episode means earlier stages happened (their files may live elsewhere / were cleaned)
        if st["final"]["state"] == "done":
            for s in ("voice", "master", "lipsync", "compose"):
                if st[s]["state"] in ("todo", "stale"): st[s]["state"] = "done"; st[s]["implied"] = True
        res["langs"][lang] = st
        if lipprog: res["progress"]["lipsync_" + lang] = lipprog
    res["started"] = any(s["state"] != "todo" for l in res["langs"].values() for s in l.values())
    res["activity"] = max(acts) if acts else None
    return res

# ---------------------------------------------------------------- misc info
def gpu_info():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=15, creationflags=NOWIN).stdout.strip().splitlines()[0]
        p = [x.strip() for x in out.split(",")]
        return {"name": p[0], "util_pct": float(p[1]), "mem_used_mb": float(p[2]), "mem_total_mb": float(p[3]), "temp_c": float(p[4])}
    except Exception as e: return {"error": str(e)[:100]}

def disk_info():
    try:
        u = shutil.disk_usage("D:/"); return {"drive": "D:", "free_gb": round(u.free / 1e9, 1), "total_gb": round(u.total / 1e9, 1)}
    except Exception as e: return {"error": str(e)[:100]}

def all_logs(eps):
    out = []
    for n, t, d in eps:
        for e in scan(d + "/work/logs"):
            if e.is_file() and e.name.endswith(".log"):
                try: out.append((e.stat().st_mtime, e.path.replace("\\", "/"), n))
                except OSError: pass
    return sorted(out, reverse=True)

def recent_job_files(eps):
    out = []
    for n, t, d in eps:
        for e in scan(d + "/audio/jobs"):
            m = re.match(r"ep0*(\d+)_(en|pl)2?\.json$", e.name)
            if m and now() - e.stat().st_mtime < 180: out.append((e.stat().st_mtime, (int(m.group(1)), m.group(2))))
    return [x[1] for x in sorted(out, reverse=True)]

COMPLETE = {"tts": r"\bDONE\b|ROUND \d+ ok", "lipsync": r"ALLDONE|PROC EXIT", "compose": r"MUX DONE|ALL ?DONE"}

# ---------------------------------------------------------------- main cycle
def load_state():
    try:
        with open(STATEF, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return None
def save_state(s):
    try: atomic_write(STATEF, json.dumps(s))
    except Exception as e: log(f"state save failed {e}")

def cycle(prev):
    t = now(); eps = ep_list(); logs = all_logs(eps)
    procs = list_procs()
    jobs = classify(procs, recent_job_files(eps))
    episodes = [episode_status(n, ti, d, jobs, t) for n, ti, d in eps]
    have = {e["n"] for e in episodes}
    for n in range(1, 20):
        if n not in have: episodes.append({"n": n, "title": "(no folder)", "config": False, "langs": {l: {s: stage("todo") for s in STAGES} for l in LANGS}, "activity": None, "started": False, "progress": {}})
    episodes.sort(key=lambda e: e["n"])
    import glob as _g, json as _j
    for e in episodes:
        try:
            fs = _g.glob(EPS + "/*/Episode-%02d_prereqs.json" % e["n"])
            if fs:
                d = _j.load(open(fs[0], encoding="utf-8"))
                op = [x for x in d["items"] if x["state"] == "open"]
                e["prereq"] = {"ready": d["ready_for_voice"], "ready_video": d["ready_for_video"], "open_voice": d["open_voice"], "open_questions": d["open_questions"],
                               "open": len(op), "total": len(d["items"]), "next": op[0]["label"] if op else ""}
        except Exception:
            pass
    events = read_events(400)
    first = prev is None
    state = prev or {"jobs": {}, "stages": {}, "health": None, "fail": []}
    cur = {}
    for j in jobs:
        j["key"] = f"{j['type']}:{j['pid']}:{j['start_epoch']}"
        j["name"] = f"{j['label']} ep{j['ep'] if j['ep'] is not None else '?'}{(' ' + j['lang'].upper()) if j['lang'] else ''}"
        cur[j["key"]] = {"type": j["type"], "name": j["name"], "start": j["start_epoch"], "ep": j["ep"], "lang": j["lang"], "detail": j["detail"]}
        if j["key"] not in state["jobs"] and not first and j["type"] != "ffmpeg":
            append_event("info", "collector", f"started: {j['name']} {j['detail']}".strip())
    for k, o in state["jobs"].items():
        if k not in cur and o["type"] != "ffmpeg":
            dur = t - o["start"] if o.get("start") else 0
            lvl, extra = "info", ""
            rx = COMPLETE.get(o["type"])
            if rx and o.get("ep") is not None and o.get("lang"):
                lg = [x for x in logs if x[2] == o["ep"] and (o["lang"] in os.path.basename(x[1]).lower())]
                lg = [x for x in lg if x[0] >= o["start"]]      # only logs written during the job
                if lg and not any(re.search(rx, read_tail(x[1], 3000)) for x in lg[:3]):
                    lvl, extra = "warn", " - exited without completion marker (possible failure)"
                    state["fail"].append({"t": t, "name": o["name"]})
            append_event(lvl, "collector", f"finished: {o['name']} after {hms(dur)}{extra}")
    state["jobs"] = cur
    state["fail"] = [f for f in state.get("fail", []) if t - f["t"] < ERR_WINDOW_S]
    for e in episodes:
        for lang, sts in e["langs"].items():
            for s, v in sts.items():
                key = f"{e['n']}:{lang}:{s}"; old = state["stages"].get(key)
                if v["state"] == "done" and old and old != "done" and not first:
                    append_event("info", "collector", f"Ep{e['n']} {lang.upper()} {s} complete ({v.get('detail') or ''})".strip())
                state["stages"][key] = v["state"]
    pjobs = [j for j in jobs if j["type"] != "ffmpeg" or "Diary" in j["cmd"] or "Claude" in j["cmd"]]
    g_ = gpu_info()
    for j in jobs:
        if j["type"] != "ffmpeg": update_liveness(j, t)
    acts = [e["activity"] for e in episodes if e.get("activity")]
    hl = home_log_mtime()
    if hl: acts.append(hl)
    lv = [t - j["live_age_s"] for j in pjobs if j.get("live_age_s") is not None]
    if lv: acts.append(max(lv))
    if g_.get("util_pct", 0) >= 20 and any(j["type"] in ("tts", "lipsync", "asr", "qa", "verify", "compose", "ffmpeg") for j in jobs): acts.append(t)
    for o in events:
        if o.get("source") != "collector":
            x = ev_epoch(o)
            if x: acts.append(x)
    last_act = max(acts) if acts else None
    errs = []
    for mt_, path, n in logs:
        if t - mt_ > ERR_WINDOW_S: break
        lerrs = []
        for ln in read_tail(path, 2500).replace("\r", "\n").split("\n"):
            if re.search(r"MUX DONE|ALL DONE|voice finished", ln): lerrs = []  # a later successful finish supersedes earlier errors in an append-only log
            elif re.search(r"Traceback|Error|ERROR|FAILED", ln):
                lerrs.append(f"{os.path.basename(path)}: {ln.strip()[:140]}")
        errs.extend(lerrs)
        if len(errs) > 6: break
    if errs or state["fail"]:
        why = []
        if errs: why.append("log shows error (possible): " + errs[-1])
        if state["fail"]: why.append("job exited without completion marker (possible): " + state["fail"][-1]["name"])
        health = ("error", "; ".join(why))
    elif pjobs and last_act is not None and t - last_act >= STALL_S:
        health = ("stalled", f"{', '.join(sorted({j['name'] for j in pjobs}))} running but no file/log change, CPU/disk activity or GPU load for {hms(t - last_act)}")
    elif pjobs:
        health = ("ok", f"{len(pjobs)} job(s) running: {', '.join(sorted({j['name'] for j in pjobs}))}; last sign of life {hms(t - last_act) if last_act else '?'} ago (file, log, CPU/disk or GPU; GPU {g_.get('util_pct', '?')}%)")
    else:
        health = ("idle", "no pipeline job running" + (f"; last activity {hms(t - last_act)} ago" if last_act else ""))
    if state["health"] != health[0]:
        if state["health"] is not None:
            append_event("error" if health[0] == "error" else "warn" if health[0] == "stalled" else "info", "collector", f"health {state['health']} -> {health[0]}: {health[1]}")
        state["health"] = health[0]
    lt = {"file": None, "lines": []}
    if logs:
        run_eps = {j["ep"] for j in jobs if j["ep"] is not None}
        pick = next((x for x in logs if x[2] in run_eps), logs[0])
        lt = {"file": os.path.basename(pick[1]), "episode": pick[2], "mtime": iso(pick[0]), "lines": tail_lines(pick[1], 40)}
    outjobs = []
    for j in jobs:
        o = {k: j[k] for k in ("type", "label", "name", "pid", "ep", "lang", "detail", "start_epoch", "runtime_s", "cmd")}
        o["start"] = iso(j["start_epoch"]) if j["start_epoch"] else None
        o["runtime"] = hms(j["runtime_s"]) if j["runtime_s"] is not None else None
        o["progress"] = None
        e = next((x for x in episodes if x["n"] == j["ep"]), None)
        if e:
            for lang in ([j["lang"]] if j["lang"] else LANGS):
                stg = {"tts": "voice", "qa": "voice", "concat": "master", "lipsync": "lipsync", "lipsync-plan": "lipsync", "compose": "compose"}.get(j["type"])
                s = e["langs"][lang].get(stg) if stg else None
                if s and s.get("total"):
                    pct = 100.0 * (s["done"] or 0) / s["total"]
                    lv = s.get("live")
                    if lv and lv.get("pct") is not None: pct = 100.0 * ((s["done"] or 0) + lv["pct"] / 100.0) / s["total"]
                    o["progress"] = {"pct": round(pct, 1), "label": s["detail"], "live": lv}
                    break
        outjobs.append(o)
    evs = read_events(40)[-40:]
    out = {
        "generated_at": iso(t), "generated_epoch": int(t),
        "collector": {"pid": os.getpid(), "interval_s": INTERVAL, "version": 1},
        "health": {"state": health[0], "reason": health[1], "last_activity_epoch": int(last_act) if last_act else None,
                   "last_activity_age_s": int(t - last_act) if last_act else None},
        "jobs": outjobs, "episodes": episodes, "gpu": g_, "disk": disk_info(),
        "events": evs, "log_tail": lt,
    }
    atomic_write(STATUS, json.dumps(out, ensure_ascii=False, indent=1))
    save_state(state)
    return state

def acquire_lock():
    try:
        with open(PIDFILE, "r") as f: old = int(f.read().strip() or 0)
    except Exception: old = 0
    if old and old != os.getpid() and pid_alive(old):
        try: fresh = now() - os.stat(STATUS).st_mtime < 90
        except OSError: fresh = False
        if fresh: return False
    with open(PIDFILE, "w") as f: f.write(str(os.getpid()))
    return True

def main():
    os.makedirs(SDIR, exist_ok=True); os.makedirs(TDIR, exist_ok=True)
    once = "--once" in sys.argv
    if not once and not acquire_lock():
        print("collector already running"); return
    state = load_state()
    log(f"collector start pid={os.getpid()} once={once}")
    try:
        while True:
            t0 = now()
            try: state = cycle(state)
            except Exception:
                log("cycle error: " + traceback.format_exc()[-1500:])
                try:
                    atomic_write(STATUS, json.dumps({"generated_at": iso(now()), "generated_epoch": int(now()), "health": {"state": "error", "reason": "collector exception: " + traceback.format_exc().splitlines()[-1][:200]}, "jobs": [], "episodes": [], "events": [], "gpu": {}, "disk": {}, "log_tail": {"lines": []}}))
                except Exception: pass
            if once: break
            time.sleep(max(1, INTERVAL - (now() - t0)))
    finally:
        if not once:
            try:
                if open(PIDFILE).read().strip() == str(os.getpid()): os.remove(PIDFILE)
            except Exception: pass

if __name__ == "__main__":
    main()
