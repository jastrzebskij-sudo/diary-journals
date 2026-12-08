# 06 - Environment and operations

Last verified: 2026-12-08 on loki (read-only checks: env listings, file reads, `git status`, `Get-Volume`, `nvidia-smi`, `Get-ScheduledTask`). Items marked `UNVERIFIED:` could not be confirmed. NOTES.md and Decision-Log.md were used as leads only.

## 1. Machines

| Machine | What it is | Evidence |
|---|---|---|
| loki | Jim's Windows PC. All production runs here: TTS (VoxCPM2), Whisper checks, Ditto lipsync, compositor (ffmpeg), the status dashboard. GPU: NVIDIA GeForce RTX 4080 SUPER, 16376 MB VRAM (nvidia-smi, 2026-12-08); 64 GB RAM (LAB-LOG.md line 6, not re-measured: UNVERIFIED today). PowerShell 5.1.26100.9818. User account `jastr`. | NOTES.md 2026-12-07: "All production stays on loki". `status.json` gpu block. |
| brokkr | Jim's home-lab Ubuntu server, 2x GTX 1080 Ti (11 GB, Pascal). Used for the original XTTS/Whisper work (retired); today only as a backup target. SSH alias `brokkr-agent` (HostName `brokkr`, User `claude-agent`) in `%USERPROFILE%\.ssh\config`. | LAB-LOG.md line 6; `tools\backup.ps1`; ssh config. |

- NOTES.md 2026-12-07: "revisit offloading Whisper checks/TTS to brokkr after the first deliverable batch (Whisper checks are the likely first candidate; benchmark TTS on Pascal before committing)". Open idea, not done.
- UNVERIFIED: whether brokkr is reachable right now (not probed; the last logged brokkr copy was 2026-11-16 23:53, `tools\backup.log`).
- Other drives seen: X: = `\\TS1400DBFB\Backup_main` (NAS, the robocopy target `X:\Journals-Project\D-Claude`), M: = `\\TS1400DBFB\Music`.
- Brokkr-era scripts (`tools\c_brokkr_*.sh`, `pipeline\orch.py`, `ledger-brokkr.jsonl`) are historical; see Process\09.

## 2. Python environments

All interpreters are uv-managed, so each venv's `Scripts\python.exe` is a launcher that spawns the real interpreter (two processes per script; the status page counts them once, see Process\05 section 9).

| Env | Path | Base interpreter (pyvenv.cfg) | Key packages found in site-packages | Used for (evidence) |
|---|---|---|---|---|
| ditto | `D:\AI\envs\ditto` | `C:\Users\jastr\AppData\Roaming\uv\python\cpython-3.10.21-windows-x86_64-none` (3.10.21) | torch, torchaudio, transformers, onnxruntime, cv2, librosa, numpy, PIL | Ditto lipsync (`ditto_plan2.py`, `ditto_run2.py`), compositor (`build_episode.py`, `run_ep_video.ps1`), `mk_*` generators, `clear_flow_notes.py`, `concat` helpers, the status collector and server (`pythonw.exe`). NOTES: "python = envs\ditto" for the compositor. |
| score | `D:\AI\envs\score` | `D:\Claude\Assets\Diary\python\cpython-3.11-windows-x86_64-none` (3.11.16) | torch, torchaudio, whisper, numpy | Whisper-based checks: `check_jobs2.py` (NOTES: "needs the 'score' python (whisper)"), `verify_loop.py`, `trim_edges.py`, `concat_paced.py`, `asr_chunks_ep.py` (`_home\run_fix024.ps1`, `run_asr2.ps1`). |
| voxcpm | `D:\AI\envs\voxcpm` | same 3.11.16 base | voxcpm, funasr, torch, torchaudio, transformers, librosa, inflect, rapidfuzz | TTS: `lab\tts_jobs2.py`, `lab\drive2.py`. |
| nlp | `D:\AI\envs\nlp` | same 3.11.16 base | none of the packages searched for (empty match) | UNVERIFIED: purpose (no script found that names it; not investigated further). |
| restore | `D:\AI\envs\restore` | uv 3.10.21 | basicsr, gfpgan, realesrgan, cv2, torch | Portrait restoration (GFPGAN); inferred from the packages and from NOTES/STATUS-C ("restored portrait C, GFPGAN v1.4"); UNVERIFIED which script calls it. |

Older environments still on disk (history, not for new work): `D:\Claude\Assets\Diary\venv\face` (workstream B/C Python with Pillow/requests), `D:\Claude\Assets\Diary\python` (bundled uv Python 3.11, also the base of three envs above, so do not delete), and `D:\Claude\Assets\Diary\lab\env-chatterbox|env-ditto|env-moss|env-score|env-voxcpm` (lab-era uv environments, about 26 GB per LAB-LOG; excluded from backups). Pipeline scripts must call the `D:\AI\envs\<name>\Scripts\python.exe` path explicitly; nothing is on the system PATH (NOTES 2026-11-11).

ffmpeg: `D:\Claude\Assets\Diary\bin\ffmpeg.exe` (+ffprobe, ffplay) exists; `run_ep_video.ps1` instead appends the WinGet build `...\WinGet\Packages\Gyan.FFmpeg_...\ffmpeg-9.0.2-full_build\bin` to `PATH` (script text). UNVERIFIED: which of the two the Python compositor ends up calling when both exist.

Use a given env for what it is installed for: running Whisper under `ditto` or a Ditto script under `score` fails on missing packages (NOTES 2026-12-04).

## 3. Environment variables

None of these is set persistently (checked: process scope empty in this shell; user scope `HOME`, `PYTHONUTF8`, `DJV_FONT`, `ANCHORS` all empty). They are set at the top of each runner script.

| Variable | Value used | Why | Where set |
|---|---|---|---|
| `HOME` | `D:\Claude\_home` | Python scripts build paths as `$HOME/mnt/Projects--Diary` and `$HOME/mnt/Assets--Diary`; on Windows these are NTFS junctions in `D:\Claude\_home\mnt\` pointing to `D:\Claude\Projects\Diary` and `D:\Claude\Assets\Diary` (verified with `LinkType`/`Target`). Scripts using it: `mk_config_ep.py`, `mk_flow_ep.py`, `mk_flow_text_ep.py`, `mk_partition*.py`, `mk_storyboards.py`, `preflight_episode.py`, `fill_storyboard_times.py`, `lab\check_episode.py`, and the `_home\*.py` helpers. `tools\epaths.py` does NOT need it on Windows (`os.name == "nt"` uses `D:/Claude/...` directly); `mk_pages_ep.py` defaults it to `D:/Claude/_home`. | `$env:HOME='D:\Claude\_home'` at the top of `_home\run_*.ps1` and in `lab\video\ep1\run_ep_video.ps1` (line 3). |
| `PYTHONUTF8` | `1` | Python under PowerShell otherwise uses the ANSI code page; breaks non-ASCII (Polish) text I/O. NOTES 2026-12-05: "Python under PowerShell needs PYTHONUTF8=1". | Same runner scripts; `start.ps1` for the status tools. `run_ep_video.ps1` also sets `PYTHONIOENCODING=utf-8`. |
| `DJV_FONT` | `D:\Claude\Assets\Diary\lab\fonts\DejaVuSerif.ttf` (file exists) | Font for on-screen text/captions in the compositor (`gen_subs_ep.py`, `build_episode.py`, `mk_flow_ep.py` execs it). Without it subtitle/overlay rendering fails (NOTES 2026-12-05: "gen_subs_ep.py needs DJV_FONT set"). | Runner scripts; `run_ep_video.ps1` sets it to `$A\lab\fonts\DejaVuSerif.ttf`. |
| `ANCHORS` | unset by default; `"chunkid=start_seconds;chunkid=start_seconds"` to pin chunks | Read only by `lab\concat_paced.py`: chunks listed keep their old start time so already lip-synced audio does not move after a chunk edit (frame-quantized values, NOTES 2026-12-04). Runner scripts that rebuild a master from scratch run `Remove-Item Env:\ANCHORS -ErrorAction SilentlyContinue` first so a stale value cannot leak (`run_fix024.ps1`, `run_en_reconcat.ps1`, `run_concat.ps1`, ...). | Set explicitly in the specific script that needs it, never globally. |
| `HF_HOME` | `D:\Claude\Assets\Diary\lab\hf` (24 GB cache) | Whisper/HF model cache for ASR runs. | `_home\run_asr2.ps1`. |
| `DIARY_EVENTS` | optional path | Alternate events file for `emit.py`/`emit.ps1`. | Not set anywhere. |

Rule: any new runner script must set `HOME`, `PYTHONUTF8` (and `DJV_FONT` if it renders text) itself, and use the explicit env python path.

## 4. Directory layout

Three roots under `D:\Claude`, plus scratch and backup folders.

| Root | Contents | Kind |
|---|---|---|
| `D:\Claude\Projects\Diary\` | The project: docs, specs, series control files, code in `tools\`, the status dashboard, episode folders, text sources. Git repository (branch `main`, remote `origin` = github `jastrzebskij-sudo/diary-journals`). | Mostly code and docs; `Episodes\NN-Title\` holds data and work files. |
| `D:\Claude\Assets\Diary\` | Heavy assets and the production code that lives with them: `lab\` (TTS/Ditto/compositor scripts, per-model envs, `hf` cache, `ditto-talkinghead`, `jobs`, `out`, `refs`, `video`), `python\` (bundled 3.11), `bin\` (ffmpeg), `venv\face`, `models\`, `music\`, `newsreel\`, `Notebook2\`, `research-B2/B3`, `review\`, `face\`, `lipsync\`, `tts\`, `tmp\`, `_backup_2026-11-26`. | Mixed: `lab\*.py` and `lab\video\ep1\*` are production code; `hf`, `env-*`, checkpoints, outputs are data/cache. Not in git. |
| `D:\Claude\_home\` | The `HOME` directory and the scratch/ops area: 17 `.ps1` files (15 of them named `run_*.ps1`: runner and chain scripts), about 87 one-off `*.py` patch/check helpers (`fixok_any.py`, `cut_yes.py`, `stray_scan.py`, `remap_pages_v11.py`, ...), 112 `.log`, 16 `.json`, flag files (`*_done.txt`), the two junctions in `mnt\`, backups of flow files (`flow_bak_*`). | Scratch. Not in git. Contains important operational logs (Ditto stdout, chain logs). |
| Other projects | `D:\Claude\Projects\` also holds Elite, Hive, HomeLab, Household, Hub, ... unrelated to Diary. The NAS mirror copies all of `D:\Claude`. | Out of scope. |

Inside `Projects\Diary\` (current, after the 2026-12-05 restructure; `Episodes\README.md`, `tools\epaths.py`):

- `Episodes\NN-Title\` : `Episode-NN_storyboard.md`, `_config.json`, `_photos.json`, `_EN|PL_chunks.json`, `_EN|PL_flow.md`, `_prereqs.json`, `_retro.md`; `text\`, `images\`, `clips\`, `music\`, `audio\{jobs,refs,mp3}` (voice job files, per-chunk audio, 48 kHz masters, manifests), `work\{video,compose,logs,config-backups}` (Ditto segment dirs, compose chunks and candidate, logs), `FINAL\` (release mp4s, subtitles, descriptions).
- `Episodes\_series\` : series control files (`partition.json` scope source, `Decision-Log.md`, `Lessons-Learned.md`, `Prereq-Template.json`, generated `00-Series-Overview.md`, flags, restructure map, backups).
- `tools\` : project scripts (`mk_*`, `a_*`, `b_*`, `c_*`, `verify_loop.py`, `trim_edges.py`, `preflight_episode.py`, `epaths.py`, `backup.ps1`, `snapshot.ps1`), `tools\status\` (dashboard code).
- `status\` : dashboard web root (`index.html`, `status.json`, `events.jsonl`, `open-items.md`).
- `Process\` : the reference docs (this file).
- `pipeline\`, `prompts\` : retired brokkr-era orchestration and sub-agent prompts (see Process\09).
- Data/source trees: `Images\` (scans, git-ignored), `Archival-Images\` (git-ignored), `Notebook2\`, `Lexicon\`, `Text\`, `Review\`, `Publish\`, `FaceTest\`, `Diary-*.txt` source texts.
- Backup/scratch folders at the project root: `_backup-2026-11-30\`, `_archive\`, `_to_delete\` (all git-ignored where listed in `.gitignore`: `_archive/`). Also `D:\Claude\_backup_2026-12-05_pre-restructure` (53.7 GB measured), `Episodes\_series\_backup-*`, `_storyboards-backup-*`, `_superseded-finals`.

Per-run data volume example: `Episodes\02-Winter-Quarters` is 25.3 GB (measured).

## 5. Backups and git

### Scripts

| Script | What it does (from source) |
|---|---|
| `tools\backup.ps1 -Message "..." [-NoPush] [-SkipNas] [-SkipBrokkr] [-Full]` (`backup.cmd` wrapper) | In `D:\Claude\Projects\Diary`: `git add -A`; if anything staged, `git commit` (message plus Co-Authored-By trailers); then robocopy `D:\Claude` to `X:\Journals-Project\D-Claude` with `/E /XO /MT:8` (write-only: no `/MIR`, nothing deleted; excludes `__pycache__`, `.venv`, `lab\hf`, `env-*`, `lab\ditto-talkinghead\checkpoints`); then a tar-over-ssh incremental copy of `D:\Claude` to `~/diary-backup/D-Claude` on `brokkr-agent` (stamp file `D:\Claude\.backup-brokkr.stamp`, `-Full` ignores it); then `git push origin main` unless `-NoPush`. Log: `tools\backup.log`. |
| `tools\snapshot.ps1 [-Message] [-Retries 6] [-DelaySeconds 3]` (`snapshot.cmd` wrapper) | `git add -A` and a LOCAL commit only, never pushes; retries while `.git\index.lock` exists; never deletes a lock. |

Both commit EVERYTHING not ignored (`git add -A`). That includes `status\status.json`, `events.jsonl`, `tools\status\collector.pid`, `collector_state.json` (only `*.log` is ignored among the status files, `git check-ignore`). UNVERIFIED: whether Jim wants those tracked.

### State on 2026-12-08 (verified)

- Last commit `533aeaa` "milestone: Ep1 PL audio v3 locked ..." dated 2026-11-16T23:52:24-05:00, 0 commits ahead of `origin/main` (so the remote has it).
- Uncommitted work since then: 295 `git status --porcelain` entries (121 untracked paths incl. `Process/`, `status/`, `tools/status/`, new `Episodes\*` files; 166 deletions from the 2026-12-05 restructure; 8 modified). So the git history does not contain the restructure, Ep2, the dashboard or anything else of the last three weeks.
- `backup.log` last entry 2026-11-16 23:53; `.backup-brokkr.stamp` = 2026-11-16 23:51:23. NAS directory `X:\Journals-Project\D-Claude` exists (directory timestamp 2026-11-14; directory mtime is not proof of file freshness). So no scripted milestone backup, NAS mirror or brokkr copy has been logged for three weeks. The only recent safety copies found are manual folder copies: `D:\Claude\_backup_2026-12-05_pre-restructure` (53.7 GB, NOTES says "verified full backup") and `_backup-2026-11-30`, `Assets\Diary\_backup_2026-11-26`. UNVERIFIED: whether NAS files newer than 2026-11-16 exist.
- `core.autocrlf=false` (verified), git user.name `Claude (workstream C)`.
- `.gitignore` excludes media (`*.wav *.mp3 *.mp4 *.png *.jpg ...`), `**/audio/`, `**/render/`, `/Images/`, `/Archival-Images/`, `/Publish/`, `*.log`, `_archive/`, secrets patterns, `.venv`, `__pycache__`. Consequence: audio, FINAL mp4s and images are never in git; only the NAS/brokkr copies hold them.

Recommendation (not done, needs Jim): run `tools\backup.ps1 -Message "..."` after the Ep2 v11 / Ep3 chunk work settles, only when Jim asks (see section 10).

## 6. Logging conventions and locations

| Location | What | Notes |
|---|---|---|
| `Episodes\NN-Title\work\logs\` | Per-episode pipeline logs: `epNN_video_<lang>.log` (written by `run_ep_video.ps1` `lg`, lines like `20:29:09 en MUX DONE`), `epNN_chunk_<lang>.log` (build_episode stdout, appended), `ditto_epN_<lang>.log` (older Ditto logs), `epNN_run.log`, `asr_chunks_epNN.log` | Scanned by the status page for errors and as log tail. |
| `D:\Claude\_home\*.log` (112 files) | Logs of chain/runner scripts: `<name>.log` own progress via `lg()`, `*_tts.log`, `*_vl.log`, `*_concat.log`, `ditto_pl11.log` (Ditto stdout with the `dit:` tqdm lines), `vid_*.log/.err` (Start-Process redirects) | Used by the status page for liveness and Ditto progress, not for error scan. |
| `D:\Claude\_home\*_done.txt` / `v11_done.txt` | Done-flag files written at the end of a chain (for example `'V11DONE' | Out-File ...\v11_done.txt`) | Poll for existence. |
| `D:\Claude\Assets\Diary\lab\*.log`, `lab\out\...` | Lab-era logs and model outputs | History. |
| `tools\backup.log` | Backup runs | Git-ignored. |
| `tools\status\collector.log` | Collector start/cycle errors | Rotated at 500000 bytes. |
| `status\events.jsonl` | Dashboard events | See Process\05. |
| `Episodes\_series\Lessons-Learned.md`, `Decision-Log.md`, `NOTES.md` | Human records (lessons, decisions with reasons, dated notes) | Newest last in NOTES/Lessons, newest first in Decision-Log. |

Conventions seen in the runner scripts:

- Each chain script defines `function lg($m){ "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append "$H\<name>.log" }` for coarse progress, writes each step's output with `*> "$H\<step>.log"`, and finishes with a flag file such as `'FIX024DONE' | Out-File "$H\fix024_done.txt"`.
- Steps are logged with a time and the job's language; completion lines (`MUX DONE`, `ALLDONE`, `PROC EXIT`, `DONE`) are what the dashboard's completion-marker check looks for.
- Back up a file before patching it: `<name>.YYYY-MM-DD.bak` beside the file (seen throughout `tools\` and `lab\`). Snapshot flow files before regenerating them: `*.annotated-YYYY-MM-DD-*.md` (Lessons-Learned.md).
- NOTES.md is append-only, one dated line per durable decision; decisions with reasons go to `Decision-Log.md`.

## 7. PowerShell 5.1 pitfalls actually encountered

1. BOM. `Set-Content -Encoding utf8` and `Out-File -Encoding utf8` write a UTF-8 BOM in Windows PowerShell 5.1 (the tool description confirms "UTF-8 with BOM" for `>`/`Out-File`). A BOM breaks `json.load` and `plan.json` readers: "Never write JSON config with PowerShell `Set-Content -Encoding utf8`" (Lessons-Learned.md); NOTES 2026-12-04: "plan.json must be written WITHOUT a BOM". Use `[IO.File]::WriteAllText($path, $text, (New-Object Text.UTF8Encoding($false)))`. The collector reads JSON with `utf-8-sig` as a tolerance, other scripts may not.
2. UTF-16 from `*>`. `& python ... *> file.log` (and `>` in 5.1) writes UTF-16LE; the dashboard strips NULs; other readers see garbage. Prefer `Start-Process -RedirectStandardOutput/-RedirectStandardError`, or accept UTF-16 and read with `-Encoding Unicode`. Evidence: `_home\ditto_pl11.log` contains NUL bytes.
3. File locks from pipelines. `... | Add-Content` / `*> file` hold the log open for the whole run; a reader using `[IO.File]::ReadAllBytes` fails with "being used by another process" (seen 2026-12-08 on `ditto_pl11.log`). Open with `FileStream(..., 'Open','Read','ReadWrite')` for a shared read (PRODUCTION-GUIDE.md, LAB-LOG.md line 154).
4. CRLF. Generated text from PowerShell is CRLF; git has `core.autocrlf=false` and commits bytes as they are; Python reading with `utf-8` keeps `\r`. Collector and page code strip `\r`. Write with explicit "`n" when a Linux/Python reader is picky.
5. No ternary / `??` / `&&` / `||` in 5.1. Use `if/else`, or `$x = if ($c) { 'a' } else { 'b' }`; chain with `A; if ($?) { B }`.
6. Case-insensitive variables: `$P = $p` (NOTES 2026-12-05). Do not rely on case to separate two variables.
7. Native stderr: `2>&1` on a native exe wraps lines in ErrorRecords and flips `$?`. Redirect to a file instead.
8. Quoting in ssh/robocopy from PowerShell: never pass double-quoted arguments over ssh from PowerShell; use script files with scp (NOTES 2026-11-11). `backup.ps1` builds the tar|ssh pipeline as a string and runs it via `cmd /c` for that reason.
9. Arrays and segment lists: `@($plan.segs).Count` is required (a single segment otherwise has no `.Count`; this made `run_ep_video.ps1` join 1 of 5 Ditto segments on 2026-12-03).
10. Detached jobs: processes started from a tool call that ends can die with the call (NOTES 2026-12-03). Use `Start-Process powershell -File x.ps1 -WindowStyle Hidden` (`-NoProfile`), as `run_v11.ps1` does for compose, and write a log + done flag.
11. Foreground tool time limits. Sources disagree: NOTES.md/PIPELINE-TTS.md say device calls time out at about 80 s; Lessons-Learned.md says the PowerShell tool caps at about 140 s; PRODUCTION-GUIDE.md says device_bash 180 s and PowerShell 600 s; this session's PowerShell tool states a 120 s default and 600 s maximum. UNVERIFIED which value applies to a given tool on a given day: keep foreground commands under about 60-80 s and use background jobs for anything longer.
12. `Get-ChildItem -Recurse` over `Episodes\` or `lab\` is slow and I/O-heavy while a render runs; scope it narrowly.
13. `ConvertFrom-Json` returns PSCustomObject (no `-AsHashtable`); `ConvertTo-Json` escapes non-ASCII (`\uXXXX`) and `<`/`>`/`'` in 5.1 (known behaviour, not tested here); `emit.ps1` uses `-Compress`.
14. Execution policy: run runners as `powershell -NoProfile -File x.ps1` (or `-ExecutionPolicy Bypass` as `backup.cmd`/`snapshot.cmd` do).

## 8. Running long jobs in the background and polling

Standard pattern (BUILD-EPISODE.md, `_home\run_v11.ps1`, PRODUCTION-GUIDE.md):

1. Write a runner `.ps1` in `D:\Claude\_home` that sets the env vars (section 3), logs with `lg()`, and writes a done flag at the end.
2. Start it detached: `Start-Process powershell -ArgumentList '-NoProfile','-File','D:\Claude\_home\run_x.ps1' -WindowStyle Hidden` (never run a pipeline step in the foreground of a tool call).
3. Poll cheaply: flag file existence, `Get-Process`/`Get-CimInstance` command lines, log mtimes, `status\status.json`. Do not poll in tight loops and keep each poll under the tool time limit.
4. Arm a time-based check-in before ending a turn: BUILD-EPISODE.md requires `send_later` about every 20 minutes and says when the next one is; "If no check-in is armed, Claude must not say work 'will proceed'". In this environment `send_later` delivers back into the same session; `create_trigger` starts fresh sessions (do not use it for follow-ups of the same chat).
5. The dashboard (Process\05) is the cheaper polling surface: it already tells what runs, with evidence, without tokens.
6. Remember the Ditto/compose chain waits: `run_ep_video.ps1` waits (sleep 60 s loops) for the Ditto segments and the `PROC EXIT` marker in `work\logs\ditto_epN_<lang>.log`; `run_v11.ps1` waits for the candidate mp4 with `Start-Sleep 60`. These waits look idle to the dashboard (Process\05 section 16 item 5).

## 9. GPU sharing (TTS + Ditto)

Observed 2026-12-08 on the RTX 4080 SUPER (16376 MB): while Ditto (Ep2 PL v11, segment 0) ran together with Ep3 PL TTS and the verify step, `nvidia-smi` showed 15774-15821 MB used and 100 % utilization, and Ditto progressed at 37-39 s per step. In `_home\ditto_pl11.log` the step time then fell within seconds (36 s/it at step 68, 27, 20, 15.6, 12, 9.8, 8.1, 7.1 s/it at steps 69-75), and `nvidia-smi` shortly afterwards read 28 % and 5155 MB used. `Process\07-Debugging-Playbook.md` records normal Ditto at about 4.5 s/step and attributes the slowdown to VRAM exhaustion by running Ditto and TTS/Whisper together; `Episodes\_series\Lessons-Learned.md` has the matching section "GPU VRAM contention (Ditto + TTS)". Earlier logs support a contention effect: Ep2 PL v10 segment 3 rendered at 12.76x audio duration (`ditto_pl2.log`, 5259 s for 412 s of audio) versus 3.21x for an EN v10 segment (`ditto_en2.log`, 621 s for 194 s). UNVERIFIED: that the speed recovery at steps 69-75 was caused by the TTS job finishing (the TTS process was not observed ending).

Rules that follow (also in Process\07):

- Do not run TTS, Whisper checks or retries while Ditto renders; schedule them for when Ditto is idle (for example during the compose phase, which is CPU/ffmpeg work).
- Check `nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader` before starting a GPU job; treat more than about 10 GB used as "another heavy job is resident".
- A job at 100 % GPU with no new output is not necessarily hung; the dashboard's `ok` verdict counts GPU load as a sign of life, so judge by the step/chunk rate (Process\05 section 10).
- Windows desktop output also uses this GPU (from Jim's stored notes, not re-verified: loki depends on this GPU for video output); avoid pushing VRAM to the limit.

## 10. Git and change policy

- Do not commit, push, branch or run `tools\backup.ps1` / `tools\snapshot.ps1` unless Jim asks. Both scripts commit everything not ignored. (Standing rule for this environment: commit or push only when the user asks; the scripts themselves commit without prompting.)
- When a commit is explicitly requested, use the attribution trailer the session specifies.
- Never delete: backups, `_to_delete\`, `_archive\`, `.bak` files, `FINAL\_v*-pre-*` folders. Archive instead (`_vNN`).
- Before changing a script: write `<file>.YYYY-MM-DD.bak` beside it. Before regenerating flow files: snapshot them. Before new compose versions: archive `work\compose\seg_*.mp4` to `_vNN`.
- Doc conflict: NOTES.md 2026-11-11 says the repo "is local only (remote origin added, no push)"; `backup.ps1` pushes and `backup.log` shows a push to github on 2026-11-16. Code wins: pushing happens whenever `backup.ps1` runs without `-NoPush`.

## 11. Disk and space (verified 2026-12-08)

- D: total 953.9 GiB (1024.2 GB), free 687.9 GiB (738.6 GB, matches `status.json`). C: free 574.7 GiB of about 1861 GiB used+free. G: 7.4 GiB free. X:/M: are NAS shares (1383 GiB free).
- The dashboard turns the disk meter red below 50 GB free.
- Large items: `Episodes\02-Winter-Quarters` 25.3 GB; `lab\video` 8.4 GB; `lab\hf` (HF cache) 24 GB; `lab\out` about 1 GB; `D:\Claude\_backup_2026-12-05_pre-restructure` 53.7 GB; `Diary-images.zip` 112.7 MB and `Slideshow.pptx` 119 MB in the project root; the five `lab\env-*` venvs about 26 GB (LAB-LOG.md figure, not re-measured). Whole-tree size of `D:\Claude` not measured (I/O heavy while renders run).
- Each episode adds roughly 25 GB (Ep2 as the example) of audio, Ditto segments and compose chunks for 19 episodes: plan about 475 GB if all stay on disk (extrapolation from one episode: UNVERIFIED). Ep1 was cleaned/archived differently and Ep2 is still being rebuilt, so the figure is an upper-bound estimate.
- Compose chunks and old Ditto segment dirs per version (`ep02_pl_v1/v7/v9/v10/v11_C_segs`) accumulate; archive/delete only with Jim's approval and after the FINAL is accepted.

## 12. Conflicts and unverified items

Conflicts between docs and what was verified:
1. NOTES.md says git is "local only, no push"; `backup.ps1` and `backup.log` show pushes to `origin`.
2. Tool time limit stated as 80 s, 140 s, 180 s, 600 s in different docs (section 7 item 11).

UNVERIFIED items in this file: brokkr reachability (section 1), 64 GB RAM today (section 1), purpose of env `nlp` (section 2), which script uses env `restore` (section 2), which ffmpeg the compositor uses (section 2), tracking policy for `status\` files in git (section 5), NAS content newer than 2026-11-16 (section 5), which foreground tool limit applies (section 7), cause of the Ditto speed recovery (section 9), 475 GB disk extrapolation (section 11). Count: 10. Doc-vs-code/doc-vs-doc conflicts: 2.
