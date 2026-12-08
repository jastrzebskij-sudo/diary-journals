You are continuing Jim's non-monetized bilingual (PL/EN) WWII-diary video project on his Windows PC "loki" (RTX 4080 SUPER 16 GB). This session builds the Episode 1 narration audio (v7) and then the Ditto lipsync videos, as consecutive steps. Be terse, give full file paths in every message, send a short status line at each milestone, flag assumptions, and never delete files.

READ FIRST: D:\Claude\Projects\Diary\PIPELINE-TTS.md (locked decisions, build sequence, pitfalls; it is your spec) and the top of D:\Claude\Projects\Diary\LAB-LOG.md. Avatar = Ditto variant C (100 steps), NOT SadTalker and NOT lipanim.

DIRECTORIES you will need (ask Jim to grant access up front so detached jobs are not interrupted by prompts):
- D:\Claude\Projects\Diary (docs, read/write notes)
- D:\Claude\Assets\Diary\lab (jobs, scripts, out, tone_out, refs, src, review, video, env-ditto, ditto-talkinghead, hf; read/write/run)
- D:\AI\envs\score, D:\AI\envs\voxcpm, D:\AI\hf (run/read)
- %LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin (run ffmpeg)
Use the PowerShell tool for file work. Device tool calls time out at about 80 s: run every long job DETACHED (Start-Process powershell -File x.ps1 -WindowStyle Hidden, logging to a file), then poll the log. Confirm results by file timestamp and size, not by absence of errors.

STEP 1 - AUDIO v7 (PL and EN)
1. Back up D:\Claude\Assets\Diary\lab\jobs\ep01_en2.json, ep01_pl2.json, ep01_en_caps.json (*.2026-11-20-pre-v7.bak).
2. Count items with status != ok per job file; confirm EN composed=True on e01en103/105/106/107 and that BN and "C won" are in the text. Only if chunks are not ok or wavs are missing, run drive2.py (JOB env var, score python). Do NOT regenerate ok chunks (approved v6 material).
3. Build with concat_paced.py (score python) U=0.4: jobs\ep01_en2.json -> ep01_en_v7 and jobs\ep01_pl2.json -> ep01_pl_v7. Never overwrite v6 files.
4. Run verify_splice.py on the EN splice/caption chunks listed in PIPELINE-TTS.md and compare durations with v6 (EN 1544.1 s, PL 1354.2 s).
5. Send Jim the status and paths. Do not claim success unless the files exist and are new. Whisper cannot hear glitches: Jim listens (spots listed in PIPELINE-TTS.md section 6).

STEP 2 - DITTO LIPSYNC (only after step 1 is complete; GPU work one job at a time)
- Template: D:\Claude\Assets\Diary\lab\ditto_avtest.py + run_ditto_avtest.ps1 (variant C, sampling_timesteps 100, seeds 1024, env D:\Claude\Assets\Diary\lab\env-ditto, HF_HOME=D:\Claude\Assets\Diary\lab\hf). ditto_long.py is the earlier long-run version (5.6 min audio rendered fine at about 2.8x realtime).
- Source image: D:\Claude\Assets\Diary\lab\src\bust_C.png (GFPGAN-restored portrait, w0.8; Jim chose it 2026-11-20 after the Ditto test ditto_C_C.mp4). Output was 1024x1024, 25 fps.
- Input audio: the v7 48 kHz wavs from lab\out (ep01_en_v7_48k.wav, ep01_pl_v7_48k.wav); copy/convert to lab\refs as needed.
- A 25-min file may exhaust memory and risk drift/seams: render in segments of about 5 minutes at silence points (use the pacing manifests), reset seeds per segment, then concat segments with ffmpeg (video re-encode only if needed; keep audio from the v7 wav). Test one 5-min segment first and report time and memory before the rest. Expect about 70 min per language.
- Outputs: D:\Claude\Assets\Diary\lab\video\ep01_en_v7_ditto_C.mp4 and ep01_pl_v7_ditto_C.mp4. Report each language when complete (path, duration, size, a still frame at 5 and 15 min). Check that video duration matches audio and lip sync does not drift at the end.
- Do not start Step 2 on the second language until the first is verified.

LIMITS: stay inside the directories above; no git, no downloads, no installs, no deletions, no script edits (report problems instead; if a script is wrong, tell Jim before patching and make a .bak first). If something fails, diagnose and retry up to 2 times, then report. At the end list any place PIPELINE-TTS.md was wrong or missing a step, and append a short entry to D:\Claude\Projects\Diary\LAB-LOG.md. Offer to run tools\backup.cmd at the end (large copy; Jim decides).