# 01 - Overview and roles

Last verified: 2026-12-08 (written from the live pipeline state on this date; script-level detail is in 04a/04b and was checked against source by separate passes).

## What is being built

19 bilingual (PL/EN) YouTube episodes from Stefan Pisulewski's WWII diary, Notebook 1 (1 Sep 1939 - 31 Jan 1942). Non-monetized family gift. Soft deadline 2026-12-15, hard deadline 2026-12-24. Each episode is ~20 min: the diary page images stay on screen with an avatar narrator (lip-synced, Ditto), page flips follow the narration, and archival images/newsreels are cut in at notable events. Scope per episode is defined once, in `Episodes\_series\partition.json`.

## Three actors

| Actor | What it does | What it never does |
|---|---|---|
| **Jim** | Owns facts, taste and rights decisions. Reviews at three gates, answers questions in flow files, listens to audio, picks media, approves releases. | Does not run scripts; does not need to open the pipeline folders. |
| **Claude** | Orchestrates: prepares text and flow files, applies Jim's answers, launches and monitors unattended runs (check-ins via scheduled messages), regenerates only what changed, remaps page flips, verifies results, keeps the logs (NOTES.md, Decision-Log, Lessons-Learned), researches media. | Does not decide facts, rights or taste; does not start expensive renders (video) without Jim's OK; does not commit git unless asked; does not contact archives or people without Jim's go-ahead. |
| **Tooling** | Deterministic scripts: text-to-jobs, TTS (VoxCPM), Whisper checks, trimming, concat, lip-sync (Ditto), compositor (ffmpeg), flow-file generation, the status collector. Runs on `loki` (Windows, one GPU). | Decides nothing; every script is re-runnable and backs up what it overwrites (see 04a/04b for exceptions). |

## Lifecycle of an episode

Gates are Jim's review points. A later stage never starts before its gate is passed; this is the main way we avoid re-rendering video.

| # | Stage | Jim | Claude | Tooling | Output |
|---|---|---|---|---|---|
| 0 | Scope | Confirms episode boundaries and titles | Runs partition tools, checks boundaries (auto prereq items) | `mk_partition*.py`, `mk_storyboards.py`, `mk_prereqs.py` | `partition.json`, storyboard, `Episode-NN_prereqs.json`, `00-Series-Overview.md` (generated, do not hand-edit) |
| 1 | Text prep | - | Builds spoken-text jobs and text-only flow files for EN and PL; seeds `Q:`/`C:` flags where the source is ambiguous; adds Source (scan links) | `mk_flow_text_ep.py`, `add_source_col.py`, `seed_flags_ep.py`, prep scripts | `Episode-NN_{PL,EN}_flow.md` (text only), `text\` overrides |
| 2 | **Gate 1: text flow** | Reads spoken text; answers every `Q:` and confirms `C:` (default yes) in the JIM cell; reviews new names for EN respellings | Applies answers to spoken text/overrides, logs decisions with reasons, re-runs prereq check | `apply_batch*.py`, `mk_prereqs.py` | Prereqs READY (all pre-voice items done) |
| 3 | "Go": voice build | Says "produce Episode N" | Runs preflight, launches the unattended chain, schedules check-ins, reports | `preflight_episode.py`, `mk_jobs_ep.py`, `verify_loop.py`, `tts_jobs2.py`, `check_jobs2.py`, `fixok_*`, `trim_edges.py`, `concat_paced.py`, `asr_chunks_ep.py`, `mk_flow_ep.py` | per-chunk wavs, `epNN_{pl,en}_vN_48k.wav` + manifest, per-chunk ASR, audio flow files with clip links |
| 4 | **Gate 2: audio flow** | Listens to clips from the flow file; notes pronunciation, pauses, numbers in the JIM cell | Applies edits, regenerates only changed chunks, new master version, stray-start scan, remaps page flips, snapshots flow files | same voice tools, `stray_scan.py`, `remap_pages_*.py` | Accepted master version (the audio is frozen here) |
| 5 | Media | Chooses intro/outro newsreel and photo cues; makes rights decisions | Researches candidates, fills `Episode-NN_photos.json`, updates Rights-Register | media-plan/cues files (see 08) | photos.json, rights entries |
| 6 | Video build | Says OK to render | Version bump (config, pages, archive compose chunks), launches the chain, monitors | `mk_config_ep.py`, `mk_pages_ep.py`, `ditto_plan2.py`, `ditto_run2.py`, `run_ep_video.ps1`, `gen_subs_ep.py`, `mk_desc_ep.py` | candidate video per language |
| 7 | **Gate 3: video candidate** | Reviews image choices and page/audio alignment | Fixes, re-composes (audio unchanged = no Ditto rerun) | compositor | accepted candidate |
| 8 | Release | Final OK | Packages `FINAL\`, archives prior versions, updates tracker/overview | `check_episode.py`, packaging | `FINAL\` files, descriptions, subtitles |

Rule of thumb that drove this design (Decision-Log 2026-12-07): most corrections are audio, so audio is reviewed and frozen before any video render; iterating one chunk is cheap, re-rendering video is hours.

## Who does what inside a review round (Gate 1/2)

1. Claude regenerates the flow file and tells Jim which file to open (`Episodes\NN-*\Episode-NN_{PL,EN}_flow.md`).
2. Jim fills the JIM column. Flags: `Q:` = needs an answer (blocks voice), `C:` = confirmation that defaults to yes.
3. Claude reads the JIM cells, applies them (spoken-text overrides, jobs patch, regeneration), writes its response in the CLAUDE column (changes are marked with a v-number note), and records any decision with its reason in `Episodes\_series\Decision-Log.md`.
4. Before any regeneration Claude snapshots the annotated flow files (`*.annotated-DATE-*.md`); regenerated flow files have empty JIM cells.

## Standing rules Jim has set (affect tooling behaviour)

See `Episodes\_series\Decision-Log.md` for the dated list with reasons. Highlights: transcribe the grandfather as written, errors included (weekday labels); every written date is spoken, with a full stop after it; dates with nothing under them say "Brak wpisu" / "No entry"; captions are narrated; numbers and dates spelled out in EN; written times spoken as written; EN voice keeps plain Polish names with respellings for places; whole-chunk ASR omission gate before Ditto; clips not in EN/PL need music or voice-over, silence only for profound impact.

## Where things live

See 06 for the directory layout. Short version: project data and episode folders in `D:\Claude\Projects\Diary`, heavy assets and lab code in `D:\Claude\Assets\Diary`, chain scripts and scratch in `D:\Claude\_home`.