# 04b - Tooling: finished audio master to released episode (Ditto, compositor, subtitles, descriptions, FINAL)

Last verified: 2026-12-08 against the code and data on disk (Ep2 v11 state: PL v11 Ditto running, nothing composed yet for v11).
Method: every statement below was checked in the named source or data file. Existing docs (BUILD-EPISODE.md, PIPELINE-SPEC.md, PRODUCTION-SPEC.md, PRODUCTION-GUIDE.md, HANDOFF-EP1-BUILD.md, EP1-EP2-CODE-COMPLETE.md, MAKING-OF.md, NOTES.md, Episodes\_series\*.md, Episode-02_retro.md) were used as leads only. Where they disagree with code, code wins and the disagreement is listed in section 19. Anything not confirmed is marked `UNVERIFIED:` and collected in section 20. Evidence from logs is cited by file name.

Scope: from "audio master exists" (`audio\ep02_{l}_{VER}_manifest.json` + `_48k.wav` for both languages) to "episode released in FINAL\". Voice/TTS/concat are covered elsewhere (04a). Code paths abbreviated: `lab` = `D:\Claude\Assets\Diary\lab`, `tools` = `D:\Claude\Projects\Diary\tools`, `ep1` = `lab\video\ep1`, `H` = `D:\Claude\_home`, `ED` = `D:\Claude\Projects\Diary\Episodes\NN-Title`.

---

## 1. Environment and invocation conventions (verified)

| Item | Value | Source |
|---|---|---|
| General / Ditto / compositor Python | `D:\AI\envs\ditto\Scripts\python.exe` | run_ep_video.ps1:6, run_pl_v10.ps1:2 |
| Whisper / concat / verify Python | `D:\AI\envs\score\Scripts\python.exe` | run_pl_v10.ps1:2 |
| TTS Python | `D:\AI\envs\voxcpm\Scripts\python.exe` | run_pl_v10.ps1:2 |
| Ditto checkout and weights | `lab\ditto-talkinghead`, loaded as `.\checkpoints\ditto_cfg\v0.4_hubert_cfg_pytorch.pkl` + `.\checkpoints\ditto_pytorch` (file exists) | ditto_run2.py (SDK load) |
| Avatar source image | `lab\src\bust_C.png` (exists) | ditto_run2.py |
| Fonts | `lab\fonts\DejaVuSerif.ttf`, passed as env `DJV_FONT` (build_episode defaults to a Linux path if unset) | build_episode.py (DJV) |
| HOME | Must be `D:\Claude\_home`. build_episode.py, gen_subs_ep.py, check_episode.py, fill_storyboard_times.py, mk_config_ep.py read `$HOME\mnt\Projects--Diary` and `$HOME\mnt\Assets--Diary`; both are NTFS junctions to `D:\Claude\Projects\Diary` and `D:\Claude\Assets\Diary` (verified with Get-ChildItem LinkType) | build_episode.py line 7, `D:\Claude\_home\mnt` |
| `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8` | Required under PowerShell (NOTES 2026-12-05 gotcha; set in every chain script) | run_ep_video.ps1:4 |
| ffmpeg | WinGet Gyan build: `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe` (ffmpeg 9.0.2 full build found). run_ep_video.ps1 appends that bin dir to PATH; ditto_plan2.py globs it directly; `inference.py:59` shells out to bare `ffmpeg`; check_episode.py uses bare `ffprobe`/`ffmpeg` | run_ep_video.ps1:5, ditto_plan2.py, inference.py:59, check_episode.py |
| Path helper | `tools\epaths.py` (`E.audio/video/compose/logs/final/config/photos/chunks/refs/text/res`). `E.res(p)`: a config path starting `Episodes/` is relative to the project, anything else to the assets root | epaths.py |
| Detached execution | Anything that must outlive a turn runs as a Windows process (`Start-Process powershell -File ...`), not from a Linux-VM bash call | BUILD-EPISODE.md Phase 3 (consistent with chain scripts) |
| Log encoding trap | PowerShell 5.1 `*>` writes UTF-16 logs; `Out-File -Encoding utf8` writes UTF-8 with BOM; ripgrep (Grep tool) returned zero hits for the string `PROC EXIT` in `work\logs` although a PowerShell regex over `[IO.File]::ReadAllText` finds it. Read logs with `[IO.File]::ReadAllText` / `StreamReader` (the writer holds them open: use `[IO.File]::Open(path,'Open','Read','ReadWrite')`) | Lessons-Learned.md 2026-12-08; verified in this session |

Naming key used everywhere: `TAG = ep{NN}_{lang}_{VER}` (e.g. `ep02_pl_v11`), `lang` in lower case, `VER` like `v11`.

---

## 2. Stage-by-stage input/output table

| # | Stage | Command / script | Inputs | Outputs | Done when / gate |
|--:|---|---|---|---|---|
| 0 | Audio master (from 04a) | `concat_paced.py` (+ `asr_chunks_ep.py`) | `audio\jobs\ep02_{l}2.json`, chunk wavs | `audio\ep02_{l}_{VER}_48k.wav`, `audio\ep02_{l}_{VER}_manifest.json` (list of `{id,start,end,text}`), `Episode-02_{L}_chunks.json` refreshed by ASR | manifest chunk count equals chunks.json rows (needed by scroll=chars) |
| 1 | Config | `tools\mk_config_ep.py EP EN_VER PL_VER [dates]` (new episodes) or hand edit | manifests, `Episodes\_series\partition.json`, `Episode-NN_photos.json`, Ep1 config (defaults) | `Episode-NN_config.json` (+ `.bak` beside it) | json.load works; `version` equals the audio version of BOTH languages |
| 2 | Page map | `tools\mk_pages_ep.py EP PLVER FIRST LAST [--ink-end X]` / `_home\remap_pages_vNN.py` | PL manifest, `Archival-Images\nb1\nb1-page-map.csv` | `work\compose\pages_pl.json` (`.bak` beside it) | every page matched (script reports INTERPOLATED pages) |
| 3 | Segment plan | `lab\ditto_plan2.py EP VER LANG [target_s=300]` | manifest + `_48k.wav` | `audio\refs\{TAG}_seg{k}.wav`, `work\video\{TAG}_C_segs\plan.json` | plan.json printed; first bytes not a BOM |
| 4 | Lipsync | `lab\ditto_run2.py EP VER LANG k...` | plan.json, refs wavs, `bust_C.png` | `work\video\{TAG}_C_segs\seg{k}.mp4` (+ leftover `seg{k}.mp4.tmp.mp4`), log line `DONE ...`, `ALLDONE` | all seg files > 100000 bytes |
| 5 | Compose runner | `lab\video\ep1\run_ep_video.ps1 -EP n -VER v -L l -PLDV v` | seg files, config, manifests, pages, music, openers | `work\video\{TAG}_ditto_C.mp4`, `work\compose\seg_{l}_NN.mp4` (100 s chunks), `ep02_{l}_audio.wav`, `ep02_{l}_video.mp4`, `ep02_{l}_candidate.mp4`, `concat_{l}.txt`; logs `work\logs\ep02_video_{l}.log`, `ep02_chunk_{l}.log` | log line `MUX DONE` |
| 6 | Candidate review (Gate 3) | Jim watches | candidate mp4 | accept or new version | human |
| 7 | Subtitles | `lab\video\ep1\gen_subs_ep.py EP VER LANG` (run for `en` and `pl`) | manifests, `text\script-EN.txt`, `script-PL.txt`, config | `FINAL\subtitles\Episode-NN_{L}-video.{en,pl}.srt`, `transcript-{EN,PL}.txt` | `check_episode.py NN subs` |
| 8 | Descriptions | `tools\mk_desc_ep.py N` (Ep2-specific) | native SRTs in FINAL\subtitles | `FINAL\description-EN.txt`, `description-PL.txt` | `check_episode.py NN package` |
| 9 | Release copy | manual (no script found) | candidate mp4s | `FINAL\Episode-NN_EN_<Title>.mp4`, `FINAL\Episode-NN_PL_<Title>.mp4`; previous files to `FINAL\_vX-DATE-note\` | `check_episode.py NN` |
| 10 | Storyboard times | `tools\fill_storyboard_times.py N` | FINAL SRTs, storyboard table, `Text\{EN,PL}\P-N.txt` | rewrites `Episode-NN_storyboard.md` columns Start EN / Start PL | n pages printed |
| 11 | Bookkeeping | NOTES.md line, Production-Tracker.csv, Rights-Register.md, README.md | | | see section 13 |

---

## 3. Data contracts

### 3.1 manifest (`audio\ep02_{l}_{VER}_manifest.json`)
List of objects with keys `id,start,end,text` (verified: PL v11 107 entries ending 1278.19 s, EN v11 128 entries ending 1402.30 s). Chunk ids are stable across versions (`e02pl071`, `e02pl105` ...). `remap_pages_vNN.py` asserts the id lists of old and new manifest are identical.

### 3.2 plan.json (`work\video\{TAG}_C_segs\plan.json`)
`{"lang":"pl","total":1296.65,"segs":[{"k":0,"start":0.0,"end":307.92,"dur":307.92,"wav":"...\\audio\\refs\\ep02_pl_v10_seg0.wav"}, ...]}` (real file: ep02_pl_v10_C_segs\plan.json). Written by ditto_plan2.py with Python `json.dump` (no BOM). Must stay BOM-free: ditto_run2.py does `json.load(open(plan))` with no encoding argument (see failure mode F1).

### 3.3 Config `Episode-NN_config.json` (schema as read by build_episode.py and seen in Ep2/Ep1)
| Key | Meaning | Read in |
|---|---|---|
| `ep`, `version` | `VER = C["version"]` drives EVERY versioned filename (manifests of both languages, ditto_C.mp4) | build_episode.py top |
| `O` | master time (s) at which speech starts. Ep2 = 45.0 | |
| `opener_len` | opener duration; if `O > opener_len`: 1.0 s black (`lead_black`, default 1.0) then still portrait held until O (0.4 s fade-up). Ep2: opener 43.0 + 2 = 45.0. Missing in Ep1 (then `OP = O`, no black/hold) | build_episode.py (OP, BLK) |
| `opener`, `opener_en`, `opener_pl` | opener mp4 (`E.res`); `opener_<L>` wins over `opener` | build_episode.py (OPEN) |
| `opener_audio` | present in Ep1 and Ep2 configs but NOT read anywhere in build_episode.py (grep count 0). Opener audio is taken from the opener mp4 itself | verified by grep |
| `outdir` | chunk/audio/candidate folder, `E.res`-resolved. Ep2: `Episodes/02-Winter-Quarters/work/compose` | |
| `pages` | page map json. Ep2: `.../work/compose/pages_pl.json` | |
| `notebook` | `Archival-Images/nb1` (page scans `_work\sNNN.jpg`, `nb1-photos.csv`) | |
| `zoom` | `{cameo:1.4, tight:1.9}` | |
| `anchors` | pairs `[en_chunk_idx, pl_chunk_idx]`; Ep2 has 40 pairs, last `[127,106]`; code appends `(len(EN),len(PL))` | |
| `pauses` | `[{en,pl,len,kind?,split?{en,pl}}]` (sentence index per language, hold length s, `kind` default `beat`, `chapter` fades video/avatar/cards). Ep2: empty. Ep1: 3 (two beats of 4.0 s, one chapter of 6.4 s) | |
| `images` | `{key:{file,crop,en,pl,rotate}}`; `file` is project-relative (prefix `P/`), `crop` is a PIL box or null; `en`/`pl` are the on-card captions | |
| `events` | `[{key,en:[a,b],pl:[a,b],pause?}]`: show image `key` from start of chunk `a` to end of chunk `b` (+0.2 s) in the language's OWN chunk numbering; `pause` = beat index to hold until the end of that pause | |
| `closeups` | `[{en:[a,b],pl:[a,b]}]` forces tight zoom (1.9) from 0.3 s before to 0.3 s after. Ep2: empty | |
| `tears` | Ep1 only: `{pause,key,closeup}` IWM card during a pause with dimmed backdrop | |
| `last` | `{en,pl}` last chunk index of the episode (cut point). Ep1: `{en:107,pl:86}`. Absent in Ep2 (uses `len(S)-1`) | |
| `title_lines`, `title_box` | lower-third text `[[text,size,[r,g,b]]]` per language, shown O+6 .. O+16 s | |
| `credit_lines` | end-credit text block | |
| `music` | `{xf, tracks{key:path}, cues[{en:[a,b],tracks[],fade_in,fade_out,gain?,filter?,level?,start_shift?,end_shift?,start_after_pause?,end_after_pause?}]}`; track paths are assets-root relative (`music/beds/...`) | |
| `scroll` | `"chars"` = page scroll follows spoken character position; absent = linear in time. Ep2 uses `chars` | |
| `note` | free text change log | |

### 3.4 pages_pl.json
Real Ep2 file: 14 entries `{pos,half,a,b,t}` (+ `ink_end` 0.36 on the last), from `13R` (t 0.0) to `20L` (t 1264.2). `a`/`b` = PL chunk range of the half page, `t` = start of chunk `a` in PL audio seconds (so it must be remapped whenever the PL audio changes, section 14). The same file serves EN: the compositor converts PL time to EN time (section 7.5).

### 3.5 photos.json
`Episode-02_photos.json` is only a SEED read by mk_config_ep.py (`E.photos`). The authoritative cues are `config.images` + `config.events`. For Ep2 they differ (photos.json: 5 photos with v7 indices such as ph4 `en:[93,93]`; config: 6 images, 9 events such as ph4 at 14, 19 and 87-89). Do not edit photos.json expecting a render change.

---

## 4. lab\ditto_plan2.py (segment planning)

Usage: `D:\AI\envs\ditto\Scripts\python.exe -u D:\Claude\Assets\Diary\lab\ditto_plan2.py 2 v11 pl [300]` (args `EP VER lang [target seconds, default 300.0]`). The older wrapper run_ditto2.ps1 runs it with the `score` Python; both work (stdlib + json + wave).

Behaviour (verified in code):
1. Loads `audio\{TAG}_manifest.json` and measures `{TAG}_48k.wav` length with `wave`.
2. `gaps` = midpoint and width of the silence between consecutive chunks (`next.start - prev.end`).
3. For k = 1, 2, ... while `k*target < total - 0.4*target`: look for gaps whose midpoint lies within +/-30 s of `k*target` and more than 60 s after the previous cut; pick the widest; round the cut to a 0.04 s multiple (one 25 fps frame). Last segment is therefore at least about 0.4*target long. If no candidate gap exists in the window, `max()` raises ValueError (empty sequence) and no plan is written (code-derived; not observed).
4. Writes one wav per segment with ffmpeg (`-ss start -t dur`, `pcm_s16le`; last segment has no `-t`) into `audio\refs\{TAG}_seg{k}.wav`.
5. Writes `work\video\{TAG}_C_segs\plan.json` (section 3.2) and prints each segment and `total`.

Real results: PL v11 = 4 segments (0-323.68, 323.68-570.28, 570.28-908.48, 908.48-1278.19); EN v10 = 5 segments (plan_en2.log). Cuts are in speech gaps and on frame boundaries, so the concatenated segments keep the 25 fps grid (inference).

Re-running plan for an existing version overwrites plan.json and the refs wavs but does not delete existing `seg{k}.mp4`, which ditto_run2 will then SKIP (section 5): archive or delete old segs first.

---

## 5. lab\ditto_run2.py (Ditto lipsync per segment)

Usage (chain scripts): `& $dp -u "$lab\ditto_run2.py" 2 v11 pl (0..($n-1)) *> "$H\ditto_pl11.log"` where `$n` is the plan's segment count. Args: `EP VER lang k [k ...]`.

Behaviour:
- Loads plan.json (no BOM allowed), chdirs into `lab\ditto-talkinghead`, builds `StreamSDK` once (`LOADED 5.8 s` seen; range 4.7-17.4 s across logs).
- For each k: if `seg{k}.mp4` exists and is > 100000 bytes: prints `SKIP seg{k}.mp4` and moves on. Otherwise seeds `random/numpy/torch` with 1024, calls `inference.run(SDK, wav, bust_C.png, out, {"setup_kwargs":{"sampling_timesteps":100}})`.
- `inference.run` writes `seg{k}.mp4.tmp.mp4` (video only) then runs `ffmpeg -loglevel error -y -i seg{k}.mp4.tmp.mp4 -i <refs wav> -map 0:v -map 1:a -c:v copy -c:a aac seg{k}.mp4` (inference.py:59). The `.tmp.mp4` file is never deleted (present for every segment in every `_C_segs` folder). Output is 1024x1024, 25 fps (check_episode ditto stage asserts this).
- Prints per segment: `DONE seg0.mp4 audio 307.92 s render 968.1 s 3.14 x; gpu peak GB 1.67 ; rss GB n/a` (`rss` is n/a because psutil is not installed in that env) and finally `ALLDONE`.
- Resumability: per segment only. A segment killed mid-render leaves no `seg{k}.mp4` (written last) and restarts from zero. A segment that finished is never redone unless its file is removed. There is no check that the existing seg matches the current audio: stale-by-same-version risk (F3).

Log formats (from `_home\ditto_en2.log`, `ditto_pl2.log`, `ditto_pl11.log`):
- Start-up noise: `python.exe : WARNING: Logging before InitGoogle() is written to STDERR` followed by a PowerShell `NativeCommandError` block (cosmetic), mediapipe `W0000 ... face_landmarker_graph.cc` warnings, `LOADED x s`.
- `==================== setup kwargs ====================` list (sampling_timesteps 100, max_size 1920, crop_scale 2.3, smo_k_s 13, overlap_v2 10, fix_kp_cond 1, ...).
- tqdm bars written with carriage returns, two interleaved bars: `writer: 10302it [1:27:36,  1.96it/s]` (frames written; 25 per audio second) and `dit: 108it [33:14,  4.40s/it]` followed by an ESC `[A` cursor-up code (diffusion windows; elapsed, seconds per iteration).
- The ffmpeg merge command line, the output path, then the `DONE` line.
- Progress probe that works while a job runs: read the log with a shared-read StreamReader and regex `dit: (\d+)it \[([\d:]+), +([\d.]+)s/it\]`.

GPU use: torch peak allocation 1.6-1.7 GB in every `DONE` line; nvidia-smi on 2026-12-08 showed 5264 MiB used of 16376 MiB (RTX 4080 SUPER) at 29 % utilisation during the PL v11 run. Lessons-Learned.md rule: one GPU job at a time (TTS/Whisper/verify must not overlap Ditto).

Typical timings (all from `DONE` lines):
| Run | Segment audio / render | Ratio | Source |
|---|---|---|---|
| Ep2 v1/v6 PL, EN | 277-316 s audio, 816-1207 s | 2.8-3.7x | work\logs\ditto_ep2_pl.log, ditto_ep2_en.log |
| v9 PL / EN | 288-362 s, 866-1086 s | 3.0 / 3.0-3.6x | _home\ditto_pl.log, ditto_en.log |
| v10 EN | 194-346 s, 621-1176 s | 3.2-4.1x | _home\ditto_en2.log |
| v10 PL seg0-2 | 268-308 s, 838-1216 s | 3.1-3.95x | _home\ditto_pl2.log |
| v10 PL seg3 | 412 s audio, 5259 s | 12.76x (GPU/VRAM contention with EN voice work) | _home\ditto_pl2.log, Lessons-Learned.md |
| v11 PL (running) | `dit` 36-58 s/it from about 17 min in, back to 4.4 s/it by iteration 106 | | _home\ditto_pl11.log |

Rule of thumb: about 3x audio duration when the GPU is otherwise idle (BUILD-EPISODE.md says 2.8x), i.e. 15-20 min per 5-minute segment, about 65-95 min per language per episode. Normal `dit` step 4.4-6.6 s/it. A step time above about 30 s/it means contention, not a hang. UNVERIFIED: the exact audio seconds covered by one `dit` iteration; the cause of the 36-58 s/it phase on 2026-12-08 (Lessons-Learned says VRAM full from a second GPU job; at the time of my nvidia-smi probe VRAM was only 5.2 GB used).

Legacy wrapper `lab\run_ditto2.ps1 EP VER LANG`: runs ditto_plan2.py (target 300) with the score Python, then `lab\env-ditto\Scripts\python.exe ditto_run2.py` for all segments, appends everything to `lab\ditto_ep{EP}_{LANG}.log` (UTF-8 with BOM, via `Out-File -Encoding utf8`) and finally appends `HH:mm:ss PROC EXIT`. The current chain scripts do not use it (they call the two python scripts directly and log to `_home`).

---

## 6. lab\video\ep1\run_ep_video.ps1 (compose runner)

Usage: `powershell -NoProfile -File D:\Claude\Assets\Diary\lab\video\ep1\run_ep_video.ps1 -EP 2 -VER v11 -L pl -PLDV v11`, normally started detached with `Start-Process powershell -ArgumentList '-NoProfile','-File',$rv,'-EP','2','-VER','v11','-L','pl','-PLDV','v11' -WindowStyle Hidden -RedirectStandardOutput ... -RedirectStandardError ...` BEFORE Ditto starts; it waits for Ditto.

Step by step (line numbers in run_ep_video.ps1):
1. L3-L9: resolves `ED` (first folder matching `NN-*`), `V = ED\work\video`, log `ED\work\logs\ep02_video_{L}.log`, sets HOME/PYTHONUTF8/DJV_FONT/PATH. `segdir` = `ep{NN}_pl_{PLDV}_C_segs` for PL, `ep{NN}_en_{VER}_C_segs` for EN. `out` = `ep{NN}_{L}_{VER}_ditto_C.mp4` (uses `-VER` for both languages). `-PLDV` defaults to `v1` (historic: Ep2 PL v1 Ditto reused with EN v6).
2. L10-L17: only if `out` does not exist: `n` = segment count from plan.json; loop every 60 s until every `seg{k}.mp4` exists with Length > 100000 AND the text of `work\logs\ditto_ep{EP}_{L}.log` contains `PROC EXIT`; then writes `concat.txt` (ascii) and `ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy out`; logs `ditto joined n=N`.
3. L18-L20: reads config with `-Encoding UTF8` (tolerates a BOM), derives `OUTD`, runs `build_episode.py EP L info` and takes the number after `TOTAL` (log line `total 1357.65`).
4. L21-L24: chunk loop `K=0; while (K*100 -lt tot-30)`: `t1 = tot` if `K*100+130 > tot` else `K*100+100` (so the last chunk is 30-130 s long: a tail under 30 s is merged into the previous chunk). Chunk name `seg_{L}_{KK}.mp4` in OUTD. If the file does not exist or is <= 50000 bytes it runs `build_episode.py EP L video T0 T1 name` appending to `ep02_chunk_{L}.log`; if still missing/small after the call it logs `CHUNK K FAILED` and `exit 1`. Otherwise logs `chunk K done`.
5. L25-L27: builds `ep02_{L}_audio.wav` only if absent (`audio` logged either way); ALWAYS runs `concat` and `mux`; logs `MUX DONE`.

Resumability and staleness (these are the dangerous parts):
- Ditto-join: skipped when `out` (the versioned `ditto_C.mp4`) already exists. To redo Ditto for the same version delete BOTH `seg*.mp4` and `{TAG}_ditto_C.mp4`.
- Chunks: reuse is by file name and size only (`seg_pl_03.mp4` > 50000 bytes = done). Names carry no version or content hash. A new version therefore silently reuses all old chunks unless they are moved out first (observed 2026-12-06: log lines `chunk 0 done ... chunk 12 done` all stamped 03:36:16 and 05:07:37; Episode-02_retro.md and NOTES 2026-12-06). Moving them is what `run_pl_v10.ps1`/`run_v11.ps1` do (section 14).
- Audio: reused if `ep02_{L}_audio.wav` exists. Audio depends on config, manifests and the Ditto audio, so it also must be archived on a version bump (`run_v11.ps1` moves it). Observed (intent UNVERIFIED): PL v10 second pass reused the audio wav from the first pass (log: `18:55:25 pl chunk 13 done` and `18:55:25 pl audio` in the same second) because pages (video-only) had changed.
- `concat` globs `seg_{L}_[0-9][0-9].mp4` in OUTD: a leftover chunk from an older, longer version would be joined too (code-derived; not observed).
- A chunk that crashed mid-render leaves a partial mp4 that may exceed 50000 bytes and be accepted (code-derived; UNVERIFIED that it occurred).
- Candidate: `mux` overwrites `ep02_{L}_candidate.mp4` each run (ffmpeg `-y`).
- The PROC EXIT gate is inert in the current chains: see F6.

Logs: `ep02_video_{L}.log` has `HH:mm:ss` only (no date) and is appended across runs, so several runs interleave in one file; `ep02_chunk_{L}.log` receives all stdout/stderr of build_episode (progress `frame 1500 / 2500` every 500 frames where the second number is the absolute end frame of the chunk, plus the harmless `Error submitting a packet to the muxer: Broken pipe` / `NativeCommandError` blocks that appear after every chunk when the Ditto-frame decoder ffmpeg is killed).

Timings (parsed from ep02_video_pl.log / ep02_video_en.log, last five runs each):
- Chunk 0 (opener decode is cheap): 100-128 s typical (167-186 s in two slower runs).
- Chunks 1..12, 100 s of video each: PL median 173-185 s (about 0.56 video-seconds per wall-second); EN median 146-157 s (about 0.66) in four runs, 177 s in one.
- Last short chunk: 50-130 s of video in 1.5-3 min.
- `audio` step about 6 s, `concat` 1-2 s, `mux` (loudnorm + AAC) 54-70 s.
- Whole compose: PL 1357.65 s of video took 18:15 -> 18:56 (41 min, v10); EN 1473.45 s took 19:49 -> 20:29 (40 min, v10).
Retro estimate "2.5 min per 100 s chunk" is right for EN, about 3 min for PL.

---

## 7. lab\video\ep1\build_episode.py (compositor)

Usage: `build_episode.py EP LANG MODE [T0 T1 NAME]` with `D:\AI\envs\ditto\Scripts\python.exe`, cwd `lab\video\ep1`, env from section 1.
| MODE | Effect |
|---|---|
| `info` | prints `TOTAL x D_END y CRED0 z`, pause starts, absence windows (`absn`), closeup windows, zoom knots, breath count. run_ep_video.ps1 parses the first `TOTAL` line |
| `video T0 T1 NAME` | renders master time T0..T1 s to `OUTD\NAME.mp4` (default name `ep02_{L}_video`, default range 0..TOTAL). 1280x720, 25 fps, libx264 veryfast crf 22, `noise=alls=6:allf=t` film grain. `OUTD_OVERRIDE` env redirects the output folder (test renders) |
| `audio` | builds `OUTD\ep02_{L}_audio.wav` (48 kHz stereo pcm_s16le) |
| `concat` | joins `seg_{L}_NN.mp4` in OUTD into `ep02_{L}_video.mp4` (`-c copy`) |
| `mux` | video + audio -> `ep02_{L}_candidate.mp4`: `-c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest` (single pass) |
| `none` (or any other) | loads everything and renders nothing. gen_subs_ep.py `exec`s the file with `none` to borrow `tm`, `PA`, `ANCH_RAW`... |

### 7.1 What it reads
`C = json.load(open(E.config(EP), encoding="utf-8"))` (no `utf-8-sig`: a BOM raises JSONDecodeError). `VER = C["version"]`. Ditto video `DIT = work\video\ep02_{L}_{VER}_ditto_C.mp4`. Manifests: `S` (this language), `SPL` and `SEN` (BOTH languages at version VER, always). So a config version bump requires both language manifests and the Ditto file of the language being rendered to exist under the new label (single-language change: copy the unchanged language's manifest, 48k wav and ditto_C under the new label, as was done for Ep2 PL v6 = copy of v1: identical 113962294-byte wavs, and use `-PLDV` for the segs folder).

### 7.2 Timeline (master time)
`tm(td)` = `O + td + sum(pause lengths whose position <= td)`. Pauses: per config `pauses[i][L]` = sentence index; position = `round((S[i].end+0.2)*25)/25`, or `S[i].start + split[L]` if `split` is given; `kind chapter` fades the video to black and brings the avatar back late (`bf()`), `beat` holds the last Ditto frame. `LAST` (config `last`) cuts the episode; `D_END = tm(S[LAST].end)`; credits start `CRED0 = D_END + 1.0`, last 13.0 s; `TOTAL = CRED0 + 13 + 2` (so Ep2 PL v10 TOTAL 1357.65, EN 1473.45, which equal the FINAL file durations 1357.64 / 1473.44 measured with ffprobe).

### 7.3 Opener, newsreel intro, outro
- Frames before `opener_len` come from the opener mp4 (ffmpeg decode, scaled to 1280x720 at 25 fps) and its audio is the first `opener_len` seconds of that mp4 (`dec_audio(OPEN, t=OP)`).
- Between opener end and `O`: `BLK` = 1.0 s black, then the portrait held still (fade-up 0.4 s), then speech: the "intro transition standard" of NOTES 2026-12-04. Intro-transition animation after O: avatar goes from a full-frame crop (cream background colour sampled from the first Ditto frame) to the oval cut-out on the left over 2.2 s.
- Ep2 openers are per language (`opener_en`/`opener_pl`), 43.000 s each, h264 1280x720 25 fps + AAC (ffprobe verified). They are static-image pans (Guardian headline) with a radio excerpt and a 3-line caption, built by `lab\mk_opener_ep02.ps1` (section 16). Ep1's opener is a newsreel (USHMM film bulletin, `O = 71.12`).
- There is NO outro or newsreel-outro code in build_episode.py (grep for `outro`, `newsreel`, `opener_audio` in build_episode.py: no hits except the opener handling above; elsewhere in lab only mk_opener_ep02.ps1, mk_newsreel_md.ps1 and a search-query script mention newsreel). The episode ends with the dark credits card (`credit_lines`, 13 s) and a 2 s hold, then a 1.5 s fade (`fo`). Series Overview lists "intro/outro candidates" but only intros are wired.

### 7.4 Photo events, cards, absence, zoom
- Each `events[]` entry becomes a card from `tm(S[a].start)` to `tm(S[b].end)+0.2` (or to the end of the referenced pause). Cards closer than 3.5 s are merged into one "absence" window: the avatar slides out (`absence()`, ramps 2.0 s in, 2.0 s out) and the page dims (`dim = 0.72 - 0.44*max(absence, card alpha)`). Card = image (optional crop/rotate), scaled to fit 1000x520, parchment frame, caption in the video language in DejaVu Serif (shrinks to 11 pt min), slow 3.5 % push-in.
- Event indices are in the video language's own chunk numbering (`rng()` picks `en` or `pl`). They are NOT converted automatically (Ep2 v7 EN cues were one chunk off; retro #1).
- Zoom: starts at 1.0; between events `fill()` inserts cameo moves (+3 s: ramp to `cameo` 1.4 over 9 s, hold 22 s, ramp out 8 s, 6 s gap) with "breath" lifts; `closeups` force `tight` 1.9. Easing is smoothstep. Zoom is applied by remapping the 1024x1024 Ditto frame (cy shifts toward the face as zoom grows).
- Music see 7.6. Title lower third O+6 .. O+16; credits as above.

### 7.5 Pages and how EN derives from PL
- `pages_pl.json` times are PL audio seconds. For PL: `ptimes[i] = tm(t_i)`. For EN: `td_for_seg(t_pl)` converts a PL time to an EN time through TEXT position: PL audio time -> cumulative PL character position (`cP`) -> interpolated through anchor pairs to an EN character position (`cE`) -> EN audio time. `ptimes = [O] + [tm(td_for_seg(t)) for pages[1:]] + [D_END+1]`.
- Page images: `{Projects}\{notebook}\_work\s{pos:03d}.jpg`, left or right half (`half` L/R), resized to 640 px wide, sepia-tinted, placed at x=610 of the 1280x720 frame; photo regions listed in `nb1-photos.csv` are zeroed in the "ink profile" so scrolling ignores them.
- Scroll modes: default = linear in time between the page's start and the next page's start (`ink` profile maps the fraction to a y offset); `"scroll":"chars"` = scroll follows `_char_pos(t)`, the cumulative character count of the PL `original` text (fallback `spoken`) from `Episode-NN_PL_chunks.json`, so scrolling tracks what has been spoken. If the chunks.json row count differs from the PL manifest the compositor prints `SCROLL: chunks.json rows N != manifest M -> time scroll` (or `SCROLL: unavailable ...`) and silently falls back to time scroll (verified Ep2: 107 rows = 107 manifest entries, so `chars` is active). `ink_end` on the last page scales the final fraction (Ep2: 0.36).
- Anchors for EN-from-PL: `config.anchors`, auto-built by mk_config_ep.py from the spoken dates of each language (first sentence of each date, matched by month and day).

### 7.6 Audio and music (`build_audio`)
- Voice = the audio track decoded from the joined Ditto mp4 (`dec_audio(DIT)`), not directly from the 48k wav. Voice level reference `vrms` is computed from the whole dub even when `last` cuts the episode.
- Voice is placed on the master timeline at `O + td + pauses`. Opener audio placed at 0.
- Music cues: for each cue a bed buffer is built from `tracks` cycled (up to 10 tracks, `xf` 3.0 s crossfades), each loudness-normalised to `vrms*0.22*gain` (optional 120-3800 Hz band-pass `filter`, optional running-level compensation `level`), faded by `fade_in/fade_out` (Ep2: 4.0 s). Cue start = `O` for the first cue, else the master time of the cue's first EN chunk minus `xf/2`; end = credits end if the cue covers the last EN chunk. Soft limiter `0.3*tanh(x/0.3)` on the bed ("hide 78 rpm pops"; PRODUCTION-GUIDE.md). No swell at pauses (the loop is a no-op: `pass  # no beat swell`). Mix peak limited to 0.97.
- Mux then applies single-pass `loudnorm` (-16 LUFS, TP -1.5). The FINAL Ep2 EN mp4 has AAC stereo at 96000 Hz (ffprobe), bitrate about 192 kbit/s: loudnorm's internal upsampling leaves 96 kHz in the AAC stream. UNVERIFIED: the measured loudness of the current FINAL files (no ebur128 pass was run; NOTES 2026-12-03 says single-pass gave -20 LUFS on EN v6 and two-pass was used for that release).

---

## 8. Config and page-map generators

### 8.1 tools\mk_config_ep.py
Usage: `python mk_config_ep.py EP EN_VER PL_VER [dateRangeEN|dateRangePL]` (reads `HOME` for paths). It: parses spoken dates in both manifests (English month names + ordinal words, Polish genitive month names) and pairs them as anchors (`EN dates ..., PL dates ..., anchors N` printed); copies defaults (zoom, title_box, opener, music track map for `f55,g37,e9,n552,n482`) from Ep1's config; `O = Ep1 O + 2.0`, `opener_len = Ep1 O` (this is wrong for episodes whose opener length differs from Ep1: UNVERIFIED how Ep2 was produced, since the Ep2 config has `opener_len 43.0` and `O 45.0` set by hand/per-language openers); one music cue spanning all EN chunks cycling the five Chopin beds; images/events from `Episode-NN_photos.json`; empty `pauses`/`closeups`; title lines from `partition.json` titles and the date range argument (`TODO date range` placeholder if missing). It writes UTF-8 with `ensure_ascii=False, indent=1` and first renames any existing config to `Episode-NN_config.json.bak`. The Ep2 config on disk is no longer in that format (indent 4, `"key":  value` spacing, `\u0027` escapes) because later versions were rewritten through PowerShell (see F2).

### 8.2 tools\mk_pages_ep.py
Usage: `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_pages_ep.py 2 v11 13R 20L --ink-end 0.36` (EP, PL version, first and last half page, optional ink end; the page range and 0.36 are read off the real Ep2 pages_pl.json, the exact historical command line is UNVERIFIED). It reads the PL manifest and `Archival-Images\nb1\nb1-page-map.csv`, matches each half page's `first_words` (first 3 non-date words, accent-folded) forward through the chunks, interpolates unmatched pages by character share (reported as `INTERPOLATED`), sets `b` = next page's `a`, writes `work\compose\pages_pl.json` and moves any existing file to `pages_pl.json.bak`. Do NOT use it for a version bump of an episode whose pages were tuned by hand: it regenerates from text matching, and the remap scripts below keep the tuned page boundaries instead.

### 8.3 Remap scripts (version bump of PL audio)
`_home\remap_pages_v10.py` (v9 -> v10) and `remap_pages_v11.py` (v10 -> v11): load old and new PL manifests, assert identical chunk-id lists, convert each page `t` by locating the old chunk and keeping the same offset inside the same chunk of the new manifest (clamped to the new chunk length), then hard-wire two Ep2-specific pages: `18L -> start of e02pl071`, `20L -> midpoint of e02pl105`. The v10 script has an "already remapped" guard and writes `pages_pl.json.pre-v10.bak`; the v11 script has neither (a dead no-op `if ...==False: pass` line instead), so running it twice remaps twice. Take a manual copy first. UNVERIFIED: whether `pages_pl.json.pre-v11.bak` holds the v10-remapped state (it has the same timestamp as `.pre-v10.bak`). `tools\remap_config_ep2.py` / `remap_pages_ep2.py` are the one-off Ep2 2026-12-06 remaps for a changed chunk COUNT (4 EN chunks merged, 4 tail chunks added): when chunk counts change, anchors, events, music cue range and page `a`/`b` must be remapped, not only page `t`.

---

## 9. lab\video\ep1\gen_subs_ep.py (subtitles)

Usage (must be run from the Windows env of section 1): `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Assets\Diary\lab\video\ep1\gen_subs_ep.py 2 v11 en` and again with `pl` (args `EP VER LANG` = the language of the VIDEO). Do not look for it under `tools\` (07-Debugging-Playbook).
- `exec`s build_episode.py in `none` mode to reuse `C`, `tm`, pause tables and anchors (so it also needs `DJV_FONT`; NOTES 2026-12-05). IMPORTANT: build_episode takes `VER` from the CONFIG; gen_subs_ep's `M` manifests use the `VER` argument. Pass the same version as the config.
- For each of the two script languages it splits `text\script-EN.txt` / `script-PL.txt` into sentences (abbreviation list, `Chronicle`/`Kronika` blocks, `/signed/` stripped), aligns script words to the audio manifest transcript with `difflib.SequenceMatcher` (word `eye` is treated as `I`), interpolates times for unmatched words, prints `LOWMATCH lang chunk got/n text` for chunks with fewer than 60 % of words matched, and cuts each sentence into cues (<= about 76 characters, split after a comma/semicolon at >= 48). Times are converted from the script language to the video language by character-position mapping through the anchors (`conv`), then to master time with pauses (`to_master`, minimum cue length 0.8 s, overlap removal with 0.04 s gap).
- Output (UTF-8 without BOM, CRLF on Windows): `FINAL\subtitles\Episode-NN_{LANG}-video.en.srt` and `...video.pl.srt` (video language LANG, script language en/pl) and `transcript-EN.txt`, `transcript-PL.txt` (plain cue text; rewritten on every run, last run wins). Lines wrap at 42 characters.
- Native-language timing is word aligned; the other language is mapped via anchors and can drift a second or two (FINAL README of Ep1).
- Real Ep2 outputs: `Episode-02_EN-video.en.srt` 310 cues, first cue `00:00:45,000` (= O), last `00:24:14,093 --> 00:24:17,600` "Nothing important, in good spirits."; `Episode-02_PL-video.pl.srt` first cue 00:00:50,900. Tip: PowerShell 5.1 `Get-Content` without `-Encoding UTF8` displays these files as mojibake (e.g. Czapi+Å„ski); that is a display artefact, the files are valid UTF-8.

---

## 10. tools\mk_desc_ep.py (YouTube descriptions)

Usage: `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_desc_ep.py 2`. It is Episode-2-specific (header says so): chapter labels, intro credits and body text are hard-coded; only the chapter TIMES are computed, by searching the FINAL native SRTs (`Episode-02_EN-video.en.srt`, `Episode-02_PL-video.pl.srt`) with regexes ("December 15", "December 23", "January 1, 1940", "Photo: From our stay", "January 7, 1940", "January 14, 1940", "January 16, 1940"; PL "23 XII", "Stoją od lewej kpr. Walczak" ...). A `no match <pattern>` SystemExit means the subtitle wording changed. Writes `FINAL\description-EN.txt` and `description-PL.txt` (UTF-8, LF). Structure: title line, 3 paragraphs, `Chapters` (8 lines `m:ss label`, first `0:00`), `About this video` (AI disclosure incl. "narration is deliberately spoken with a Polish accent"), `Rights` (all rights belong to Stefan's descendants), `Credits` (photos from the notebook; opener credits: Guardian 15 Dec 1939 and D. H. Popper radio talk, Gordon Skene Sound Collection via Past Daily; "archival images ... (to be completed before publishing)").
Gotchas: (1) the script on disk says "27 January 1940" in the title, body and last chapter, but the description files on disk (written 2026-12-07 22:04:45) say "29 January 1940" and "16-29 January": the files were not produced by this exact script (UNVERIFIED how). Re-running it as is would regress the dates. (2) Chapters are computed from the SRT, so regenerate subtitles first. (3) Ep3+ need their own text.

---

## 11. tools\fill_storyboard_times.py
Usage: `python fill_storyboard_times.py N` (HOME set). Reads the FINAL EN-video.en and PL-video.pl SRTs and the storyboard page table rows matching `^| n | 2-14 |` (columns 7 and 8 = Start EN, Start PL); for every page it searches the SRT text for the first 7/5/4 words of `Text\{EN,PL}\2-14.txt` (after skipping 0-4 words), forward from the previous hit; `~` prefix = page starts mid-cue. It rewrites the storyboard IN PLACE with no backup. In `Episode-02_storyboard.md` the table currently shows 1:11 / ~1:16 for page 2-3 while the current EN SRT starts that page at 0:45: the times are stale (not re-run since an earlier version; UNVERIFIED which).

---

## 12. lab\check_episode.py (QA gates)
Usage: `python check_episode.py EP [stage ...]`, stages `text audio ditto composite subs package` (default all); exit 1 if any FAIL; prints `PASS/FAIL [stage] name detail` and `n/m passed`. Needs HOME junctions and `ffprobe`/`ffmpeg` on PATH. Gates (from code):
- text: job file `audio\jobs\ep02_{l}2.json` exists, chunk count and ids equal the manifest, ids unique ascending, no empty text, no digits in spoken text, chunks <= 400 characters.
- audio: manifest monotonic, no overlap; wav duration within 1 s of manifest end; chunk length 0.5-40 s; optional QA status files.
- ditto: `{TAG}_ditto_C.mp4` is 1024x1024 at 25/1 and within 0.1 s of the 48k wav (uses config version).
- composite: for each language `video_for(L)`: the FINAL mp4 if FINAL\ is non-empty, ELSE the candidate. So once a release exists, `check_episode composite` validates the old FINAL file, not a new candidate (gotcha). Checks 1280x720 25 fps, loudness within -16 +/-1 LUFS and true peak <= -1.0 dBFS (ebur128 over the whole file, minutes of CPU), black runs (blackdetect d=1.0) each <= 3 s and at most (chapter pauses + 1).
- subs: for each video x subtitle language: cues monotonic, cue duration 0.4-12 s, lines <= 42 chars and <= 3 lines, last cue within 30 s of video end, no `/signed/` or `/podpis/` tokens.
- package: description files have chapters starting `0:00`, >= 3, AI disclosure and rights-reserved lines present (regex `AI-generated|wygenerowan`, `All rights to the journal materials|Wszelkie prawa`); `Archival-Images\credits.csv` readable; every music track has a `music\licenses.csv` entry (weak test: it looks for the first 12 characters of the track name after `_Bed_`, e.g. `Nocturne in `, so any one matching row satisfies every such track; all five Ep2 beds do have exact rows); `FINAL\README.md` exists.
NOTES records 61/61 for Ep1 and Ep2 on 2026-12-03 and 2026-12-05. I did not run it (jobs running).

---

## 13. FINAL packaging conventions (from Ep1, Ep2 FINAL folders)
Current release layout, `Episodes\02-Winter-Quarters\FINAL\`:
```
Episode-02_EN_Winter-Quarters.mp4      (365,240,945 bytes; 1473.44 s; equals work\compose\_v10\ep02_en_candidate.mp4 byte for byte in size)
Episode-02_PL_Zimowe-kwatery.mp4       (336,646,439 bytes; 1357.64 s; equals _v10\ep02_pl_candidate.mp4)
description-EN.txt, description-PL.txt
README.md                              (STALE: still describes v7 of 2026-12-03)
subtitles\Episode-02_EN-video.en.srt, Episode-02_EN-video.pl.srt, Episode-02_PL-video.en.srt, Episode-02_PL-video.pl.srt
subtitles\transcript-EN.txt, transcript-PL.txt
_v6-2026-12-03\ ... _v10-2026-12-05-pre-29jan\   (previous releases)
```
- File names: `Episode-{NN}_{EN|PL}_{Title-with-hyphens}.mp4` where the title is the English or Polish working title (`Winter-Quarters`, `Zimowe-kwatery`); Ep1: `Episode-01_EN_Invasion-and-Flight.mp4`, `Episode-01_PL_Inwazja-i-ucieczka.mp4`. 1280x720, 25 fps, h264 + AAC.
- Archive folders: `_v{N}-{YYYY-MM-DD}-{note}` holding the files that were replaced (full set incl. README/descriptions/subtitles for whole-release replacements, e.g. `_v7-2026-12-04-pre-lead`; mp4 only, per language, when only one language was swapped: `_v9-2026-12-06-pl`, `_v9-2026-12-06-en`, `_v9-2026-12-05-pre-thousand`). The `{N}` is a RELEASE label, not the audio version: `_v10-2026-12-05-pre-29jan` holds an EN mp4 built 12/5 and a PL mp4 built 12/4. The date is when the archived file was built (e.g. `_v9-2026-12-06-pl` mp4 mtime 2026-12-06 05:10 = the v9 PL candidate).
- Release evidence (sizes/times): the FINAL mp4s equal the v10 candidates (PL replaced 2026-12-07 18:56, EN 20:29); the previous FINAL mp4s moved to `_v9-2026-12-06-{pl,en}` at 19:01 / 22:04. No script performs this copy (searched tools, lab, _home): it is a manual step. UNVERIFIED: the exact commands used.
- Compose-side archive: `work\compose\_vNN\` keeps the superseded chunks, `ep02_{l}_audio.wav/video.mp4/candidate.mp4` and `concat_*.txt` (`_v10` contains the full v10 set; `_v10a-pre-remap` the first PL v10 pass; `_bad-en-2026-12-03` the broken EN build, section 18). Config backups: `Episode-02_config.pre-v10.json`, `pre-v11.json` (root) and `pre-batch-2026-12-06.json`.
- `description-*.txt`: see section 10. `README.md`: per release, lists contents, what changed, open items (rights, hand-accepted chunks). Ep1's README is the template (table of files, subtitle notes, rights, open rights items, "select YouTube's altered/synthetic-content disclosure when uploading").
- Rights hooks at release: `Rights-Register.md` entry for anything used without a cleared licence (Ep2 intro audio + Guardian clipping, Jim's decision 2026-12-03: proceed and comply with any retraction request); credits in config `credit_lines` and description; `check_episode package` requires licences.csv rows for beds.

---

## 14. Version-bump procedure (audio changed after a lipsync/compose existed)
Why: the config `version` names the audio set; Ditto and compose outputs are versioned (Ditto) or unversioned (compose chunks). Lessons-Learned.md: "Both PL and EN Ditto must be rerun when the audio changes (config `version` drives build_episode.py)". Worked example: v10 -> v11 (lead-in fixes, 2026-12-08) via `run_leadfix.ps1` (audio) and `run_v11.ps1` (video).

Checklist (commands are the observed ones; replace names):
1. Make sure the GPU is free: no `ditto_run2`/`build_episode` Python (`Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -match 'build_episode|ditto_run2'`). run_en_v10.ps1 shows the polling idiom.
2. New audio masters exist for BOTH languages: `audio\ep02_pl_v11_{manifest.json,48k.wav}` and `ep02_en_v11_...` (done by `concat_paced.py <jobfile> ep02_pl_v11 0.4` then `asr_chunks_ep.py 2`; see run_leadfix.ps1, run_en_reconcat.ps1). Check chunk ids/counts equal the previous version (here PL 107, EN 128 in both v10 and v11). If counts differ you need a config remap, section 8.3.
3. Flow files (text for Jim's review): copy the annotated flow files to `Episode-02_{EN,PL}_flow.annotated-DATE-note.md` first, then `mk_flow_ep.py 2`, THEN `clear_flow_notes.py <flow.md>` (clear only after a successful regen; Lessons-Learned.md). run_v11.ps1 does regenerate + clear only.
4. Config: copy `Episode-02_config.json` to `Episode-02_config.pre-v11.json`, set `"version": "v11"`. Write it back with a UTF-8 NO-BOM, no-mojibake writer. The 2026-12-08 bump went through PowerShell and corrupted the title and credit text (F2): restore the original strings or write with Python:
   `D:\AI\envs\ditto\Scripts\python.exe -c "import json,shutil;p=r'D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters\Episode-02_config.json';shutil.copy2(p,p.replace('.json','.pre-v11.json'));c=json.load(open(p,encoding='utf-8'));c['version']='v11';json.dump(c,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)"`
   (suggested form; not what was used). Then verify the title lines read correctly: `Odcinek 2  ·  Zimowe kwatery`, `Pamiętnik Stefana`, credit heading `Credits / Źródła` (a literal "Â·" or "Ä™" means mojibake). Status 2026-12-08: the corrupted v11 config was restored from `Episode-02_config.pre-v11.json` with only `version` changed; the good copy is `Episode-02_config.v11-good.json`; text verified clean (an earlier version of this paragraph mis-stated the expected string).
5. Remap the page map if PL audio changed: back up `work\compose\pages_pl.json`, then `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\_home\remap_pages_v11.py` ONCE (prints `pos half old -> new delta`; v10->v11 moved flips by up to 18 s per Lessons-Learned).
6. Archive stale compose files (run_v11.ps1 snippet): move from `work\compose` to `work\compose\_v10\` every file matching `^seg_(pl|en)_\d+\.mp4$|^concat_(pl|en)\.txt$|^ep02_(pl|en)_(audio\.wav|video\.mp4|candidate\.mp4)$`. Without this, chunks and audio of the old version are reused (F3).
7. For each language: `ditto_plan2.py 2 v11 pl` (refs wavs + plan.json), read `n` from plan.json (`@($p.segs).Count`; the array wrapper matters, F4), start the detached compose waiter (`run_ep_video.ps1 -EP 2 -VER v11 -L pl -PLDV v11`), then `ditto_run2.py 2 v11 pl 0 1 2 3`, then wait for `work\compose\ep02_pl_candidate.mp4` (poll every 60 s) before the second language so only one heavy job runs at a time (`run_v11.ps1` does exactly this loop).
8. Review the candidates (Gate 3). When accepted: archive the current FINAL files, copy the two candidates into FINAL with the release names (section 13), regenerate subtitles (`gen_subs_ep.py 2 v11 en`; `... pl`), then descriptions (`mk_desc_ep.py 2`), update README.md, run `check_episode.py 2 subs package` (and `composite` only after the copy, because it checks FINAL), run `fill_storyboard_times.py 2`, add NOTES.md line, Production-Tracker.csv row, Rights-Register if needed.
Variations:
- Compose-only change (config tweak, page map, images, music): no Ditto; steps 4-6 and then `run_ep_video.ps1` for the affected language(s). Chunks for the unaffected time range may be kept deliberately (v10 PL kept `seg_pl_00` from before the remap; UNVERIFIED that chunk 0 was unaffected).
- One language changed: the config version is shared, so give the unchanged language the new label too (copy its manifest, `_48k.wav` and `ditto_C.mp4`; keep its real segs folder name via `-PLDV` for PL). Seen in Ep2 PL v1 -> v6 (identical wav sizes).
- Frame-quantised partial redo: NOTES 2026-12-04 describes `ANCHORS='chunkid=old_start +/- 0.04*k'` for `concat_paced.py` so later audio keeps its frame grid and only the segments containing edits need Ditto (delete just those `seg{k}.mp4`).

---

## 15. Chain scripts in D:\Claude\_home (worked examples)
| Script | What it does | Notes |
|---|---|---|
| `run_video_chain.ps1` | v9: start PL compose waiter, run PL Ditto (segs 0-3), start EN waiter, run EN Ditto (0-4), write `ditto_done.txt` | simplest chain; Ditto logs to `_home\ditto_pl.log`/`ditto_en.log` |
| `run_pl_v10.ps1` | PL audio v10: verify_loop strict then relaxed (score env), TTS pass (voxcpm env), `fixok_any.py pl`, `trim_edges.py`, `concat_paced.py ... ep02_pl_v10 0.4`, `asr_chunks_ep.py 2`, flow regen + clear, archive PL compose files to `_v9`, `ditto_plan2.py`, detached `run_ep_video.ps1 -VER v10 -L pl -PLDV v10`, `ditto_run2.py 2 v10 pl 0..n-1`, flag `pl10_done.txt`. Log `pl10.log` timestamps: voice+concat+asr 13:44-15:05, Ditto 15:05-17:23 | audio and video in one chain |
| `run_en_v10.ps1` | same for EN; its voice work ran during PL Ditto; then waits (polling every 120 s) for PL compose to finish (`pl10_done.txt`, candidate newer, no build_episode/ditto_run2 process) "before touching the shared v10 manifests", then concat/asr/flow/archive/plan/compose/Ditto; flag `en10_done.txt` | shows that PL compose reads the EN manifest of the same version |
| `run_leadfix.ps1` | re-arm lead-in and regenerate affected chunks for Ep3 PL/EN and Ep2 PL/EN, concat to `ep02_{pl,en}_v11`, `ep03_{pl,en}_v1`, ASR | audio-only (the source of v11) |
| `run_en_reconcat.ps1` | EN v11 concat + ASR only | |
| `run_v11.ps1` | flow regen/clear, archive compose to `_v10`, for each of pl,en: plan, detached compose, Ditto, wait for candidate; flag `v11_done.txt`, log `v11.log` | the current video chain (PL v11 Ditto running now; EN not started) |
| `run_fix024.ps1` | Ep3 PL one-chunk fix (verify, TTS, fixok, trim, concat, ASR); waits for a GPU window (Lessons-Learned) | |
| `run_asr2.ps1`, `run_concat.ps1`, `run_fix.ps1`, `run_vl*.ps1`, `run_ep3_*.ps1` | audio-stage helpers (04a) | |
Chain pattern: `lg()` helper appending `HH:mm:ss msg` to a per-chain log, done-flag file at the end, background child for the compose waiter, `*>` redirects (UTF-16 logs), `Remove-Item Env:\ANCHORS` before concat (so a leftover ANCHORS env var does not leak).

---

## 16. Music, newsreel/opener handling, Rights Register
- Music: library `D:\Claude\Assets\Diary\music\` (`beds\Chopin_Bed_*.mp3` = Musopen CC0 Chopin nocturne/mazurka beds cut from `chopin_cc0\`; licences in `licenses.csv` and `licenses-chopin_cc0.csv`, rows of the form `file,licence,source_url,date_retrieved`). Config `music.tracks` maps keys to those paths. Ep2: five nocturnes (`f55` Op.55/1, `g37` Op.37/2, `e9` Op.9/2, `n552` Op.55/2, `n482` Op.48/2), one cue over all EN chunks (0-128). `Episodes\02-...\music\music-used.md` is a generated list of those tracks (tools "mus.py" in _home). Credit text in config: "Music: Chopin nocturnes, Musopen (CC0)".
- Opener (Ep2): `lab\mk_opener_ep02.ps1` (ffmpeg from `Assets\Diary\bin\ffmpeg.exe`, Georgia font) builds `ep02_opener_{en,pl}.mp4` from `ep02_intro_headline_guardian_1939-12-15.png` (pan over 40 s, 0.8 s fade in/out, 3 caption lines in the language) and `ep02_intro_audio_popper_league-expels-russia_trim.wav`, 43 s. The script still points to `newsreel\candidates\ep02\` which no longer exists (the assets now live in `Episodes\02-Winter-Quarters\clips\candidates\`) and writes to `lab\video\opener\`; the opener mp4s the compositor uses are in `Episodes\02-Winter-Quarters\clips\` (copy step UNVERIFIED). Candidate newsreels for other episodes: `Newsreel-Candidates.md`, `Newsreel-Polish-Candidates.md`, `Assets\Diary\newsreel\candidates\manifest.csv`, per-episode `clips\candidates\`. Rule (08-Rights-and-Media.md): a clip not in EN/PL needs music or voice-over; trimming allowed unless the licence forbids alteration.
- Rights Register (`Projects\Diary\Rights-Register.md`) lists items used without a cleared licence (Ep2 intro: Popper radio talk via Past Daily, 43 s from 0:30.6-1:13.6; Guardian 15 Dec 1939 Newspapers.com clipping). Tie-in points: prerequisites item `rights` blocks the video stage (Episode-02_prereqs.json / storyboard checklist "Rights Register entries for intro/outro audio, images and clippings"); the same sources must appear in `config.credit_lines`/opener caption and in `mk_desc_ep.py`'s Credits; `check_episode package` checks `credits.csv` readable and bed licences.

---

## 17. Render time rules of thumb (substantiated)
| Step | Rule | Evidence |
|---|---|---|
| Ditto | about 3.0x audio duration idle (2.8-4.1x observed); 15-20 min per 5-min segment; 65-95 min per language per episode | `DONE` lines, section 5 |
| Ditto under contention | 5-13x; step 36-58 s/it vs 4.4-6.6 s/it | ditto_pl2.log seg3 12.76x; ditto_pl11.log |
| Compose | PL about 3.0 min and EN about 2.5 min per 100 s chunk; 40 min per language | ep02_video_{pl,en}.log |
| Audio + concat + mux | about 1.5 min | same logs |
| ASR chunk check | EN 128 chunks about 3 min, PL 107 chunks about 3.8 min | asr2.log |
| Total machine time per full language rebuild | about 2 h (Ditto 1-1.5 h + compose 0.7 h) | v9/v10 logs; Series-Retro-Log says PL about 21 min and EN about 24 min of video |
Estimates in BUILD-EPISODE.md (Ditto about 2.8x) agree; Series-Retro-Log "1-3 h per round" is consistent.

---

## 18. Failure modes seen (verified from logs/data)
| # | Symptom | Cause | Evidence | Fix / rule |
|---|---|---|---|---|
| F1 | ditto_run2.py dies at start with `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | plan.json written by PowerShell with a BOM; ditto_run2 uses `json.load(open(path))` | work\logs\ditto_ep2_pl_listfix.log and `_en_listfix.log` (run_ditto_listfix.ps1, 2026-12-04); retro #7; NOTES 2026-12-04 | write plan.json only via ditto_plan2.py or a no-BOM writer; Lessons: never `Set-Content -Encoding utf8` for JSON. Python reads config/plan with `encoding="utf-8"` (no BOM tolerance); PowerShell `ConvertFrom-Json` tolerates a BOM, which hides the problem. Config BOM breaking build_episode follows from the code (`encoding="utf-8"`); the logged instance is plan.json (the config instance is UNVERIFIED in logs) |
| F2 | Mojibake in config text: `Episode 2  Â·  Winter Quarters`, `PamiÄ™tnik Stefana`, `Credits / Å¹rÃ³dÅ‚a`, `15 December 1939 â€“ 29 January 1940` | the v11 version bump (config mtime 2026-12-08 10:09:22) was a PowerShell read (default ANSI) / write round trip; the pre-v11 backup (version v10) has the correct `·` (char 183) and the current file has chars 194,183 | `Episode-02_config.json` vs `Episode-02_config.pre-v11.json` (checked char codes; Ep1 and Ep3 configs are clean) | restore strings before ANY v11 compose, or `title_lines`/`credit_lines` will be drawn with the garbage text (UNVERIFIED visually: no v11 render exists yet) |
| F3 | New version shows old picture/page flips or finishes in seconds: `chunk 0..12 done` all in one second | compose chunks and audio wav are reused by name/size | ep02_video_pl.log (03:36:16, 05:07:37); retro; NOTES 2026-12-06 | archive chunk, concat, audio, video, candidate files before a new version (section 14 step 6) |
| F4 | EN compose joined 1 of 5 Ditto segments and every chunk beyond the video length was a 261-byte file but logged `done`; candidate was 119 MB instead of about 377 MB | old run_ep_video.ps1 took the segment count from `.segs.Count` without `@()` and did no size check; the joined `ep02_en_v6_ditto_C.mp4` was 22.5 MB | `work\compose\_bad-en-2026-12-03\` (seg_en_04..14 = 261 bytes, concat.txt), ep02_video_en.log (`01:02:03 en ditto joined`, no `n=`), NOTES 2026-12-03 | `@(...).Count`, `n=` in the join log, size checks (> 100000 B per seg, > 50000 B per chunk), `exit 1` on a failed chunk |
| F5 | `CHUNK 13 FAILED` (twice in ep02_video_pl.log) | old loop `while K*100 < tot` produced a 15.85 s tail chunk (v9 PL total 1315.85) that failed the size check | ep02_video_pl.log (03:36:17, 04:57:18); ps1 .bak vs current diff | fixed 2026-12-06: loop `K*100 < tot-30` and `t1 = tot` when `K*100+130 > tot` |
| F6 | The "wait for Ditto to exit" gate does nothing | it reads `work\logs\ditto_ep{EP}_{L}.log` for the text `PROC EXIT`; current chains log to `_home\ditto_*.log`, but the old 2026-12-03 files in `work\logs` still contain `PROC EXIT` (e.g. ditto_ep2_pl.log line `16:30:09 PROC EXIT`, ditto_ep2_en.log `17:43:40 PROC EXIT`), so the condition is permanently true | file scan with `[IO.File]::ReadAllText` | the only effective gate is the per-seg size check; also a seg from an earlier run of the same version satisfies it. Either append a marker to that log in the chain or remove the condition |
| F7 | Status page said "stalled"/idle while Ditto ran | collector judged by file mtimes only, not CPU/GPU/_home logs; could not parse UTF-16 logs or `dit:` tqdm lines | Lessons-Learned.md 2026-12-08 (fix in tools\status\collect_status.py); retro #8 | status must state evidence; new script types must be added to CLASSES |
| F8 | Ditto 12.76x real time on one segment; later 36-58 s/it | second GPU job (TTS/verify) competing for the 16 GB GPU | ditto_pl2.log; ditto_pl11.log; Lessons-Learned.md | one GPU job at a time; compose (CPU/ffmpeg) is the window for TTS |
| F9 | Page flips late/early after an audio re-render (up to 18 s) | `pages_pl.json.t` is absolute PL audio seconds | Lessons-Learned.md; remap_pages_v10/v11 output | remap by chunk id after every PL audio change |
| F10 | EN photo cards one chunk early | events use per-language chunk numbers; mk_config_ep defaults were taken from PL numbering | retro #1; NOTES 2026-12-04 | verify each event against the caption text of the target chunk per language |
| F11 | EN loudness -20 LUFS (single-pass loudnorm) | mux is one pass | NOTES 2026-12-03; FINAL\_v6 README | `check_episode composite` is the guard (but see section 12: it checks FINAL when it exists) |
| F12 | Frightening-looking errors that are harmless | PowerShell 5.1 wraps native stderr in `NativeCommandError`: `Logging before InitGoogle()`, ffmpeg `Broken pipe` after every chunk, whisper Triton warnings (concat_pl2.log) | chunk logs, ditto logs | ignore unless the step's output file is missing |
| F13 | A leftover `.tmp.mp4` per segment | Ditto writes video-only tmp then muxes | every `_C_segs` folder | harmless; excluded from concat (concat lists seg{k}.mp4 only) |
| F14 | Hand-edited JSON/data drift | descriptions on disk differ from mk_desc_ep.py; photos.json differs from config | sections 3.5, 10 | treat config and the packaged files as authoritative, scripts as seeds |

---

## 19. Code/doc conflicts found (code wins)
1. build_episode.py header comment says config = `<project>/episodes/NN.json`; code uses `E.config(EPN)` = `Episodes\NN-*\Episode-NN_config.json`. Same stale wording in mk_config_ep.py docstring (`episodes/NN.json`, `episodes/NN.photos.json`), BUILD-EPISODE.md (banner admits it), PRODUCTION-SPEC.md/PRODUCTION-GUIDE.md.
2. PRODUCTION-SPEC.md stage 8 names `runchunk_ep.sh K` for chunking; the live path is `run_ep_video.ps1` (the `.sh` is the Linux-VM predecessor).
3. BUILD-EPISODE.md stage 2 says Ditto via `run_ditto2.ps1 EP VER LANG`; current chains call ditto_plan2.py/ditto_run2.py directly; run_ditto2.ps1 logs to `lab\` while run_ep_video.ps1 expects `work\logs\` (F6).
4. BUILD-EPISODE.md "Known automation gaps" (gen_subs Ep1-specific, config generator missing) are closed: gen_subs_ep.py and mk_config_ep.py exist.
5. NOTES 2026-12-03 and the Ep2 v6 README say two-pass loudnorm was needed; build_episode.py mux is single pass.
6. mk_desc_ep.py text (27 January) vs the description files on disk (29 January).
7. FINAL\README.md describes v7 (EN 23:47, PL 20:52, 2026-12-03); FINAL holds v10 (EN 24:33, PL 22:38).
8. Config key `opener_audio` is generated and documented but never read.
9. `Episode-02_photos.json` cues differ from config events (seed vs authority).
10. Retro "lipsync 15-19 min per 5-minute segment": logs give 14-20 min idle, longer under contention; "compose 2.5 min per 100 s chunk": EN yes, PL about 3 min.
11. `mk_opener_ep02.ps1` paths (newsreel\candidates\ep02) are obsolete after the 2026-12-05 restructure (NOTES lists the downloader repoint as open).
12. Storyboard Start EN/PL columns in Episode-02_storyboard.md are stale versus current subtitles.

---

## 20. UNVERIFIED items
1. How an EN v10 manifest existed while the first PL v10 compose ran (17:24-18:04, before EN concat wrote `ep02_en_v10_manifest.json` at 18:13); run_en_v10.ps1 refers to "shared v10 manifests". Checked: file mtimes, en10.log, compose logs.
2. The exact manual steps that copy candidates into FINAL and create `_vN-date-note` archives (no script in tools, lab, _home).
3. Whether the F2 mojibake would appear on screen (no v11 compose exists; v10 used the clean config).
4. State captured in `pages_pl.json.pre-v11.bak`.
5. Measured loudness of the current FINAL mp4s (not measured; avoided heavy ebur128 while jobs run).
6. How the opener mp4s got from `lab\video\opener\` build output into `Episodes\02-...\clips\`.
7. How `inference.run` finds `ffmpeg` in chain scripts that do not extend PATH (probably user PATH; checked only that inference.py:59 calls bare `ffmpeg`).
8. Cause of the v11 PL 36-58 s/it phase (Lessons says VRAM contention; my nvidia-smi probe later showed only 5.2 GB used).
9. Audio seconds per `dit` iteration.
10. Whether a crashed compose chunk >50000 bytes has ever been accepted (code-derived hazard only).
11. Why storyboard times are stale and which version they correspond to.
12. Who/what produced the 29-January description files (not the on-disk mk_desc_ep.py).
13. Whether the retained `seg_pl_00` in the v10 PL second pass was unaffected by the page remap (its range ends before the first remapped flip, but not rendered-compared).
14. The exact historical `mk_pages_ep.py` command line for Ep2 (page range and ink end are read from the data).
