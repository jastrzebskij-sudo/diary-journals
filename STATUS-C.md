> **2026-11-20 UPDATE (supersedes older lines in this file):** current audio/avatar process and locked decisions are in PIPELINE-TTS.md. Avatar = Ditto variant C (100 steps) with restored portrait C (lab\src\bust_C.png, GFPGAN v1.4 w0.8); the 'pick the face portrait/model' item below is DECIDED. Ep1 EN/PL audio v6 exists (not yet reviewed by ear); v7 rebuild + Ditto video are in HANDOFF-EP1-BUILD.md. Last backup 2026-11-16.

# STATUS-C (2026-11-12 19:3x)
State: production skeleton complete: ASR + one-command audio pipeline on brokkr (validated), EN text prep + 67 s EN sample sent for Jim's listen-check, batch face render and assembly with --jx on loki.
Done: Whisper on brokkr GPU 0 (venv-asr, static ffmpeg); tools\c_brokkr_episode.sh (render -> Whisper pick -> deepen -> manifest, resumable, STOP file) reproduces v3 picks exactly (byte-identical picked audio); tools\c_tts_prep_en.py; tools\c_render_faces.ps1 tested on v3 (2.4 s per audio s); c_assemble.py --jx; ep01_p1_PL_v2.mp4; README-C-pipeline.md.
Next: Jim listen-checks EN sample (names Otvotsk/Vola/Yaronski/Garvolin are my guesses) and PL v3; then render Ep1 full both languages; Jim runs c_render_faces.ps1 overnight; optional: overlap ASR with render and use both brokkr GPUs for ASR.
Blockers: none.
Needs Jim: listen-check EN v1 (accent, cadence, name respellings) and PL v3 (Otwock, pacing); pick the face portrait/model; go before any full-episode run.
Flags: no push/upload done; Whisper pick is ~80% of compute (8-10 x real time for 8 takes); EN page 1 is 67 s, not 90 s (EN is ~20% faster than PL); could not delete scratch scripts tools\c_brokkr_asr_speed.sh etc. (no delete permission); ASR on loki no longer used.
Spend: this session about 1.2 h wall-clock, moderate token use.

## Update 2026-11-12 19:4x
EN voice search running on brokkr (unattended, STOP file /srv/tts-out/render/c-en-voice/STOP): 12 candidates, paragraph 1, 4 takes, gaps 0.5/1.0 s; round 1 (8) then round 2 (4 higher-pitch). First two (control, no-deepen) sent. ETA all done ~20:10. Finals: brokkr /srv/tts-out/render/c-en-voice/finals. Pipeline now has --gap-sent/--gap-para (env GAP_S/GAP_P), built-in speaker names, DEEPEN_ST=0.
Needs Jim: listen to the candidates; say when to pull and send the rest.

## Update 2026-11-12 21:4x - voice recipes locked by Jim
PL: latent c_Kumar65_Ilkin35_80_Damien20, deepen -1.0 st/bass +2, TEMPO 1.05 (pitch-preserving), gaps 0.3/0.7 s. EN: same latent, NO deepen, gaps 0.5/1.0 s, TEMPO 1.0. Archival tinny feel to be done by band-limit filter in assembly. 10 other EN candidates remain on brokkr (finals dir) unreviewed.
Needs Jim: go for full Ep1 PL+EN renders (about 3.7 h PL / 3 h EN compute at 8 takes).

## Update 2026-11-12 22:1x - full Ep1 overnight run launched
Brokkr: tools\c_brokkr_ep_job.sh runs 16 pages PL then EN (8 takes, seed 5000, PL deepen -1.0/bass 2/tempo 1.05/gaps 0.3/0.7; EN no deepen/gaps 0.5/1.0; 3 attempts per page, failures logged, run continues). Loki: tools\c_loki_ep_loop.ps1 (hidden PowerShell process, started 22:04) pulls each finished page, renders faces for WA0003 and WA0005, assembles mp4s into Assets\Diary\video\ep01\PL|EN. Page texts: Assets\Diary\tts\ep01_pl|ep01_en\pages (prep-report.txt per language). Computer must stay on.
Needs Jim (morning): listen-check, flagged sentences (video\ep01\needs-ear.txt), EN name spellings are first guesses; if loop stopped, restart it with the command in the script header.


## 2026-11-13 (audit)
Pipeline v0 orchestrator running on brokkr (queue/ledger/status); approach locked in. Retired: c_loki_ep_loop.ps1, c_brokkr_ep_job.sh (archived). Ep1 tail jobs and layout choice pending. See PIPELINE-SPEC v0.3 and STATUS-PIPELINE.md.

## 2026-11-16 CURRENT STATE (supersedes everything above; brokkr/SadTalker/XTTS-era notes are historical)
Stack now (all on loki, lab = D:\Claude\Assets\Diary\lab; envs D:\AI\envs\{voxcpm,ditto,score,nlp}; HF cache D:\AI\hf): VoxCPM2 "ultimate cloning" (ref_pl.wav + exact transcript) for BOTH languages (Polish-accented English); Ditto variant C 100 steps (younger portrait WA0003 only, feathered oval); Whisper medium QA; period FX presets (pipeline\period_fx.py L/M/H); Polish normalizer pl_text.py + pl_num.py (abbreviations, numbers/dates with case agreement, Morfeusz2 as validator, 92.7% agreement); en_text.py (numbers/dates, lexicon).
Ep1 PL audio: ep01_pl_v3.mp3 (tone_out; 113 chunks, 21.6 min), every chunk rendered with the lead-in word ("Tak." cut at the gap midpoint) to kill the start-of-chunk "kh". Jim: "everything I'm hearing sounds perfect"; he will do one full listen 2026-11-17. LOCKED unless the listen finds issues.
Ep1 EN audio: NOT rebuilt yet. Needs Jim's picks: hymn (audition_en_fix.html), G-RZ names (audition_grz.html); Cymerman = "Symerman" accepted (soft s as in Century/Cymbal; optional retest). 17 failed chunks need lead-in method + digit-tolerant checker; strip "(photograph)" and "/signed/" placeholders.
Decided by Jim 2026-11-16: younger portrait only; period FX L = barracks/safety, M = travel/outdoors (H reserved); emotion cues parked; Polish respellings: Otwock -> "Otfotsk", Chelm -> "Helm" (soft h), PZL -> "Pe Zet El", "baon" expanded to "batalion", "Panc." always expanded; keep consecutive empty-day date lists; photo captions: show the photo while spoken, omit the caption if photo missing.
Open: breath-before-long-sentences (undecided), "baon" jargon kept in places? (default: expand), composition (oval placement, FX per scene, captions, transitions, music, route maps), Workstream B media gaps and licences, terminology sources (research-B2\sources-ledger.md).
Housekeeping: repoint old drive.py/check_jobs.py/tts_jobs.py to D:\AI\envs; delete old env-chatterbox/env-moss/MOSS-TTS/old lab envs (needs Jim's approval); update PIPELINE-SPEC for the new stack.
