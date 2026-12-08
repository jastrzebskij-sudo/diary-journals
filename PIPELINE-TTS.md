> **PATHS CHANGED 2026-12-05:** per-episode material now lives under `Episodes\NN-Title\` (config `Episode-NN_config.json`, `audio\`, `work\`, `FINAL\`, `text\`, `images\`, `clips\`). Wherever this document says `episodes\NN.json`, `lab\out`, `lab\jobs`, `lab\video\epN` or `Final\Episode-NN`, read the new location; see `Episodes\README.md` and `tools\epaths.py`.

# PIPELINE-TTS: Ep1 audio generation, locked state (written 2026-11-20)

> 2026-11-30: see PRODUCTION-GUIDE.md for the consolidated Ep1 production rules (voice, names, numbers, music, visuals, subtitles, packaging).

Supersedes PIPELINE-SPEC.md (XTTS/SadTalker era). Lab = D:\Claude\Assets\Diary\lab. Project = D:\Claude\Projects\Diary.
If this file and a script disagree, trust the script and fix this file. Decision history: LAB-LOG.md, STATUS-C.md, MAKING-OF.md.

## 1. Locked decisions (Jim approved)
- Voice: VoxCPM2 "ultimate cloning" (ref_pl.wav + its exact transcript), BOTH languages. English is read through the Polish-voice reference (Polish-accented English, intended).
- Avatar: Ditto (antgroup/ditto-talkinghead) variant C = 100 sampling steps, younger portrait only, feathered oval mask. NOT SadTalker, NOT the old lipanim mouth-only code. Source image = restored portrait C (GFPGAN v1.4 w0.8; Real-ESRGAN x2 background; lab\src\bust_C.png), chosen by Jim 2026-11-20 (B and C look the same, both better than the original). Original bust.jpg kept as fallback.
- Pacing: unit U = 0.4 s. , ; : = 1 unit; . ? ! ... = 2; paragraph change or chunk starting with a date = 3; between-chunk gap = max(0.1, units*U - 0.1). Surname followed by Given-name: extra 0.25 s (GIVEN_GAP, GIVEN set in concat_paced.py).
- "I" (EN): stays as the Polish-accent "Ee". Silent pauses after "I" were tried and REJECTED (audible pops). I_GAP env var defaults to 0 = disabled. Do not enable.
- Battalion in EN is written plain "BN" (not Bee-En, B.N.).
- "C-1" building is written "C won" (Polish reads "1" as "one"=they).
- Polish "Pisulewski" and other names in EN audio are spliced in from the Polish voice reading (name clips), see section 4.
- Hymn: Polish title in EN text (en_text.py default 'pl'). Holy card image shown at hymn mention (first mention EN line ~349, not Ep1).
- Typo "Kolacej"->"Kolacje" in voiceover/subtitles; original typo shown on screen (ON-SCREEN-TYPOS.md).
- Music licensing: not monetized, but only PD/CC0 recordings are acceptable.

## 2. Environments (D:\AI\envs\*)
- voxcpm: TTS (tts_jobs2.py). score: Whisper medium QA (check_jobs2.py), concat_paced.py, verify_splice.py. ditto: lab\env-ditto (lipsync). nlp: text tools.
- HF_HOME=D:\AI\hf. ffmpeg: WinGet Gyan.FFmpeg bin folder, add to PATH (see any lab\run_*.ps1 header for the exact lines).
- Tool calls on the device time out at ~80 s: run long jobs DETACHED (Start-Process powershell -File x.ps1 -WindowStyle Hidden) writing a log, then poll.
- Write files UTF-8 without BOM. In PowerShell .Replace('..\n..') with single quotes inserts a literal backslash-n (broke concat_paced once).

## 3. Build sequence per episode (EN example; PL same without steps 3-4)
Job files: lab\jobs\ep01_en2.json, ep01_pl2.json, ep01_en_caps.json. Item fields: id, lang, par, text, exp, seed, out, status, why, heard, lead, _lead0, composed.
1. Text -> job files (text normalizers pl_text.py + pl_num.py; en_text.py; mk_en2.py builds ep01_en2.json). After mk_en2.py ALWAYS re-run fix_en_bn.py (BN) and fix_en_v6.py (C won, title, e01en110 comma fix) and re-apply composed flags (patch_composed.py), or those fixes are lost.
2. Synthesize + QA: JOB=<jobfile>; score\python drive2.py. Loops up to 5 rounds: tts_jobs2.py (voxcpm env) -> check_jobs2.py (Whisper) -> failed chunks re-seeded +101 with lead-in word ("Yes."/"Tak.") and retried. Only status != ok chunks are regenerated. Prints FAIL ids at the end.
3. EN caption fragments: run_caps.ps1 (drive2 on ep01_en_caps.json -> compose_caps.py builds e01en103/105/106/107 from fragments F1-F14 + name clips; these items carry composed=True and are skipped by splice/plan).
4. Concat with pacing: score\python concat_paced.py <jobfile> <NAME> 0.4 -> out\NAME_48k.wav, out\NAME_manifest.json, tone_out\NAME.mp3. Splices names (out\names\*.wav) and inserts pauses; 12 ms fades around inserted silence (fix for pops).
5. Verify: verify_splice.py <ids> compares Whisper transcript of spliced chunks vs text (log verify_splice.log). Then JIM LISTENS: Whisper cannot hear clicks, glitches or tone.
Reference runs: run_v6.ps1 (drive2 + concat EN, concat PL), run_v6c.ps1 (EN rebuild + verify), run_caps.ps1.

## 4. Name handling
- Name clips: out\names\<key>.wav cut from Polish chunk word timestamps (make_name_clips.py / make_name_clips2.py); key = fold of the EN TTS respelling (koorneek, shpahk, matyasheik, veenohgrohdzkee, bahrahnohvskee, gowembiovski, zaryhta, vahlchahk, shveetahyevskee, peesoolevsk). Stems starting with a digit are audition files and ignored.
- Composed clips: out\names_compose\*.wav (kurnik, pisulewski, szpak, matyjasik, winogrodzki, baranowski, golebiowski, zaryhta, walczak, dominik, leon, jozef).
- Alignment (align() in concat_paced.py) handles Whisper splitting hyphenated/respelled tokens; splice() has a difflib fallback (ratio >= 0.35). When Whisper garbles a name, splice can miss/leave remnants: recompose that chunk instead.

## 5. Known pitfalls
- Checker false alarms: names/hyphens; stale "exp" first word (e01en105 fixed with exp=["Corporal"], status ok). Fix by hand-editing exp/status, do not loop forever.
- Silent failure: a Python SyntaxError in concat_paced.py once made v6 builds fail with no output. After every build check the log for DONE and that the output wav/mp3 is newer.
- GFPGAN needs cwd D:\AI\models\restore. Ditto: use lab\ditto_avtest.py as the template (checkpoints in lab\ditto-talkinghead).
- Wikimedia 429 on file downloads: see HANDOFF-MUSIC.md.
- Hook cc-plugin-privacy blocks commands containing the account email next to a client identity: use generic UA.

## 6. State at 2026-11-20 (before agent rebuild)
- EN: out\ep01_en_v6_48k.wav / tone_out\ep01_en_v6.mp3, 1544 s (25:44), 139 chunks all ok. PL: ep01_pl_v6.mp3, 1354 s, 113 chunks. Not yet reviewed by ear.
- Spots to listen: EN 3:33 (e01en019), 13:14 (e01en072), 13:30 (e01en074), 16:08 (e01en087), 17:41 (e01en096), name splices (098, 103 end, 105-107, 109 start), first dated entry "I" (e01en108, seed re-rolled; if still "He", respell "eye"), 20:35 (e01en111). Timings shift: use out\ep01_en_v6_manifest.json.
- Last backup 2026-11-16 (tools\backup.cmd). Back up after milestones.
## 7. Related docs and pending work (2026-11-20)
- HANDOFF-EP1-BUILD.md: paste-ready prompt to build Ep1 audio v7 then Ditto video (PL, EN) in one session; outputs lab\video\ep01_{en,pl}_v7_ditto_C.mp4.
- HANDOFF-MUSIC.md: music retrieval (Wikimedia upload host returns 429 to loki; options listed there).
- Pending: v7 audio not built yet; full-length Ditto render untested (longest so far 5.6 min); Jim to listen to v6/v7 spots in section 6.
- Superseded/historical: PIPELINE-SPEC.md, STATUS-PIPELINE.md, README-C-pipeline.md SadTalker steps, lipanim mouth-only avatar (lab test 2026-11-20 used it by mistake).
