> LOCKED DECISIONS + BUILD SEQUENCE: see PIPELINE-TTS.md (read after any context compaction). Avatar = Ditto variant C.

# Lab log: TTS and talking-head candidates (started 2026-11-14)

Goal (Jim, 2026-11-14): more reliable audio without XTTS artifacts; a more fully animated avatar than mouth-only. Not monetized, so research/non-commercial licenses are acceptable.
Where: Loki (RTX 4080 SUPER 16 GB, 64 GB RAM), D:\Claude\Assets\Diary\lab\ (uv env per model: env-<name>; HF cache in lab\hf; outputs in lab\out\<model>\). Brokkr = 2x GTX 1080 Ti 11 GB (Pascal), no uv; used only where a model fits.
Test set: lab\testset\pl.json (11 sentences: known problem lines "Wieczorem składamy się na trzy litry wina", "Idziemy spać o wpół do dziesiątej", 2 very short names, medium, 2 long ~200+ chars) and en.json (9 sentences, from Ep3/4 EN prep texts). Voice reference: 11 s clips of the current XTTS voice (lab\refs\ref_pl.wav, ref_en.wav) so cloning targets the project voice. Fixed seed 1234.
Scoring: lab\score.py (Whisper medium, same as pipeline): per sentence WER vs expected, inserted words (esp. trailing = XTTS gibberish signature), largest inter-word gap, "clean" = zero errors. Whisper cannot hear clicks/pops, so listening notes below are still the real test.

## Language/license screen (from web research, 2026-11-14; unverified until tested)
| Model | Polish? | License | Fit on Loki 16 GB | Note |
|---|---|---|---|---|
| XTTS-v2 (baseline) | yes | Coqui CPML (non-commercial) | yes | known trailing-gibberish on short sentences |
| Chatterbox Multilingual | yes (model card lists Polish) | MIT | yes | claims fewer hallucinations in V3 |
| Fish Audio S2 Pro | yes (80+ languages claimed) | research, non-commercial | bf16 ~24 GB no; FP8 ~12 GB (Ada ok) | install heavier (SGLang / ComfyUI node / s2.cpp GGUF) |
| Voxtral TTS (Mistral) | NO (en fr de es nl pt it hi ar) | non-commercial weights | ~16 GB | EN-only candidate |
| Qwen3-TTS | NO (zh en ja ko de fr ru pt es it) | Apache 2.0 | 1.7B ~6-8 GB | EN-only candidate |
| IndexTTS-2 | not checked | not checked | not checked | duration control |

## Setup friction log
- Chatterbox: `uv pip install chatterbox-tts` pulled CPU-only torch 2.6 on Windows -> "Torch not compiled with CUDA" -> reinstalled torch/torchaudio 2.6.0+cu124. Then Resemble watermarker (perth) was None until `setuptools<81` was added (pkg_resources). Model download via HF (~GBs) fine. Total ~25 min of fiddling.

## Setup friction log (continued)
- VoxCPM2: smooth (`pip install voxcpm` + CUDA torch reinstall); seed kwarg unsupported.
- MOSS-TTS: needs Python 3.12 (uv's managed 3.12 install had a broken minor-version link; `uv venv --python 3.12` still produced a working venv), torch 2.9.1+cu128, transformers 5.0.0 (not pulled by `pip install -e`), `--index-strategy unsafe-best-match`, and `torchaudio.load` needs torchcodec (worked around by patching it with soundfile in my script). Loads remote code from HF (trust_remote_code). ~2 h total fiddling; most fragile install so far.
- Loki: no ffmpeg originally -> installed Gyan.FFmpeg via winget (Jim OK'd adding tools). torchaudio on Windows has no audio backend -> use soundfile.

## Results (fill as runs complete)
Same 11 PL + 9 EN sentences, seed 1234, Whisper-medium scoring. Note: Whisper writes digits ("7", "100 km") where the text says words, so a few EN "errors" are formatting, not speech faults.
| Model | Lang | clean / n | mean WER | trailing inserts | gaps >1 s | speed (GPU) | Jim listening notes |
|---|---|---|---|---|---|---|---|
| xtts_1take (baseline, project latent, 1 take, brokkr 1080 Ti) | pl | 4/11 | 0.151 | 4 | 1 | ~0.25 s per s of audio | |
| xtts_1take | en | 5/9 | 0.032 | 0 | 0 | ~0.25 s per s of audio | |
| chatterbox multilingual (ref = 11 s XTTS clip, Loki 4080S) | pl | 2/11 | 0.491 | 0 | 0 | ~0.5-1.2 s per s of audio | |
| chatterbox | en | 5/9 | 0.045 | 0 | 0 | same | |
| voxcpm2 (OpenBMB, 2B, Apache-2.0, ref = same 11 s clip, controllable cloning, cfg 2.0, 10 steps, no torch.compile, Loki 4080S) | pl | 4/11 | 0.127 | 0 | 0 | ~1.5 s per s of audio (48 kHz out) | |
| voxcpm2 | en | 5/9 | 0.032 | 0 | 0 | same | |
| moss15 (MOSS-TTS-Local-Transformer-v1.5, 4B Qwen3 backbone, Apache-2.0, ref clip, Loki 4080S bf16/SDPA) | pl | 2/11 | 0.180 | 1 | 0 | ~1.3 s per s of audio (48 kHz out) | |
| moss15 | en | 4/9 | 0.036 | 0 | 0 | same | |
| STRESS 60 PL sentences (spoken-form Ep1 text, seed 1234): xtts_1take | pl | 27/60 | 0.112 | 19 | 1 | | |
| STRESS 60 PL: voxcpm2 | pl | 25/60 | 0.101 | 0 | 0 | | |

Findings so far (2026-11-14 18:00):
- Chatterbox Polish is clearly worse than XTTS on Whisper accuracy: it garbles ł/ą/ę words ("składamy" -> "skoadamy siatem", "wpół do dziesiątej" -> "Pie of Patrzezio"). Not a candidate for PL (unless a Polish language-pack finetune exists; to check). Whisper listened to a reference that is itself XTTS Polish, so reference quality may matter; not yet tested with a different reference.
- Chatterbox English is on par with XTTS by Whisper (errors are digit formatting and the names Sadecki/Dzierzyk/Judy). No trailing inserts in either. Listening comparison needed for naturalness and artifacts.
- XTTS single-take baseline already hits trailing-gibberish on 4 of 11 PL sentences, which confirms the problem the tail trimmer works around.
- Jim 2026-11-14: using different models per language is acceptable.

- VoxCPM2 (18:25): best Polish result so far. All its PL "errors" are formatting/normalization ("31 grudnia", "w pół", name Pisulewski heard as "Tastan") with ZERO inserted words and zero trailing gibberish; XTTS single take inserted junk words on 4 of 11 sentences ("pancicimy", "Bunto", ...). English on par with XTTS. Apache-2.0 (commercial OK too), 2B, ~8 GB VRAM, 48 kHz. Setup: `pip install voxcpm` + same CUDA-torch reinstall; `seed=` kwarg is not accepted by generate (seed via torch.manual_seed); first call 40 s warmup. Slower than XTTS (about 6x) but a 13-min episode would be ~20 min.
- Scoring caveat: Whisper cannot hear clicks/pops or odd prosody, so this only proves no extra WORDS; Jim's listening is the arbiter.
- Candidates added from search: MOSS-TTS (lists Polish, zero-shot cloning), Zonos2 (permissive, languages unchecked), OuteTTS 1.0 and VoxPolska-Auralis (Polish-specific, per Awesome-Polish-TTS list). EN-only extras: Qwen3-TTS, Voxtral TTS, IndexTTS-2 (en/zh only).
- Loki tooling added: ffmpeg (winget Gyan.FFmpeg), at Jim's OK.

## Talking-head candidates
Source image: pipeline/face/bust_WA0003.jpg (approved 512 bust crop). Audio: 11 s PL/EN clips (lab\refs). Outputs in lab\out... lab\video\.
| Model | License | Setup effort | Speed (4080S, shared GPU) | Output | Notes |
|---|---|---|---|---|---|
| Ditto (antgroup/ditto-talkinghead, PyTorch backend, v0.4 hubert) | Apache-2.0 | Moderate: uv py3.10 + torch 2.6 cu124 + deps (einops, librosa, onnxruntime-gpu, ...); checkpoints from HF digital-avatar/ditto-talkinghead (ditto_pytorch + ditto_cfg only, no TensorRT); needed a lab-only patch: Cython `core/utils/blend` replaced with numpy alpha-blend (no MSVC on Loki; original saved as __init__.py.orig); ffmpeg must be on PATH for the audio mux | 275 frames (11 s) in ~65 s while sharing GPU | 512x512 25 fps, full frame incl. background (putback) | Keeps Stefan's likeness and photo texture; head tilt/shift, expression, blinks come from the model. Tunables found in code: emo, drive_eye, delta_eye_open_n, smo_k_s, sampling_timesteps, crop_scale. First look: subtle head motion, identity stable. Lip accuracy and "life" need Jim's eyes. |

- STRESS TEST (19:15, 60 Polish sentences, single take each): XTTS inserted extra words in 9/60 sentences (ins>0) and shows trailing junk words on 19/60 by the trailing-insert count (some are number-format differences); VoxCPM2 inserted a word in 1/60, trailing 0. Real VoxCPM2 defects seen: a few unusual names/place names run together or slightly mispronounced (Czortków, Triest), "O świcie" slurred to one word, one stray leading word. "Clean" counts are similar (27 vs 25) only because Whisper writes numbers/abbreviations differently; the artifact metric is the difference. XTTS pipeline currently needs 8 takes + ASR pick + tail trim to hide this; VoxCPM2 may need only 1-3 takes.
- Not yet tested: VoxCPM2 with prompt_text ("ultimate cloning", needs reference transcript), different cfg/steps, torch.compile speedup, longer sentences > 230 chars, retake variance across seeds, Fish S2 (needs ~12 GB FP8 route), Zonos2, OuteTTS.

## 2026-11-14 evening update

Tooling: Visual Studio Build Tools 2022 (C++ workload, MSVC 19.44) installed on Loki; uv 0.13.8 installed on brokkr. Ditto's numpy blend patch is still in place (not yet replaced by the compiled routine).

| Test | Where | Result |
|---|---|---|
| voxcpm2 on brokkr (GTX 1080 Ti 11 GB, Pascal; torch 2.14.1+cu126 works on sm_61, fp32/default dtype) | brokkr GPU0 | PL clean 4/11 meanWER 0.143, tail_ins 0; EN clean 6/9 meanWER 0.030, tail_ins 0; matches Loki scores within noise |
| speed | brokkr vs Loki | brokkr 1.77 s per s of audio (20 items, 202 s for 114 s audio); Loki ~1.5 s per s; so brokkr is a usable TTS lane |
| Ditto + voxcpm2 audio, PL 44.8 s | Loki 4080S | A neutral 94 s (2.1x), B sad 93 s (2.1x), C steps100 126 s (2.8x) |
| Ditto + voxcpm2 audio, EN 56.9 s | Loki 4080S | A 118 s, B 117 s, C 159 s (2.8x) |
| lipanim (current mouth-only) PL 44.8 s | Loki CPU | 66 s for 1120 frames |

Jim (21:28): variant C (sampling_timesteps 100) looks best: no audio artifacts, lip sync with head movement very good.
Long-run test started 21:50: 5.6 min EN narration (ep03 p2-22..25, 54 chunks of <=200 chars, 0.3 s chunk gaps, 0.5 s paragraph gaps), VoxCPM2 on Loki 335 s audio in 480 s incl. load; Ditto C render of it in progress (checks drift, memory, seams).

## 2026-11-14 night: tone consistency and non-speech artifact (ep03 p2-24, VoxCPM2 on Loki)

Problem (Jim, from the 5.6 min long render): vocal tone swings from entry to entry (chipper vs somber, not proportional to text); at 3:35 a non-voice suspense-like tone after a date while the avatar nods silently.
Cause of the artifact: the Mar 11 entry has no text, only a date. The date-only chunk was generated alone and the model kept producing non-speech after the words ended (v0: 3.7 s of audio after the last word; Mar 8 chunk 1.8 s). Fix: fold date-only lines into the next entry; automatic check: flag chunks with >1 s after last whisper word.
Tone test (same seed 1234, ref = same 11 s clip, cfg 2.0, 10 steps):

| Variant | Chunks | f0 sd (Hz) | f0 mean | rate sd (c/s) | tail flags |
|---|---|---|---|---|---|
| v0 original chunks (date lines alone) | 17 | 11.5 | 100.6 | 2.21 | 2 |
| v1 merged date lines | 8 | 12.4 | 96.9 | 1.20 | 0 |
| v2 merged + style "(calm, steady documentary narrator, even pace, understated emotion)" | 8 | 8.8 | 99.3 | 1.09 | 0 |
| v3 merged + ultimate cloning (prompt_text = ref transcript) | 8 | 8.8 | 110.5 | 1.78 | 0 |

Reading: merging removes the artifact; the style instruction gives the lowest pitch and rate variance; ultimate cloning raises mean pitch (~+11 Hz vs v2) and has more rate variation. Whisper heard "Grzesi Skowiak" in v3 (name pronunciation split). Caveats: n=8, median f0 is a crude proxy for tone; Jim's ear decides. Files: lab\tone_out\*.mp3; scripts gen_tone.py / an_tone.py.
Next: per-entry tone tagging mapped to a small style set; generate the whole page with v2 settings and compare with Jim's listening notes.

Correction (Jim, 23:58, by ear): v2 (style instruction) still has audible tonal variance, so the pitch/rate numbers above overstated it; v3 (ultimate cloning: reference clip + its transcript as prompt) is very consistent. Use v3 settings (prompt_wav_path + prompt_text + reference_wav_path, merged date lines) as the English baseline. Metric lesson: pitch sd and rate sd do not capture perceived tone; Jim's ear is the arbiter.
Names: EN pronunciation of Polish surnames sounds like an English reader seeing them written; PL is accurate. "Orange" (French town) is spoken as the colour. Testing three treatments per name (plain / diacritics or "town, France" / phonetic respelling), file set out\names.

Names test result (Jim, 00:07): for Polish surnames sometimes the diacritics form (T1) and sometimes the phonetic respelling (T2) sounds best; for French town names (Orange, Gigondas) T2 respelling is always best. Decision: per-name pronunciation lexicon (name, chosen TTS spelling, context note), built from a review page with both candidates; applies only to TTS input, never to displayed text. Orange needs a context mark (town vs colour).

## 2026-11-15 name review (00:58)
Playback finding: Jim's viewer rejects <audio> elements for data and blob URLs ("Media load rejected by URL safety check", error 4); Web Audio API (decodeAudioData) works. Use Web Audio for all listening pages.
Inventory (names_inventory.json): 388 entries = 258 surnames (incl. spelling variants), 43 given names, 19 Polish towns, 68 foreign places. Found by (a) curated Polish-side scan and (b) scanning the English text for capitalised non-English words (wordfreq), which added ~90 surnames.
Clips: 708 (T1 diacritics + T2 rule-based respelling for Polish-origin names; T2 hand-made respelling for foreign places), v3 voice settings, ~3.6 s per clip. Review pages lab\review\names_review_1..7.html sent; Jim's picks will become the pronunciation lexicon.

## 2026-11-15 overnight results
- EN long v3 (ep03 p2-22..25, date lines merged, ultimate cloning = prompt_wav + prompt_text + reference): 37 chunks, 294.8 s audio generated in 446 s on Loki (1.5x); tail check: 0 flags (all chunks <0.4 s after last word); f0 sd 10.6 Hz, rate sd 3.0 c/s (rate sd inflated by short chunks). Ditto setting C render: 818 s for 295 s audio (2.8x). Files: video\ditto_ep03_long_en_v3_C.mp4, tone_out\ep03_long_en_v3.mp3.
- Whisper heard names mangled even in v3: "Waltzack and Miller" (Walczak, Miler), "Gigand as" (Gigondas/Gigadas), "Stacey Seal" (Ste Cecile), "Grzesi Skowiak", "Kruczynski" ok. Confirms the need for the pronunciation lexicon.
- PL tone test on brokkr (both GPUs in parallel, 13 chunks, 1,456 chars, same March entries; ref_pl transcript from Whisper is imperfect: "31 grudnia ... O!"): plain 199 s, ultimate 216 s (Pascal, one GPU each). Files: tone_out\tone_pl_plain.mp3, tone_pl_ultimate.mp3. Awaiting Jim's ear.
- Pipeline fix notes: merge date-only lines into next entry; tail check per chunk; ultimate cloning = baseline candidate for EN pending PL verdict.

Backup note (02:25): milestone backup committed 7f73fec; NAS robocopy (D:\Claude -> X:\Journals-Project\D-Claude, /MT:8, excludes only __pycache__ and .venv) still running after 35 min because the lab folder now adds ~52 GB of re-downloadable material (hf model cache 24 GB, five env-* venvs ~26 GB, ditto checkpoints 2.2 GB). The brokkr copy and git push follow it in the script. Suggest excluding lab\hf, lab\env-*, lab\ditto-talkinghead\checkpoints from backup.ps1 (Jim's decision; not edited).

## 2026-11-15 backup prune
Deleted from NAS (X:\Journals-Project\D-Claude) and brokkr (~/diary-backup/D-Claude) copies: lab/hf, lab/env-* (chatterbox, ditto, moss, score, voxcpm), lab/ditto-talkinghead/checkpoints. Now excluded by tools/backup.ps1. Originals on Loki untouched. brokkr disk after: 67G used of 1.9T.

## 2026-11-15 names review done
Jim's picks for review pages 1-7 saved as lab\lexicon_names.json (388 entries; built via lab\mk_lexicon*.py from lab\picks_page*.txt). Open: Grześkowiak respelling, G-RZ sound test (Grzyb, Skrzypek, Grzegorzewski, Brzozowski), Hankiewicz/Sikorski option-1-vs-hint check, Carpiagne variants, Orange needs context mark in applier.

## 2026-11-15 layout decision
Jim: oval (soft mask) preferred over full square crop; Ditto replaces old lip animation; Ditto full-time on screen is feasible (~2.7x realtime).
Jim confirmed: Ditto replaces the old mouth-only lip animation (head mobility is the deciding factor).

## 2026-11-15 voice decision (EN)
Jim LIKES English read through the Polish-voice reference (Polish-accented English, grandfather's voice). Picked seed 1235 variants for chunks 0,1,7. Chunk 3 garbled after 'parish priest' in ALL clips (hymn title + parenthetical) - fix via hymn lexicon entry. English abbreviations must expand: 'Ste. Cecile' -> 'Saint Cecile'.

## 2026-11-16 (Jim, listening notes)
- Period-FX presets (pipeline\period_fx.py) judged good: add a vintage layer and tame the baritone's bassiness. Plan: use degrees of treatment as scene context - lightest (L) for barracks/safety, heavier (M) for travel/outdoors/field (H kept in reserve). Assumed mapping L/M for Jim's '1/2' - confirm.
- Older portrait (WA0005) rejected for Ditto: off-axis gaze, eyes don't move; younger portrait (WA0003/bust.jpg) chosen, also fits present-tense diary.
- 'kh' start artifact still audible, especially before incompatible sounds; mirror-image of the G-RZ problem (soft g + sh/zh not coupling). Trim-to-first-word detector (Whisper timestamps) did not isolate it; energy detector only cut 2/13 chunks in the 2-min sample.
- Breath-before-long-sentence idea queued for trial (synthetic breath variant rendered, B2).
- 2026-11-16 emotion cues: little audible difference to Jim, more artifacts; ultimate+cue reads the cue aloud; exciting free cue liked, happy cue shifts accent (Japanese-sounding). DECISION: parked - revisit only after other work; default plan is faithful voice + period FX.

## 2026-11-16 (evening) status
- Polish normalizer: eight Morfeusz-revealed case fixes applied (pl_text.py); Morfeusz agreement 354/382 = 92.7%; no Ep1 chunk text changed, so tone_out\ep01_pl_v2.mp3 (112/113 chunks, 21.6 min; e01pl057 'Schallim' missing, likely Whisper false alarm) stands. Sent to Jim. No period FX applied yet.
- Jim: the audio starts with the 'kh' artifact on chunk 1; he finds it funny and may want it kept. Decide keep/cut when assembling final.
- FX mapping (Jim): preset L = barracks/safety, M = travel/outdoors; H reserved. Breath-before-long-sentences still undecided.
- Ep1 EN rebuild still waits on Jim's picks: hymn (audition_en_fix.html), G-RZ (audition_grz.html), Cymerman 'Symerman'; 17 failed chunks need lead-in method with an English lead word + digit-tolerant checker; strip '(photograph)' and '/signed/' placeholders.
- Video composition for Ep1 (started): research-B2 holds CATALOG ONLY (maps-catalog.csv 38 rows, ~25 for Ep1; events-by-date 32 Ep1 events; M1-M21 media key). On disk: newsreel\ (3 mp4: Universal 803, 807, USHMM War Dept bulletin 48). Gaps with no authoritative media: Chelm/Luck raids, Romanian crossing, Bucharest, Yugoslavia-Italy train, sandbagged Paris, Dec 1939 Coetquidan visit.
- Jim to-dos: USMA licence confirm for West Point atlas maps; Commons PD policy decision; hand-check IWM items (HU 30523, HU 109706, HU 128179, 205039122, album 205409289); pick newsreel opener; optional scans after Thanksgiving.
- Proposed next step (awaiting Jim's go): Ep1 shot list = Whisper-timestamp the PL audio per page/event, map to storyboard slots (0:12, 2:50, 4:46, 6:40, 7:28, 13:56, 16:26, 20:52, 25:51), maps, stills, events table; treatments: oval avatar over notebook page / map with route marker / archival media; flag gaps.

## 2026-11-16 (late) Jim's v2b listening notes and fixes
- Overall impression EXCELLENT. 'kh' at chunk starts (4:14, 4:29, 5:01, 5:15, 6:57, 8:26, 9:04, 9:14, 9:29, 10:00, 15:17, 15:36, 21:10, 21:39) were in v2b; 64 chunks without lead-in were re-rendered with lead-in in v3 (ep01_pl_v2.mp3, 22:29) - to verify by ear.
- Fixed in normalizer (pl_text.py): Chelm -> 'Helm' (soft h, Jim's ear); 'sp[osob' bracket typo; 'z gener.' -> 'z generalem' (the 10:10 cut-off was also because chunk e01pl057 'Schallim' had been dropped from the build); 'P.Z.L.' -> 'Pe Zet El.'; slash dates like 15/XII/1939 now end with 'roku' (16:58 garble was a dangling ' .'); stray ' .' cleanup; e01pl025 had been excluded by a first-word false alarm and is now included (check by ear).
- Photo captions (e.g. 16:23 left-to-right naming of a photograph): keep the photo on screen while spoken; need text-to-notebook-image correlation (Images\1-x.jpg); if the photo is missing, omit the caption from the video.
- Lists of consecutive empty days ('20th, 21st, 22nd nothing of note') stay: Jim likes the sense of idle time passing.
- Terminology research: research-B2\sources-ledger.md (credits ledger); next = scan diary for abbreviations and cross-check against T1-T3 sources.

## 2026-11-16 Lessons and conclusions (consolidated)
- Job texts are FROZEN normalized snapshots (jobs\ep01_pl2.json). Changing pl_text.py does nothing until retext.py compares normalize(raw from ep01_pl.json) with the job text; run `retext.py` to list, `retext.py --apply` to update, move old wavs, reset status, set lead "Tak.", rerun run_pl2.ps1. ep1_chg.py only tests idempotence of normalize on already-normalized text and can miss changes.
- Every audible "kh" was a chunk start without the lead-in; the lead-in method on all chunks fixed it (Jim: v3 sounds perfect).
- A chunk that fails the automatic check is dropped from the concat and leaves an audible cut-off (e01pl057 'Schallim' -> sentence ended at 'gener'; e01pl025 'Stamtad'). Whisper first-word mismatches on respelled names are usually false alarms: list excluded chunks and decide by ear instead of silently dropping.
- Normalizer additions today: baon -> batalion (all forms), Panc. -> pancerny by case, roman unit numbers -> ordinals, "pod dow." -> "pod dowodztwem", "N-go" ordinals, Zamk. -> Zamkowa, Otwock -> Otfotsk, Chelm -> Helm, "z gener." -> generalem, P.Z.L. -> Pe Zet El, "sp[osob" bracket typo, slash dates end with "roku", stray " ." removed.
- Research method: Google AI Overviews are leads only (invented 'Dtwo', 'Dca', capitalization rule, bpanc). Real sources: Zolnierze Niepodleglosci abbreviation list, Ostrycharz ranks/abbreviations (opened via the browser; fetch tool is robots-blocked), polishforcesinbritain.info table. Google Search/Scholar worked in the built-in browser without CAPTCHA; parallel preview_start calls collide into one tab, use tabs_create per tab. Ledger: research-B2\sources-ledger.md.
- Ops: pl2.log is held open by the pipeline (Add-Content in a pipe): poll with process counts and mp3 timestamps instead; keep tool waits under ~80 s; weekly token allocation was 78% on 2026-11-16 (today about 10%): keep tool polling and web research lean.
- Backup script: tools\backup.cmd (excludes models, envs and caches).

## 2026-11-18 budget plan
Weekly allocation 85% on Wed 11-18. Wed: token-conservative only (fix listen issues, English Ep1 rebuild by script/GPU, local abbreviation scan). Thu (new tokens): back-translation check, Ep1 shot list, composer build, optional Notebook 2 OCR pilot. Three resets held in reserve for over-use next week; Claude flags at ~95%, never triggers a reset.


## 2026-11-18 (day) decisions
- Jim: keep "baon" as jargon in Polish; English uses "BN" (spoken Bee-En). Not yet applied in en_text.
- Audition picks: hymn = C (Polish title 'Boże, coś Polskę'), Saint/abbreviations/Orange = A (assumed = current default). Hymn sentence is NOT in Ep1 (EN line 349, later episode). en_text.py default hymn now 'pl' (backup en_text.py.2026-11-18.bak).
- FX presets confirmed: L = barracks/safety, M = travel/outdoors.
- EN Ep1: 12 failed chunks (mostly 'He…'/'Mr.') re-queued with lead 'Well.' (jobs backup ep01_en2.json.2026-11-18.bak); relaunched 14:23.
- Downloads approved by Jim: research-B3\downloads (V01-V06 archive.org, V07 USHMM stream after NARA found not digitized; Time Inc. donor-copyright caveat noted in manifest). Wikimedia 429: UA now includes contact email, 12 s pacing, honors Retry-After.
- Captions in retyped text: EN lines 123/125/127/182 (Jan 1940, Ep2) and PL line 64 (Ep1, 15/XI group photo) exist; (photograph)/(zdjęcie) placeholders elsewhere.
- 2026-11-18 14:37 Jim: G-RZ names use option B (English respelling, 'good enough'); C (Polish splice) had trailing 'kropka' from a bad cut and the reference frame used nominative after 'do' (needs genitive) - redo later only if time permits with nominative frame ('Nazwisko: Grzyb.') and cut at next-word start. Polish text itself keeps declined surnames; normalizer leaves surnames alone.

## 2026-11-19 00:32 Jim's listening notes on ep01_pl_v3.mp3 (pacing + fixes TODO; do after 9:00 refresh)
Overall: 'great', voice quality good, no garbles; remaining issues are pacing/pauses + a few words.
Chunk-level re-render (seed change): e01pl000 (10 s pause too short, 16 s dropout), e01pl004 (57 s long gap 'wałem ... Wisły'), e01pl037 (7:17 odd long pause before 'Makabi'; 7:24 'wf stadion' read 'vef').
Text/respell fixes: CHEWROLET -> read 'Szewrolet' (TTS said 'Hewrolet', e01pl042); 'Kolacej' (raw text has the j; TTS dropped it -> respell ~'Kolatsej', keep raw for subtitles, e01pl047); Schally: 'Schallego/Schallim' -> 'Szalego/Szalim' (Kazimierz Schally, historically notable, e01pl056); 'wf' = W.F. read 'wu-ef' (proposal, not yet confirmed); 'plutonowego' keep as written.
'panna panna' IS doubled in raw PL text -> keep in Polish; EN version should say 'Lady Bride' (EN currently 'the bride').
'Makabi' = sports field name in raw text (Maccabi club) - keep.
Pacing engine (new, Jim): treat pauses as spaces; comma = 1 unit, period = 2 units (double), paragraph/date after caption = longer; pause after each name in rank+name lists (~20:40); longer comma pause where next word gets lost ('...w P.Z.L., w Mielcu', 13:56). Run-ons with NO period in raw text (7:30 'do obozu | ja już zdecydowałem', 13:08 'baraku B-15 | z tamtąd'): decide whether to add punctuation in audio script only. Expect episode length to grow.
Research TODO ('wall of fame'): people Stefan met (Gen. Schally, Gołębiowski Władysław, Szpak Dominik (worked at PZL Mielec), Walczak, Baranowski, Gulin, Kryński, Kurnik, Pisulewski...); photo at ~16:23 (page 2-2) with names L->R: crop original + index mentions of each person; note PZL Mielec existed pre-war (1938) so 'po zwolnieniu' may mean discharge before the war, not post-war retrospective (flagged to Jim).
- 2026-11-19 00:51 Applied Jim's approved fixes (pl_text FIX3_PASS; backup pl_text.py.2026-11-19.bak): Kolacej->Kolacje (voiceover+PL subtitles; original typo shown on screen from Notebook 1), 'wf stadion' -> 'wu-ef stadion', CHEWROLET -> Szewrolet, Schally -> Szali/Szalego/Szalim, periods added in audio script for run-ons ('do obozu. ja już…', 'baraku B-15. z tamtąd…'). Re-rendering e01pl000/004 (glitch re-roll) + 037/038/042/047/056/057/068 -> ep01_pl_v4.mp3. EN TODO: 'the bride' -> 'the lady bride' (panna panna, Jim: dry wordplay, ask whether other such moments exist); EN 'Kolacej' n/a. Jim: PZL 'zwolnienie' is contemporary (off-duty work when war broke out).

## 2026-11-19 01:45 Jim's notes on ep01_en_v2.mp3 (the 130-chunk build)
- Brothel sentence missing = e01en064 (failed in v2; present in v3). Garbles: e01en007 (Garwolin respell 'Gahrvohleen', 1:02), e01en013 ('Toward morning' -> 'twor morning', 1:43), e01en073 (11:39), e01en083/084 (13:22 after Coetquidan, 'fifteen'). All re-rolled in ep01_en_v4 (seed+523, lead 'Yes.'), plus e01en014 (Chelm: Jim wants 'Hewm' = soft H, e as in hen, w like oo, hard m; current respell 'Hewm' still heard as 'Hewn/Hewm' -> audition variants after refresh).
- Text edits applied: 'the young lady' -> 'the lady bride' (e01en061); 'enrolled' -> 'enlisted' (e01en068).
- OPEN: Stefan's surname 'Pisulewski' (Pee-soo-LEV-ski) is respelled 'Peesoolevskee' in EN but heard 'Pisulswski' (17:05-17:15, chunks e01en105/106) -> try Polish-voice splice or hyphenated respell; names mispronounced after 17:30 not yet reviewed. 'two' read 'tfo' (4:33), 'politaly' (4:54), thick accent at 9:41 and 11:39 = accent observations, no action unless Jim says. Jim paused listening at 17:30.

- 2026-11-19: Jim approved pacing unit 0.4 s (+ extra pause for Surname Given-name), BN in EN, Pisulewski Polish-voice splice, V08-V12 download. V08-V12 downloaded (V11/V12 via detached job lab\dl_v11_12.ps1; first run killed by tool timeout). NB1 photo map written (NB1-PHOTO-MAP.md).

- 2026-11-19: BN decision: plain 'BN' (Jim: no difference between BN/Bee-En/B.N.). Applied by lab\fix_en_bn.py to e01en003,004,010,013,018,053,096 (job backup ep01_en2.json.2026-11-19b.bak; old wavs in out\ep01_en2_prev\*_v4bn.wav). NOTE: any rebuild of ep01_en2.json via mk_en2.py must re-run fix_en_bn.py. Pacing engine lab\concat_paced.py (unit 0.4 s, Surname Given-name 0.25 s, I_GAP 0.15 s after 'I' in EN).

- 2026-11-20 00:15 avatar test (base/B/C) done; contact sheets V01-V12 done; Commons 429 backoff, music download script lab\dl_music.ps1 running (Commons: honor Retry-After).

- 2026-11-20 10:46 Jim decision: improved portrait C (GFPGAN v1.4 w0.8, lab\src\bust_C.png) is the avatar source for Ditto variant C video generation; no substantial difference vs B, both better than original. Test: lab\review\avatar-test\ditto_C_C.mp4. Handoff: HANDOFF-EP1-BUILD.md.

## 2026-11-20 music retrieval (Ep1 series background)
- Commons: built-in browser plays upload.wikimedia.org files but cannot save them; one scripted test still 429 (Retry-After 120). Commons CC0 Chopin set (Musopen) NOT retrieved; needs Jim's manual saves or a later retry.
- archive.org scripted download works (descriptive UA, 3 s spacing). 12 files in D:\Claude\Assets\Diary\music, all logged in licenses.csv (size verified >10 KB): Kalinka (Janpolski 1910 LOC), Chopin x3 (Godowsky 1916 and 1913 piano, R. Post cello 1921), Romanian x4 (Moskowitz doina 1916, Laicu hora 1921 x2, Orch. regala 1918), Polish x3 (Krakowiak 1911, Gdy narod do boju 1918, Mazur weselny 1918), French x1 (J'te veux, G. Milton, Pathe 1923). 45 s audition clips in music\audition.
- Licence evidence: LOC items carry PDM 1.0 plus LOC rights note (public domain, MMA). Godowsky A5800, R. Post and J'te veux carry only the uploader's PDM mark (recordings 1916/1921/1923, pre-1930 = US PD).
- OPEN: no genuine French musette/street organ. Leads: Charles Peguri "Pietro" c.1911 on FMA is CC BY-NC 4.0 (needs credit; no direct URL); Chevalier operetta sides 1921/1923 (archive.org dede21, lahaut23p, unchecked); Gallica. Not mixed into narration.
- Shortlist and evidence: Diary\SHORTLIST-MUSIC.md.


## 2026-11-20 Ep1 v7 audio + Ditto C video (agent run)
- Audio v7 (EN 1544.1 s, PL 1354.2 s): built with concat_paced.py U=0.4 via lab\run_v7.ps1 (log lab\v7.log, verify lab\verify_splice_v7.log). All 139 EN / 113 PL / 14 caption chunks were already ok, so nothing was regenerated; v7 wav and manifest files are byte-identical to v6 (same SHA-256). Job-file backups: jobs\*.2026-11-20-pre-v7.bak. Splice fallbacks: e01en070, 087, 109. Not yet reviewed by ear.
- Ditto variant C (100 steps, seeds 1024 reset per segment), portrait src\bust_C.png (handoff edited 10:46 to C; an interrupted first test used bust_B and was discarded). New scripts: ditto_ep_plan.py (cuts at largest pause near each 300 s, snapped to the 25 fps grid; writes video\ep01_<lang>_v7_C_segs\plan.json and refs\ep01_<lang>_v7_segN.wav), ditto_ep_run.py, run_ditto_ep.ps1 (-lang -ks 0,1,2). Render 2.8-3.3x realtime; GPU peak 1.6 GB allocated, 5.8 GB on nvidia-smi.
- EN: video\ep01_en_v7_ditto_C.mp4, 5 segs, video 1544.00 s vs audio 1544.05 s, 146 MB. PL: video\ep01_pl_v7_ditto_C.mp4, 5 segs, video 1354.12 s vs audio 1354.22 s, 124.7 MB. Segments frame-exact; concat is video copy plus AAC 192k from the v7 wav. Stills in video\ep01_*_v7_C_stills (not viewed by the agent). Lip sync and segment joins still need Jim's eyes.
- PIPELINE-TTS.md gaps: (1) section 1 (Avatar) says B (w0.5) under evaluation, handoff says C (w0.8): update to C. (2) verify_splice.py ids are not listed (section 6 lists listening spots only); I reused the id list from run_v6c.ps1. (3) No segmentation/concat step for long Ditto runs: document ditto_ep_plan.py / ditto_ep_run.py. (4) If nothing changed in the job files, v7 equals v6: say whether a rebuild is expected to differ. (5) device_bash is a Linux VM and cannot run the Windows envs; use the PowerShell tool on loki, detached jobs only.
## 2026-11-20 music retrieval, part 2
- Added: 4 string-quartet/cello beds (`music\strings`), Polish carol (Rydel 1919, LOC), 14 Chopin CC0 beds (`music\beds`), full Musopen CC0 Chopin library (214 MP3, `music\chopin_cc0`, source archive.org `musopen-chopin-complete-works-flac`).
- Licences logged: `licenses.csv` (31 rows), `licenses-chopin_cc0.csv` (214 rows); all rows checked against real files >10 KB.
- Kalinka: no PD instrumental/balalaika recording found; synth balalaika demo built (`Kalinka_synth_balalaika_demo.mp3`, 67 s, `tools\synth_kalinka.py`). Awaiting Jim's listen.
- Tempo list: `chopin-musopen-cc0-full.csv` (duration, librosa + Essentia BPM, onset/s, key). BPM values are algorithmic estimates (octave errors common); onset/s is the better calm-to-busy gauge. Nothing was listened to.
- Open: French musette gap; map visual; beds for Ep 10-12, 15; Kalinka demo sign-off.
