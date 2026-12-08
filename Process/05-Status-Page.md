# 05 - Status page (collector + server + dashboard)

Last verified: 2026-12-08 against the CURRENT `collect_status.py` (patched 2026-12-08, 616 lines) and the live `status.json` generated 2026-12-08T10:38:31-05:00. Citation form: `path (function)`; the source files carry no stable line numbers worth quoting because the collector was patched today. Where a doc and the code disagree, the code wins and the conflict is listed in section 19. Items marked `UNVERIFIED:` could not be confirmed from source or from a read-only check.

## 1. What it is

A local, token-free dashboard for the production pipeline. One background Python process (the collector) looks at files and processes every 20 s and writes one JSON file; a tiny static web server serves that file plus `index.html`; the page polls it every 5 s. It reads Episodes and Assets and never writes to them. It does not know anything the pipeline does not leave behind as files, log lines or processes (except events pushed with `emit.py`, which no pipeline script does yet, section 12).

## 2. Components

| Component | Path | Role |
|---|---|---|
| Collector | `D:\Claude\Projects\Diary\tools\status\collect_status.py` | Loop every 20 s; builds and atomically writes `status.json`; appends events; keeps state. stdlib only. |
| Collector backup | `tools\status\collect_status.py.pre-liveness.bak` | Version before the 2026-12-08 liveness patch. History only. |
| Server | `tools\status\serve.py` | Static `http.server` on 127.0.0.1:8765, root `D:/Claude/Projects/Diary/status`, `Cache-Control: no-store`. Exits silently if the port is taken. |
| Page | `D:\Claude\Projects\Diary\status\index.html` | Single-file dashboard (inline CSS/JS, no libraries). |
| Output | `status\status.json` | The only thing the page needs. Rewritten every cycle (about 52 KB with 19 episodes). |
| Event log | `status\events.jsonl` | Append-only, one JSON object per line, UTF-8 no BOM. Written by the collector and by `emit.*`. No rotation (about 100 KB, 697 lines on 2026-12-08). |
| Open items | `status\open-items.md` | Hand-edited bullet list shown in "Open items". Lines starting `- ` or `* ` become list items, `#` lines headings, other non-empty lines small text. |
| Start / stop | `tools\status\start.ps1`, `stop.ps1` | Idempotent helpers (section 4). |
| Emit helpers | `tools\status\emit.py`, `emit.ps1` | Append one event line; never throw. |
| PID file | `tools\status\collector.pid` | PID of the running collector (the child process, section 5). |
| State | `tools\status\collector_state.json` | Memory between cycles: `jobs`, `stages`, `health`, `fail` (about 5 KB). |
| Collector log | `tools\status\collector.log` | One line per collector start and per cycle error; rotated to `.old` above 500000 bytes (collect_status.py (log)). Git-ignored by `*.log`. |
| Scheduled tasks | `DiaryStatusServer`, `DiaryStatusCollector` | At-logon tasks for user `jastr`, run level Limited, no time limit, MultipleInstances = IgnoreNew; they run `D:\AI\envs\ditto\Scripts\pythonw.exe -X utf8 <script>` (read with Get-ScheduledTask). UNVERIFIED: that a real logon starts them (TEST-LOG says "Not tested by actual logon"). |

The dashboard directory (`Projects\Diary\status\`) and the tooling directory (`Projects\Diary\tools\status\`) are two different folders. Old docs say "tools\status\ (status dashboard)"; the web root is `status\`.

Docs in `tools\status\` (README.md, INTEGRATION.md, TEST-LOG.md) are leads only; see Process\09.

## 3. URL and ports

- `http://127.0.0.1:8765/` (README also writes `localhost`). Bound to 127.0.0.1 only; `--lan` binds 0.0.0.0 and there is no authentication (serve.py (HOST)). Not the default; currently not enabled (listener seen on 127.0.0.1:8765, PID 63060).
- Also reachable: `/status.json`, `/events.jsonl` (served as text/plain), `/open-items.md` (text/plain; serve.py (guess_type)).
- `allow_reuse_address = False`: a second `serve.py` fails to bind and exits with code 0, silently.

## 4. Start, stop, restart safely

Environment: PowerShell 5.1. Nothing here needs HOME, DJV_FONT or ANCHORS; `start.ps1` sets `PYTHONUTF8=1` and passes `-X utf8`.

| Action | Command | What it does |
|---|---|---|
| Start both | `powershell -File D:\Claude\Projects\Diary\tools\status\start.ps1` | Server: skip if something listens on 8765, else `Start-Process pythonw.exe serve.py -WindowStyle Hidden`. Collector: skip if `collector.pid` names a live process (`Get-Process -Id`), else start hidden. Prints "already running" / "started". |
| Start one | `start.ps1 -Only server` or `-Only collector` | As above for one component. |
| Stop both | `stop.ps1` | Server: for each listener on 8765, kills it only if its command line matches `serve\.py`, else prints "held by something that is not serve.py - left alone". Collector: reads `collector.pid`, kills only if the command line matches `collect_status\.py`, then deletes the pid file. |
| Restart | `stop.ps1 -Restart` | stop, sleep 2 s, `start.ps1`. |

Safe-restart rules:

1. The collector is read-only on the pipeline, so restarting it never disturbs a running render or TTS. It never kills pipeline processes.
2. After a restart the liveness memory is empty: every job is treated as active for its first 15 minutes (section 10). A hung job will therefore not turn the badge to `stalled` until 15 min after the restart. State (`collector_state.json`) survives, so no spurious "started:" events are emitted (events are only suppressed when no state file can be read, collect_status.py (cycle, `first`)).
3. Do NOT run `collect_status.py --once` while the live collector runs unless you accept side effects: it still overwrites `status.json`, `collector_state.json` and may append events, and it does not take the lock (collect_status.py (main)). On 2026-12-08 the events log holds duplicate "started:" lines at 10:35:08 and 10:35:29 coinciding with `--once` test runs (collector.log). UNVERIFIED: the exact cause of the duplicates (overlap of the old collector instance with the test runs is the likely reason).
4. After editing `collect_status.py`, syntax-check without running it: `D:\AI\envs\ditto\Scripts\python.exe -c "import ast,sys;ast.parse(open(r'D:\Claude\Projects\Diary\tools\status\collect_status.py',encoding='utf-8').read())"`. Then `stop.ps1 -Restart`. Keep a `.bak` beside it first (house convention).
5. `start.ps1` decides "collector alive" by pid only; a recycled PID could cause a false "already running". If the page banner says the collector is dead but `start.ps1` says running, check `status.json` mtime and the process command line (section 16).

## 5. Process model

Windows venv launcher pattern: `D:\AI\envs\ditto\Scripts\pythonw.exe` is a launcher that spawns the real interpreter, `C:\Users\jastr\AppData\Roaming\uv\python\cpython-3.10.21-windows-x86_64-none\pythonw.exe` (envs\ditto\pyvenv.cfg: home = that path, 3.10.21). Observed 2026-12-08:

| Process | PID | Parent | Command line |
|---|---|---|---|
| Collector launcher | 12840 | 248 | `...\envs\ditto\Scripts\pythonw.exe -X utf8 ...\collect_status.py` |
| Collector (real) | 60556 | 12840 | `...\uv\python\cpython-3.10.21-...\pythonw.exe -X utf8 ...\collect_status.py` |
| Server launcher | 40528 | 38608 | `...\envs\ditto\Scripts\pythonw.exe -X utf8 ...\serve.py` |
| Server (real, the listener) | 63060 | 40528 | `...\uv\python\...\pythonw.exe -X utf8 ...\serve.py` |

- `collector.pid` holds `os.getpid()` of the real process (60556 on 2026-12-08), not the launcher. `status.json` `collector.pid` shows the same value.
- Lock (collect_status.py (acquire_lock)): read the old pid; if it is a different live process (`OpenProcess` + exit code 259 = STILL_ACTIVE) AND `status.json` is younger than 90 s, the new instance prints "collector already running" and exits. If the old pid is alive but `status.json` is older than 90 s (hung collector), the new one takes over the pid file and the hung one is NOT killed. On normal exit the pid file is removed only if it still holds this pid. `--once` skips the lock entirely.
- `stop.ps1` kills only the real child (the pid in the file / the listener). UNVERIFIED: that the launcher then exits by itself (the standard venv launcher waits for its child; not checked by killing anything).
- The process lister excludes the collector from job detection: any command line containing `collect_status` or `Get-CimInstance`, and its own PID, are skipped (collect_status.py (classify)).

## 6. Refresh intervals and costs

| What | Interval | Where |
|---|---|---|
| Collector cycle | 20 s (`INTERVAL`), sleeping `max(1, 20 - cycle time)` | collect_status.py (main) |
| Page reload of `status.json` | 5 s (`setInterval(load,5000)`) | index.html |
| Page reload of `open-items.md` | 30 s | index.html |
| Age counter / stale banner re-check | 1 s | index.html (tickAge) |
| Stale-data threshold in the page | 90 s | index.html (tickAge) |
| `tasklist` PID snapshot | every cycle | collect_status.py (watched_pids) |
| PowerShell CIM query for command lines | only when the set of python/pythonw/ffmpeg/powershell/pwsh PIDs changed since the previous cycle; 40 s timeout, on failure the previous list is reused | collect_status.py (list_procs) |
| `nvidia-smi` | every cycle, 15 s timeout | collect_status.py (gpu_info) |
| Cached JSON reads | by (mtime, size); a partially written job file keeps the previous good value | collect_status.py (load_json) |

A cycle typically takes about 1.4 s (TEST-LOG, 2026-12-05); not re-measured.

## 7. status.json schema

Written with `ensure_ascii=False, indent=1`, UTF-8, via `status.json.tmp` + `os.replace` with up to 8 retries of 0.1 s on PermissionError (the page may hold the file) (collect_status.py (atomic_write)).

### Top level

| Key | Type | Meaning |
|---|---|---|
| `generated_at` | string | Local time with UTC offset, seconds (`iso()`). |
| `generated_epoch` | int | Same instant, Unix seconds. The page computes "data age" from this. |
| `collector` | object | `pid` (real collector process), `interval_s` (20), `version` (always 1; never incremented by the patch). |
| `health` | object | Section 10. |
| `jobs` | array | Running pipeline processes, one entry per de-duplicated job (section 9). |
| `episodes` | array | 19 entries (1..19), sorted by `n`. |
| `gpu` | object | From nvidia-smi. |
| `disk` | object | Drive D:. |
| `events` | array | Last 40 events (newest last) from `events.jsonl`. |
| `log_tail` | object | Last lines of one episode log. |

Fallback document when a cycle throws: only `generated_at`, `generated_epoch`, `health{state:"error",reason:"collector exception: ..."}`, empty `jobs`, `episodes`, `events`, `gpu`, `disk`, `log_tail{lines:[]}` (collect_status.py (main)); the traceback goes to `collector.log`.

### health

| Field | Meaning |
|---|---|
| `state` | `ok`, `idle`, `stalled` or `error` (the page also shows `nodata` when no data is loaded). |
| `reason` | Human-readable evidence for the verdict. |
| `last_activity_epoch`, `last_activity_age_s` | Newest sign of life (section 10); `null` if none. |

### jobs[]

`type`, `label`, `name` (`"<label> ep<N or ?> <LANG>"`), `pid` (the FIRST pid seen for that job, usually the venv launcher), `ep` (int or null), `lang` (`en`/`pl`/null), `detail` (e.g. `ver v11 seg 0,1,2,3`, or the batch script file name), `start_epoch`, `start` (ISO), `runtime_s`, `runtime` (`m:ss` or `h:mm:ss`), `cmd` (first 220 characters), `progress` (null or `{pct, label, live}`). Not exported: the `pids` list, the dedupe `sig`, `ks` (segment list), the per-job `live_age_s` (collect_status.py (cycle), the `outjobs` key tuple). So the liveness evidence per job is visible only through `health.reason` and `last_activity_*`.

`progress` is filled by looking up the job's episode and language and taking the stage mapped from its type (`tts`,`qa` -> voice; `concat` -> master; `lipsync`,`lipsync-plan` -> lipsync; `compose` -> compose) with a non-zero `total`: `pct = 100*done/total`, refined by `live.pct` for lipsync when known. Types verify, flow, batch, other, asr, ffmpeg never get a progress bar (the page shows an indeterminate animation).

### episodes[]

| Field | Meaning |
|---|---|
| `n`, `title` | From the folder name `NN-Title-Words` (hyphens to spaces); missing folders give `"(no folder)"`. |
| `config` | `Episode-NN_config.json` exists. |
| `langs.en`, `langs.pl` | Each has the five stage objects `voice`, `master`, `lipsync`, `compose`, `final`. |
| `activity` | Newest mtime (epoch float) of: job/log files (excluding `.bak`/`.tmp`), compose files, lipsync segment files, the newest FINAL mp4 of each language; `null` if none. |
| `started` | True when any stage in either language is not `todo` (implied-done counts). The page's pipeline table lists only started episodes. |
| `progress` | `{ "lipsync_<lang>": {...live...} }` while a Ditto job runs, else `{}`. |
| `prereq` | Only if `Episodes\*\Episode-NN_prereqs.json` exists and parses: `ready` (= `ready_for_voice`), `ready_video` (= `ready_for_video`), `open_voice` (list of blocking ids), `open_questions` (int), `open` (items with state `open`), `total`, `next` (label of the first open item). Parse errors are swallowed. |

### stage object

`{state, done, total, detail, mtime, implied}` plus optional `live` (lipsync running) and `file` (final).
- `state`: `todo`, `running`, `done`, `stale`.
- `done`/`total`: counts when meaningful (voice chunks, lipsync segments, compose chunks), else null.
- `mtime`: epoch of the defining file, or null.
- `implied`: true if the state was upgraded to `done` only because FINAL exists (section 8).
- `live` shapes: (a) old "writer" form `{seg, frames, frames_total, pct, rate, eta_s}` (or `{seg, frames, pct:null, rate}` when the segment duration is unknown); (b) Ditto "dit" form `{seg, steps, elapsed, s_per_it, pct:null, rate:null}`.

### gpu, disk, log_tail

- `gpu`: `name`, `util_pct`, `mem_used_mb`, `mem_total_mb`, `temp_c`, or `{error}`. First GPU line only.
- `disk`: `drive:"D:"`, `free_gb`, `total_gb` (decimal GB via `shutil.disk_usage`; PowerShell shows GiB, so 738.6 GB here equals 687.9 GiB), or `{error}`.
- `log_tail`: `file`, `episode`, `mtime`, `lines` (last 40 lines). Picks the newest `*.log` in `Episodes\*\work\logs` belonging to an episode that has a running job, else the newest overall. `\r` progress lines are collapsed to the last refresh. Logs in `D:\Claude\_home` are NOT considered here.

## 8. Per-episode stage detection

Source: collect_status.py (episode_status). For each language the "my jobs" set is: running jobs with the same episode and (same language or language null). Paths are relative to `Episodes\NN-Title\` (`A`=audio, `J`=audio\jobs, `V`=work\video, `C`=work\compose, `L`=work\logs, `F`=FINAL).

### voice

1. Job file: `audio\jobs\epNN_<lang>2.json`, else `epNN_<lang>.json`. Items under `items[]`; `status=="ok"` counts ok, `"fail"` counts fail (other statuses count neither).
2. File exists, then in this order: unreadable/empty-and-null -> `todo` ("job file unreadable"); a `tts` or `qa` job running -> `running`; `total>0` and `ok==total` -> `done`; `ok==0 and fail==0` -> `todo`; otherwise `stale` (partial work, nothing running). Detail `"ok/total chunks"` plus `", N fail"`.
3. No job file: `running` if a tts/qa job exists, else `todo`.
Note: a `verify` job does not make voice `running`; only `tts` and `qa` do.

### master

Highest K among `audio\epNN_<lang>_vK_48k.wav` (regex `_v(\d+)_48k\.wav$`; a letter suffix such as `v8t` is a test build and ignored). Manifest `..._vK_manifest.json` (a list; last element's `end` seconds) gives the length shown as `v8 25:57`.
- wav exists: `running` if a `concat` job runs, else `done`. No wav: `running` if a concat job runs, else `todo`. There is no `stale` state for master (the rule was removed on 2026-12-05 as noisy, TEST-LOG).

### lipsync

Versions are found from directories `work\video\epNN_<lang>_vK_C_segs` and joined files `epNN_<lang>_vK_ditto_C.mp4`; `lk` = highest K of either.
- No version: `running` if a `lipsync` or `lipsync-plan` job runs, else `todo`.
- Else read `plan.json` of the segs dir (`segs[]` each with `k`, `dur` or `start/end`): `total=len(segs)`, `done` = count of `seg<k>.mp4` larger than 100000 bytes, `firstmissing` = first `k` without one. Detail `"vK done/total segs"`, or `"vK joined"` or `"vK plan missing"`.
- State: `running` if a `lipsync`/`lipsync-plan` job runs (adds `live` from the Ditto log and appends `(seg k NN%)` or `(seg k step S, T s/step)` to the detail); else `done` if the joined mp4 exists or `done==total`; else `stale` if `done>0`; else `todo`.
- Override: if a master version `mk` exists, `lk < mk`, state is `done` and no `lipsync` job runs, the state becomes `stale` with `" (master is vMK)"` appended (the lipsync was built from older audio).
- Live progress log choice (collect_status.py (ditto_log_for)): newest file whose name matches `ditto.*<lang>` and ends `.log/.out/.err`, in `Episodes\NN\work\logs` or `D:\Claude\_home`, modified no earlier than the job start minus 60 s. Parsed from the last 8000 bytes (NULs removed for UTF-16): `writer: <N>it [<t>, <x>it/s]` first, else `dit: <N>it [<t>, <x>s/it]` (collect_status.py (lipsync_progress)). `dit` gives step count and seconds per step but no percentage (the total step count is not known to the collector; UNVERIFIED how it relates to the 100 steps of Ditto variant C in NOTES).

### compose

- `C` files: `epNN_<lang>_candidate.mp4`, chunks `seg_<lang>_NN.mp4`. Expected chunk count `ceil(total_s/100)`, where `total_s` = last `total <seconds>` in `work\logs\epNN_video_<lang>.log`, else manifest end + 45.
- A `compose` job runs -> `running`, `done` = chunks with mtime >= (earliest job start - 2 s) (so chunks reused from an older version are not counted), detail `"fresh/total chunks"`.
- Else candidate exists: `stale` ("candidate older than lipsync join") if it is more than 60 s older than the joined lipsync mp4, else `done` ("N chunks + candidate").
- Else chunks but no candidate: `stale`. Else `todo`.

### final

Newest `FINAL\Episode-NN_<LL>_*.mp4` (language upper-case in the file name). `stale` ("candidate newer than FINAL") if the candidate is more than 60 s newer AND has a different file size; else `done` (detail = file name, `file` field set). None: `todo`.

### implied

If `final` is `done`, any of voice, master, lipsync, compose that is `todo` or `stale` becomes `done` with `implied:true` (their files may have been cleaned or archived). `running` is never overridden. The page draws implied chips with a dashed border and "(implied: episode released)" in the tooltip. Example in the live data: Ep2 EN compose shows `done 0/15 implied` because `run_v11.ps1` moved the old chunks to `work\compose\_v10`.

## 9. Job classification

Source: collect_status.py (CLASSES, classify, list_procs).

### Which processes are looked at

Only processes named `python.exe`, `pythonw.exe`, `ffmpeg.exe`, `powershell.exe`, `pwsh.exe`. PowerShell shells count only for classes `compose` and `batch`; ffmpeg only for class `ffmpeg`. Command lines with `collect_status` / `Get-CimInstance`, and the collector's own PID, are skipped. A command line matching the catch-all `other` is skipped if it mentions `tools\status\` (shells that merely name a script).

### CLASSES (first match wins; order matters)

| # | type | label | regex on command line |
|---|---|---|---|
| 1 | tts | TTS | `tts_jobs2.py` or `drive2.py` |
| 2 | qa | QA check | `check_jobs2.py` |
| 3 | asr | ASR check | `asr_chunks_ep.py`, `c_asr_check.py`, `c_brokkr_asr.py` |
| 4 | concat | Paced concat (master) | `concat_paced.py` |
| 5 | lipsync-plan | Lipsync plan | `ditto_plan2.py` |
| 6 | lipsync | Lipsync (Ditto) | `ditto_run2.py` |
| 7 | compose | Compose | `build_episode.py` or `run_ep_video.ps1` |
| 8 | verify | Voice verify/trim | `verify_loop.py`, `trim_edges.py`, `fixok_any/fixok_ep`, `cut_yes.py` |
| 9 | flow | Flow/page build | `mk_flow_ep`, `mk_flow_text_ep`, `add_source_col`, `mk_pages_ep`, `clear_flow_notes`, `remap_pages` |
| 10 | batch | Batch script | `[\\/]run_<name>.ps1` (generic `run_*.ps1`) |
| 11 | other | Other pipeline script | any path under `Claude\Projects\Diary\tools\`, `...\Episodes\`, `Claude\Assets\Diary\lab\`, `Claude\_home\` |
| 12 | ffmpeg | ffmpeg | (process name `ffmpeg.exe`) |

Rows 8-11 are the classes added on 2026-12-08. Consequences of the order: `run_ep_video.ps1` is `compose` (row 7 before row 10); `run_v11.ps1`, `run_fix024.ps1` are `batch`; a Python script in `_home` that matches no earlier row is `other`.

### Inferring episode and language

1. Ditto commands: `ditto_run2.py|ditto_plan2.py <ep> <ver> <lang> [segments...]` -> `ep`, `lang`, `detail = "ver <ver>"` plus `" seg 0,1,2,3"` (run only; the plan job drops the segment list).
2. Otherwise `ep0*(\d+)_(en|pl)` anywhere (e.g. `ep03_pl2.json` -> ep 3, pl).
3. Otherwise episode from `-ep...`/`--ep...`/`build_episode.py`/`run_ep_video.ps1`/`asr_chunks_ep.py`/`c_asr_check.py` followed by a number (so `run_ep_video.ps1 -EP 2` -> 2); language from `-lang...`, or a bare ` en`/` pl` word (so `-L pl` -> pl).
4. TTS with no episode: take the (episode, language) of the newest job file modified in the last 180 s, detail `(inferred from newest job file)`.
5. `batch` jobs: `detail` = the `.ps1` file name; ep/lang stay null unless step 2/3 matches ("Batch script ep?").
Language null means the job counts for both languages of its episode (collect_status.py (episode_status, `myjobs`)).

### De-duplication and pids

The venv launcher and its child have identical arguments. The signature is `(type, command line minus its first token)`. A process whose signature already exists is added to that job's `pids` list and not counted again; the first-seen PID becomes `pid`. Hence one Ditto render = one job although two python.exe exist. Signatures do not include the executable, so two truly separate runs of the same command line would also merge. `run_ep_video.ps1` (PowerShell) and the `build_episode.py` python processes it spawns have different command lines and appear as separate `compose` jobs while chunks render.

### Job identity

`key = "<type>:<pid>:<start_epoch>"` in `collector_state.json`. `ffmpeg` jobs are excluded from start/finish events and from liveness; an ffmpeg process is counted as a pipeline job for health only if its command line contains `Diary` or `Claude`.

## 10. Liveness and health

Source: collect_status.py (cycle, update_liveness, proc_counters, home_log_mtime).

### Constants

`STALL_S = 15*60` (900 s) stalled threshold; `ERR_WINDOW_S = 30*60` (1800 s) error window; `INTERVAL = 20`.

### What counts as a sign of life

`last_activity` is the maximum of these timestamps (the evidence listed first in the `reason` text is only a summary):

1. Episode file activity: every episode's `activity` value (section 7).
2. Newest `*.log`, `*.out`, `*.err` in `D:\Claude\_home` (top level only, not recursive) - the chain scripts log there.
3. Process activity: for each non-ffmpeg pipeline job, the last time the summed CPU time (kernel+user via `GetProcessTimes`) of ALL its pids grew by more than 0.5 s, or its summed I/O counters (read+write bytes and operation counts via `GetProcessIoCounters`) grew by more than 4096 between cycles. The first time a job signature is seen it counts as active "now".
4. GPU: if `nvidia-smi` utilization is at least 20 % AND at least one job of type `tts`, `lipsync`, `asr`, `qa`, `verify`, `compose` or `ffmpeg` exists, "now" counts as activity. Types concat, lipsync-plan, flow, batch, other do not trigger this rule. GPU utilization is global (any process on the GPU counts).
5. Any event in `events.jsonl` whose `source` is not `collector` (pipeline hooks).

### Health decision (first match wins)

| State | Condition | Reason text |
|---|---|---|
| `error` | the error scan (section 11) found at least one line, OR a recent "exited without completion marker" failure is held in state (last 30 min) | `log shows error (possible): <last line>` and/or `job exited without completion marker (possible): <job name>` |
| `stalled` | pipeline jobs exist AND `last_activity` exists AND `now - last_activity >= 900 s` | `<jobs> running but no file/log change, CPU/disk activity or GPU load for <h:mm:ss>` |
| `ok` | pipeline jobs exist (otherwise) | `N job(s) running: <distinct names>; last sign of life <age> ago (file, log, CPU/disk or GPU; GPU xx%)` (N counts jobs, names are de-duplicated, so N can exceed the number of names) |
| `idle` | no pipeline jobs | `no pipeline job running; last activity <age> ago` |

"Pipeline jobs" (`pjobs`) are all detected jobs except ffmpeg processes whose command line contains neither `Diary` nor `Claude`. `ok` with no activity timestamp prints `?`. A state change emits an event: `error` -> level error, `stalled` -> warn, others info (no event for the very first verdict).

Consequence to remember: while the GPU is at or above 20 % and a GPU-type job exists, `last_activity` is always "now", so the badge cannot become `stalled` even if a specific job is hung but another process keeps the GPU busy. A hung job that does not use the GPU (batch/flow/other) can still be saved from `stalled` by any other job's activity, because `last_activity` is global, not per job.

## 11. Error scan and false-positive handling

Scope: only `Episodes\*\work\logs\*.log` files written within the last 30 min (collect_status.py (all_logs, cycle)). `D:\Claude\_home` logs are NOT scanned for errors.

Rules:
1. For each such log (newest first), take the last 2500 bytes, split on `\r` and `\n`.
2. A line matching `Traceback|Error|ERROR|FAILED` (case-sensitive) is collected as `"<log name>: <line, 140 chars>"`.
3. A line matching `MUX DONE|ALL DONE|voice finished` empties that log's collected list so far: a later successful finish supersedes earlier errors in an append-only log.
4. Scanning stops once more than 6 errors are collected.
5. Wording is "(possible)" on purpose; the badge is a prompt to look, not a verdict. It clears by itself when the log leaves the 30 min window or the matching line scrolls out of the last 2500 bytes.

Second error source, "exited without completion marker": when a job (type `tts`, `lipsync` or `compose`, with episode and language known) disappears, the collector looks at episode logs of that episode whose file name contains the language and that were modified after the job start; if none of the newest three has the marker in its last 3000 bytes the finish event is a warning and a failure record is kept for 30 min. Markers: tts `\bDONE\b|ROUND \d+ ok`; lipsync `ALLDONE|PROC EXIT`; compose `MUX DONE|ALL ?DONE`. Blind spot: if no episode log was written during the job (for example the v11 Ditto log goes to `_home\ditto_pl11.log`), no verdict is made at all.

Known false-positive sources: the word "Error" or "FAILED" in unrelated text of a log tail; a failed-then-retried step not followed by one of the three supersede markers.

## 12. Events and emit hooks

`events.jsonl` line format: `{"ts": ISO, "epoch": int, "level": "info|warn|error", "source": str, "msg": str}`.

### What the collector emits (source `collector`)

- `started: <job name> <detail>` for each new job key (not on the very first run without state, not for ffmpeg).
- `finished: <job name> after <duration>` (level info), or with `" - exited without completion marker (possible failure)"` at level warn.
- `Ep<N> <LANG> <stage> complete (<detail>)` when a stage state changes to `done` from a different known state (includes implied upgrades; on first start without state it is suppressed).
- `health <old> -> <new>: <reason>` on a health change.

Evidence on 2026-12-08: 697 lines, 695 from `collector`, 2 from `selftest`; no pipeline script emits anything.

### Emit hooks (not installed)

- Python: `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\status\emit.py "text" --level info|warn|error --source NAME`, or `from emit import emit; emit(msg, level, source)` after `sys.path.insert(0,'D:/Claude/Projects/Diary/tools/status')`.
- PowerShell: `& D:\Claude\Projects\Diary\tools\status\emit.ps1 "text" -Level warn -Source mytool` (opens the file `Append` with `FileShare.ReadWrite`, writes UTF-8 without BOM; `ValidateSet` rejects other levels).
- Both honour `DIARY_EVENTS` (alternate file) and swallow all exceptions so a pipeline script never fails because of them.
- Any non-collector event counts as a sign of life (section 10), so a hook should emit at least once per chunk/segment/round.
- `INTEGRATION.md` lists intended hook points (run_ep_video.ps1, drive2.py, ditto_run2.py, concat_paced.py, check_jobs2.py, check_episode.py, build_episode.py). A search of `lab\*.py`, `lab\video\ep1\*.ps1|py`, `tools\*.py` and `_home\*.ps1` finds no call to `emit` or `tools\status`: none of them are wired in.
- Note the PowerShell emit writes `ConvertTo-Json -Compress`, which escapes non-ASCII; the collector and `emit.py` write raw UTF-8.

## 13. How the page renders

Source: `status\index.html` (single file, ES5 style, `fetch("status.json?ts=...", {cache:"no-store"})`).

| Region | Content | Data |
|---|---|---|
| Header | Title, health badge (`OK` green, `IDLE` grey, `STALLED` amber, `ERROR` red, `NODATA` dark), reason text, "data age: N s" | `health`, `generated_epoch` |
| Stale banner | Red full-width bar and red age chip when age > 90 s: "Collector is not updating (last data ... old). Status below is STALE. Run tools\status\start.ps1 (or check the DiaryStatusCollector task)". When no usable data at all: "No usable status data (<fetch error>). The collector may not be running". The old data stays displayed under the banner. | `generated_epoch` vs the browser clock |
| Running now | One card per job: label, `Ep N LANG - detail`, progress bar (indeterminate animation if no `progress`), progress label with `seg k NN% @ fps - ETA` when `live.pct` exists, `running <runtime> - pid <pid>`; "Nothing running." if empty | `jobs` |
| Episode pipeline | Table for STARTED episodes only: two rows (EN, PL), five chips `voice master lipsync compose final`; chip shows `done/total` when total > 0 except for final/master; classes: done green (dashed if implied), running blue pulsing, stale amber, todo grey; tooltip = detail + "(implied...)" + file time; right column "last activity ... ago"; footer "N more episodes not started" | `episodes[].langs`, `started`, `activity` |
| 19 episodes | Tile per episode: number, `config` marker, title, EN/PL final badges (green when final done; tooltip file name), prerequisite line (green "READY: produce voice" / "READY to release", red "blocked: flags, text_gate, respell (N Q)"; tooltip "N of M prerequisites open. Next: ..."), "last activity ..." or "not started". The "19" in the heading is hard-coded. | `episodes[]`, `prereq` |
| GPU and disk | GPU name and temperature, utilization meter, VRAM meter (GB), disk meter (red when free < 50 GB) | `gpu`, `disk` |
| Open items | Rendered from `open-items.md` | file |
| Events | Newest first, local time + short date, `[source]`, level-coloured text | `events` |
| Log tail | Collapsible `<details>`, title shows file name | `log_tail` |

Not rendered although present: `collector.*`, `health.last_activity_*`, job `start`/`start_epoch`/`cmd`, episode `progress` (shown only through job cards), `mtime` values except in tooltips. Each render function runs in its own try/catch so one bad field does not blank the page.

## 14. Known limitations

1. Event-free pipeline: no hooks are installed (section 12); every fact is inferred from files, processes and logs.
2. After a collector restart every job gets a 15 min grace period before `stalled` can fire (liveness memory is in-process only).
3. `stalled` is global, not per job, and is suppressed while GPU utilization is >= 20 % with a GPU-type job present (section 10).
4. Errors are scanned only in episode `work\logs`; `_home` logs and the Ditto logs that the chain scripts redirect there are only used for liveness and Ditto progress.
5. The exit-without-marker check also needs an episode log written during the job; chain-script Ditto runs (`*> _home\ditto_pl11.log`) never produce one.
6. Lipsync `dit:` progress shows steps and seconds per step but no percentage or ETA; the job-card bar for lipsync stays at 0 % until a segment file appears (live data: `progress.pct 0.0` while 64 steps were done).
7. Voice progress counts `status=="ok"` items of the job file; a chunk that was edited and then re-queued by hand shows as not done only if the job file says so.
8. `Episodes` is scanned by folder pattern `^(\d\d)-(.+)$`; episode numbers outside 1..19 are not padded or shown as placeholders (placeholders are generated for 1..19 only, `range(1,20)`).
9. The job `pid` shown on the card is the first PID seen, usually the venv launcher, not the real worker; the other PID is only in the in-memory `pids` list. Do not use the page to stop pipeline jobs.
10. `events.jsonl` is never rotated; the collector reads only its last 80000 bytes.
11. The server has no authentication and no TLS; localhost only by default.
12. `status\` and `tools\status\` are not git-ignored except `*.log` (git check-ignore); `status.json`, `events.jsonl`, `collector.pid` and `collector_state.json` would be committed by a `git add -A` backup (`tools\backup.ps1`).
13. `index.html` hard-codes "19 episodes" and the stage names (`STAGES` array); the collector hard-codes `STAGES`, `LANGS`, 19 episodes.
14. Not covered by any job class: other long-running tools run from outside the five path families in row 11 of CLASSES (for example scripts under `D:\Claude\Projects\Diary\pipeline\` or an ad-hoc `python -c`). They show nothing and health reads `idle`.

## 15. How to extend

All edits go in `collect_status.py` (keep a `.bak`, run the syntax check from section 4, then `stop.ps1 -Restart`).

### New job type

1. Add a row to `CLASSES` BEFORE the generic rows (`batch`, `other`, `ffmpeg`) and before any row whose regex would also match; remember first match wins. Tuple = (type, label, regex on the command line).
2. If the process is PowerShell, add the type to the exception list `typ not in ("compose", "batch")` in `classify`, or the PowerShell shell will be ignored.
3. If the command line carries an episode/language pattern not covered by section 9, extend the regexes in `classify`; otherwise the job shows `ep?`.
4. To make a stage show `running`: use `run("<type>")` in `episode_status` for that stage. To get a progress bar: add the type to the `stg` mapping in `cycle` (`outjobs` loop).
5. To let the GPU rule count for it: add the type to the tuple in the `util_pct >= 20` test. To get a finish-without-marker warning: add `COMPLETE["<type>"] = regex`.
6. Optional: add the file-name pattern of its log to `ditto_log_for`-style lookup if you want live progress.

### New stage

1. Add the name to `STAGES` in `collect_status.py` (used for placeholder episodes) and to the `STAGES` array in `index.html` (chip order).
2. Compute `st["<stage>"] = stage(state, done, total, detail, mtime)` inside `episode_status` for each language before `res["langs"][lang] = st`; add it to the implied-done loop if a release implies it.
3. `cycle` emits stage-complete events and tracks state per `ep:lang:stage` automatically; no further change.

### New alert / health rule

Edit the health block in `cycle` (the `errs`/`state["fail"]`/stalled chain). Put the new condition at the right priority and give the reason text the evidence. Add its inputs to `status.json` only if the page needs them. For a one-off human-readable alert without code changes, use `emit.py --level warn`.

### Page change

Edit `status\index.html`; no restart needed (the page is re-fetched on reload; the server sends `no-store`). Missing fields must be tolerated (the page may receive the fallback JSON).

## 16. Debugging checklist: "the page says X but reality is Y"

1. Data age is red / banner shown: the collector is dead or hung. Check `Get-Item D:\Claude\Projects\Diary\status\status.json | Select LastWriteTime`, `Get-Content ...\tools\status\collector.pid`, `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>"` (command line must contain `collect_status.py`), and the tail of `collector.log` ("cycle error:" shows the traceback). Fix: `start.ps1` (or `stop.ps1 -Restart`).
2. Page does not load at all: `Get-NetTCPConnection -LocalPort 8765 -State Listen`; start the server with `start.ps1 -Only server`. If port 8765 is held by something else, `stop.ps1` leaves it alone.
3. `idle` but something is running: the process is not in CLASSES (section 9) or is outside the path families of row 11, or its interpreter is not python/powershell. Look at the real command line with `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Select ProcessId,CommandLine`.
4. Wrong episode/language on a job card (`ep?`): see the inference rules in section 9; the command line carries no `epNN_xx`/`-EP` pattern.
5. `stalled` but the job is working: check the evidence text in the reason; remember the 15 min rule and that a freshly restarted collector forgets liveness (it would show `ok`, not `stalled`, for 15 min). Genuinely quiet jobs (Ditto segment with no GPU load, waiting loops such as `Start-Sleep 60` in `run_v11.ps1`) can look stalled if the GPU is below 20 % and nothing was written for 15 min.
6. `ok` but the job is actually hung: the GPU rule (>= 20 %) or any other job's activity keeps `last_activity` fresh. Check the job's own log mtime and `Get-Process -Id <pid> | Select CPU`.
7. `error` badge: read the reason (log name + line). Open that log, decide if it is real. It clears 30 min after the log goes quiet, or when a later `MUX DONE`/`ALL DONE`/`voice finished` line appears in the same tail.
8. Stage chip wrong: apply the rules in section 8 to the files. Common causes: master version letter suffix ignored; lipsync segment smaller than 100000 bytes counts as missing; `stale` lipsync because the master is newer ("master is vK"); compose chunks reused across versions are not counted as fresh while a job runs; implied-done hides missing intermediate files when FINAL exists.
9. Voice shows `running 116/117` after the process ended: a `tts`/`qa` job with that episode in its command line still exists; check the job list.
10. Ditto progress missing: the log file name must match `ditto.*<lang>` and be written after the job start minus 60 s, in the episode `work\logs` or `_home`; the tail (8000 bytes) must contain a `writer:` or `dit:` tqdm line. UTF-16 is handled by dropping NUL bytes.
11. Garbled log tail: the log is UTF-16 (PowerShell `*>`); non-ASCII characters become garbage after NUL removal. Cosmetic.
12. Duplicate or missing events: compare `events.jsonl` with `collector_state.json`; do not run `--once` against the live state.
13. Verify the data without a browser: `Get-Content D:\Claude\Projects\Diary\status\status.json -Raw -Encoding UTF8 | ConvertFrom-Json`.

## 17. Worked example (live data, 2026-12-08T10:38:31-05:00)

`status.json` at that moment:

- `health`: `ok`, reason "6 job(s) running: Batch script ep?, Compose ep2 PL, Lipsync (Ditto) ep2 PL, TTS ep3 PL, Voice verify/trim ep3 PL; last sign of life 0:00 ago (file, log, CPU/disk or GPU; GPU 100.0%)". Six jobs, five distinct names, because two batch scripts (`run_v11.ps1`, `run_fix024.ps1`) share the name "Batch script ep?". Age 0 is expected here from several rules at once (files and logs written in `_home`, CPU/IO of the running processes, and GPU at 100 % with tts/lipsync/verify/compose jobs present); the reason text does not say which one won.
- `gpu`: RTX 4080 SUPER, 100 %, 15821 of 16376 MB, 50 C. `disk`: D: 738.6 of 1024.2 GB free.
- `jobs`: Ditto (`ditto_run2.py 2 v11 pl 0 1 2 3`, class lipsync, ep 2 pl, detail `ver v11 seg 0,1,2,3`, runtime 29:04, progress label "v11 0/4 segs (seg 0 step 64, 39 s/step)", `live = {seg:0, steps:64, elapsed:"27:49", s_per_it:38.84, pct:null}`); Compose (`run_ep_video.ps1 -EP 2 -VER v11 -L pl -PLDV v11`, PowerShell, 0/14 chunks); TTS (`tts_jobs2.py ...ep03_pl2.json`, ep 3 pl, 116/117 chunks, pct 99.1); verify (`verify_loop.py ...ep03_pl2.json pl ...ids_ep3_024.json`, ep 3 pl); batch `run_v11.ps1` and `run_fix024.ps1`. Their `pid` fields are the launcher PIDs (62348 for Ditto, 17208 for TTS).
- Ep2 PL: voice done 107/107, master done "v11 21:18", lipsync running 0/4, compose running 0/14, final done (`Episode-02_PL_Zimowe-kwatery.mp4`, the older v10 release, which is why a running lipsync can sit next to a done final).
- Ep2 EN: voice done 128/128, master "v11 23:22", lipsync `done 5/5 implied "v10 5/5 segs (master is v11)"` and compose `done 0/15 implied`: both were `stale`/`todo` and were upgraded to done because FINAL exists.
- Ep3: EN voice done 117/117, master v1; PL voice running 116/117 (TTS job), master v1 18:45; every later stage `todo`; `prereq`: ready false, open_voice `flags, text_gate, respell`, 2 open questions, 9 of 15 open, next "All flow-file questions (Q:) answered in the JIM cell".
- `log_tail`: `ep02_video_en.log` (last write 2026-12-07T20:29:09, last line "en MUX DONE"), because the log for an episode that has a running job is chosen and Ep2 has one; it is old and carries no error.

A few minutes later the Ditto log `_home\ditto_pl11.log` showed the step time collapsing (37-38 s/it, then 27, 20, 15, 12, 10, 8, 7 s/it at steps 69-75; read-only look at the file tail), see Process\06 for the GPU contention discussion.

## 18. History note (pre-patch behaviour)

Before 2026-12-08 (backup `collect_status.py.pre-liveness.bak`): the CLASSES list had only tts, qa, asr, concat, lipsync-plan, lipsync, compose and ffmpeg; `stalled` was decided only from file mtimes under the episode folders (episode activity, compose files, lipsync segments, FINAL, non-collector events); the reason text said "no file/log change". A Ditto segment can run 15-40+ minutes without producing a file and the chain scripts log to `_home`, so the page showed "stalled" (and "idle" for lead-fix style scripts) while real work ran. The patch added process CPU/IO counters, GPU load, `_home` logs, the new job classes (verify, flow, batch, other), `dit:` tqdm parsing and UTF-16 log tolerance (Lessons-Learned.md, section "status page said stalled").

## 19. Conflicts found between docs and code

1. `tools\status\README.md` "Health": says `ok` means a file/log/event changed within 15 min and `idle` means no TTS, QA, concat, lipsync, compose or ffmpeg job. The code also uses CPU/IO activity, GPU load and `_home` logs, and recognises asr, lipsync-plan, verify, flow, batch and other jobs. Code wins (section 10, 9).
2. `Episodes\_series\Lessons-Learned.md` (process lessons): "The status page's job detector does not know the lead-fix scripts (shows idle)". Obsolete since the same-day patch: `run_leadfix.ps1` matches class `batch` and the python children match `other`/`verify`. Same file's later section describes the patch correctly.
3. `tools\status\README.md` says `stalled` = "job alive but nothing changed for >= 15 min (the jobs are listed)". The code's verdict is global (one `last_activity` for all jobs, not per job) and is suppressed while the GPU is busy (section 10). Partial conflict.

Not conflicts but easy to misread: `README.md` lists the scheduled tasks as existing (true, verified) while `TEST-LOG.md` says they were never tested by a real logon; `INTEGRATION.md` is headed "(not done)" and indeed no hook is installed (section 12).

UNVERIFIED items in this file: launcher exit after child kill (section 5), cause of duplicate events (section 4), real logon start of the scheduled tasks (section 2), relation of `dit` steps to the 100-step Ditto setting (section 8). Count: 4. Doc-vs-code conflicts: 3.
