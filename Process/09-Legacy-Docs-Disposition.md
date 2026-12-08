# 09 - Legacy docs disposition

Last verified: 2026-12-08. Scope: every markdown and doc-type file (plus the small csv/html/json documents that act as docs) in `D:\Claude\Projects\Diary\` root, `pipeline\`, `prompts\`, `tools\status\` and `Episodes\_series\`, and two dashboard/layout docs next to them (`status\open-items.md`, `Episodes\README.md`). Excluded: `.bak` copies, `_backup*`, `_archive`, `_to_delete`, `Archival-Images`, `Images`, code files. Nothing was moved or deleted; this table only classifies.

Status vocabulary: CURRENT (still right, keep using), PARTLY OBSOLETE (useful in parts; see the successor), OBSOLETE (do not use), HISTORICAL LOG (dated record, never rewrite), DATA (generated or curated data/lists, correct only as of its date).

Successors (all in `D:\Claude\Projects\Diary\Process\`): 00-README, 01-Overview-and-Roles, 02-Episode-Build-Runbook, 03-Data-Formats, 04a-Tooling-Text-Voice-Audio, 04b-Tooling-Video-Release, 05-Status-Page, 06-Environment-and-Ops, 07-Debugging-Playbook, 08-Rights-and-Media. At the time of writing, 01, 07 and 08 exist; the others are being written by separate passes, so a "superseded by" pointer to a missing file means "will be superseded by".

Key facts behind the judgements (all verified from the files named in the evidence column):
- Scope changed from 16 episodes (and an earlier Ep1-4 working set) to 19 episodes on 2026-11-30; page-aligned repartition on 2026-12-02; `Episodes\_series\partition.json` is the scope source (corrected 2026-12-07).
- Folder structure was restructured on 2026-12-05 (`Episodes\NN-Title\...`, `tools\epaths.py`); old docs that mention `episodes\NN.json`, `Storyboards\`, `Final\Episode-NN` are pre-restructure.
- XTTS, SadTalker and the brokkr orchestrator are retired; production is VoxCPM2 + Whisper checks + Ditto C + Windows compositor on loki.

## 1. Project root `D:\Claude\Projects\Diary\`

| Path | What it was for | Status | Superseded by | Evidence |
|---|---|---|---|---|
| `NOTES.md` | Append-only log of durable decisions by workstream (A/B/C) and date, 2026-11-11 to now | HISTORICAL LOG (still live: appended through 2026-12-08, as the project instructions require) | Decisions with reasons: `Episodes\_series\Decision-Log.md`; process: 02, 06 | Early lines describe XTTS/brokkr/SadTalker (retired); last entries 2026-12-08. Read newest lines first. |
| `BUILD-EPISODE.md` | Standard procedure "Let's build Episode N": preflight, go, unattended run with watchdog | PARTLY OBSOLETE | 02-Episode-Build-Runbook, 03-Data-Formats | Banner "PATHS CHANGED 2026-12-05"; still cites `episodes\NN.json`; describes 2 phases, not the 3-gate process of 2026-12-07 (Decision-Log); the 20-min `send_later` watchdog rule is still valid (see 06 section 8). |
| `PRODUCTION-SPEC.md` | Stage table, artifacts, mechanical gates (`check_episode.py`), config schema | PARTLY OBSOLETE | 02-Episode-Build-Runbook, 03-Data-Formats, 04b | Written 2026-11-30 and labelled "authoritative", but banner "PATHS CHANGED 2026-12-05"; refers to `episodes\partition.json` and `Storyboards\`; predates gates 1-2 (text/audio flow review) added 2026-12-07. |
| `PRODUCTION-GUIDE.md` | Consolidated Ep1 rules: voice, names, numbers, music, visuals, subtitles, packaging, tool limits | PARTLY OBSOLETE | 04a, 04b, 08, 06 | 2026-11-30; refers to `Final\Episode-NN\` and `drive2.py` (the running TTS job today is `tts_jobs2.py`); scope note only covers Ep1 cut; rule content on names/numbers/pacing is mostly still used. |
| `PIPELINE-TTS.md` | Locked Ep1 audio generation decisions (VoxCPM2, Ditto C), build sequence, pitfalls | PARTLY OBSOLETE | 04a, 06 | Banner "PATHS CHANGED 2026-12-05"; titled "Ep1 audio generation, locked state (written 2026-11-20)"; says ~80 s tool timeout (conflicts with other docs, see 06 section 7). |
| `PIPELINE-SPEC.md` | v0.3 pipeline design (brokkr orchestrator, XTTS/SadTalker) | OBSOLETE | PRODUCTION-SPEC (itself partly obsolete) then 02/03/04a | Banner "SUPERSEDED 2026-11-30"; line 198 samples "across all 16 episodes". |
| `STATUS-PIPELINE.md` | Early pipeline status page | OBSOLETE | 05-Status-Page (dashboard) | Banner "SUPERSEDED 2026-11-30"; says brokkr/SadTalker/XTTS design superseded; git-ignored. |
| `EP1-EP2-CODE-COMPLETE.md` | Ep1/Ep2 release-candidate checklist of 2026-11-25 | HISTORICAL LOG | 02-Episode-Build-Runbook; current state: dashboard | Banner "SUPERSEDED 2026-11-30 ... Kept as history". |
| `README-C-pipeline.md` | Workstream C README: XTTS on brokkr, SadTalker, assembly | OBSOLETE (history) | 04a, 04b | Banner "SadTalker/XTTS steps are historical; avatar is now Ditto C"; also "partly superseded" by `pipeline\orch.py` (itself retired); projections cover Ep1-4 only. |
| `LAB-LOG.md` | Lab log of TTS and talking-head bake-offs (VoxCPM2, Ditto, MOSS, Chatterbox) from 2026-11-14 | HISTORICAL LOG | Decisions in 04a, 06 | Banner points to PIPELINE-TTS; dated entries to 2026-11-20; hardware facts (loki GPU, brokkr 2x 1080 Ti) remain true. |
| `STATUS-A.md` | Workstream A (Notebook 2 transcription) status, rewritten 2026-11-11 | HISTORICAL LOG | none (Notebook 2 not yet in the 19-episode scope; see 01) | Dated 2026-11-11; pilot passes of three model transcriptions. |
| `STATUS-B.md` | Workstream B (archival images/clips) status, 2026-11-12 | HISTORICAL LOG | 08-Rights-and-Media (sources, licences) | Dated 2026-11-12; fetch queue state of that day. |
| `STATUS-C.md` | Workstream C (TTS, face, assembly) status | HISTORICAL LOG | 04a, 04b | Banner "2026-11-20 UPDATE supersedes older lines"; XTTS/brokkr content. |
| `RUNLOG-A.md` | Append-only run log, workstream A | HISTORICAL LOG | none | Entries 2026-11-11 to 11-12; file last written 11-12. |
| `RUNLOG-B.md` | Append-only run log, workstream B | HISTORICAL LOG | none | Entries to 2026-11-12; refers to old `Episodes\NN\archival-images` layout. |
| `RUNLOG-C.md` | Append-only run log, workstream C | HISTORICAL LOG | none | Entries from 2026-11-11 (first git baseline); last write 11-12. |
| `B-tasks.md`, `C-tasks.md` | Checklists per workstream with intent lines | HISTORICAL LOG | none | Dated 2026-11-12 and 11-13; every visible item ticked; XTTS-era tasks. |
| `HANDOFF-EP1-BUILD.md` | Prompt to start a fresh session that builds Ep1 audio v7 and Ditto videos | HISTORICAL LOG | 02-Episode-Build-Runbook | 2026-11-20; names `PIPELINE-TTS.md` as spec and Ep1-only directories. |
| `HANDOFF-MUSIC.md` | Prompt to retrieve public-domain music into `Assets\Diary\music` and log `licenses.csv` | PARTLY OBSOLETE | 08-Rights-and-Media, 04b | 2026-11-20; deadline text and Ep1-centric cue list; the licence-logging rule is still valid. |
| `SHORTLIST-MUSIC.md` | Music shortlist awaiting Jim's OK, with archive.org identifiers and licences | DATA | 08-Rights-and-Media | 2026-11-20 "awaiting Jim's OK"; Kalinka entry already downloaded and decided 2026-11-25. |
| `JIM-TODO.html` | Jim's tick-list web page | OBSOLETE | dashboard `status\open-items.md` (05) | Titled "to-do 2026-11-17", written 2026-11-16 night; Ep1-era items. |
| `JIM-TODO-2026-11-19.md` | Quick decisions for Jim on 2026-11-19 (pauses, "BN", surname) | HISTORICAL LOG | `Decision-Log.md` | Decisions of that night are now recorded there/NOTES; written 2026-11-19 01:45. |
| `Vision.md` | Living vision: look and sound, release plan, finale | PARTLY OBSOLETE | 01-Overview-and-Roles | Look/sound sections still valid; release-plan lines say "originally 5-16, now through 19" and flag "NEEDS JIM'S DECISION after 2026-11-30 rescope" for the Ep1-4/5 premiere. |
| `MAKING-OF.md` | Outline of the "making of" supplement episode (outline v0) | CURRENT (side project, not part of the numbered pipeline) | none yet | Status line "outline v0 ... off the Christmas critical path"; last write 2026-11-30. It cites STATUS-A/B/C, PIPELINE-SPEC (obsolete sources). |
| `MAKING-OF-LOG.md` | Append-only raw facts for the making-of | HISTORICAL LOG | none | Header "append-only"; last entry 2026-11-18. |
| `Credits.md` | Credit and attribution lines per archival image, description block | PARTLY OBSOLETE | 08-Rights-and-Media (rules); per-episode credits in `FINAL\description-*.txt` | Headings use the pre-rescope episode numbers (Episode 01-04, 07-15); last write 2026-11-16, before the 2026-11-30 repartition. Per-image licence facts remain valid. |
| `Rights-Register.md` | Items used without a cleared licence, with the "comply on contact" policy | CURRENT | 08-Rights-and-Media (summary) | Written 2026-12-03; matches Decision-Log 2026-12-06 entry on Ep2 intro. |
| `Outreach-template.md` | Draft permission-request email (EN/PL) to museums | CURRENT (draft, unsent) | 08-Rights-and-Media | Status "DRAFT. Do not send until ..." (2026-11-12); NOTES: outreach needs Jim's approval. |
| `NB1-PHOTO-MAP.md` | Notebook 1 photo map from contact sheets | PARTLY OBSOLETE | 03-Data-Formats, `Archival-Images\nb1\` maps | 2026-11-19, "descriptions from thumbnails only"; NOTES 2026-11-25 notes better page maps in `Archival-Images\nb1\`. |
| `Newsreel-Candidates.md` | Intro/outro newsreel candidate list for Ep2-19, with rights notes | DATA | 08-Rights-and-Media, 04b | Generated 2026-12-03 from `newsreel\candidates\manifest.csv`; "nothing is wired into any episode"; cites old `episodes/partition` path. |
| `Newsreel-Polish-Candidates.md` | Polish-military newsreel candidates | DATA | 08-Rights-and-Media | Generated 2026-12-03 from `candidates-polish\manifest.csv`. |
| `ON-SCREEN-TYPOS.md` | Original typos to show on screen while narration uses corrected text | DATA | 03-Data-Formats / 04b | One row (Ep1 "Kolacej"), 2026-11-25. |
| `TTS-Prep-Report.md` | Report of `tts_prep_pl.py` (Polish reflow, number/abbreviation expansion) | OBSOLETE | 04a | Dated 2026-10-30; output paths `Episodes\<ep>\script-PL-tts-reflowed.txt` no longer exist after the restructure; TTS text now comes from `mk_jobs`/flow files. |
| `Episode-Titles.csv` | Episode titles EN/PL and folder names | DATA (current) | `Episodes\_series\partition.json` carries the same titles | 2026-12-02; duplicate source: titles also live in `partition.json` (edit both or prefer partition.json). |
| `Production-Tracker.csv` | Per-episode/language production flags (script, images, audio, video, publish) | PARTLY OBSOLETE | dashboard (05) and `Episode-NN_prereqs.json` (03) | 39 lines, last write 2026-12-03; flags like `video_rendered` no longer track the gate model of 2026-12-07; NOTES says tracker flags were left unchanged for disagreements. |

Non-document root items (not classified here): `Diary-PL*.txt`, `Diary-EN*.txt` (source and flowed texts; DATA, see 03), `Diary-images.zip`, `Slideshow.pptx` (large source files), `tts_prep_pl.py` (retired tool).

## 2. `pipeline\` (brokkr-era orchestration, 2026-11-13/14)

| Path | What it was for | Status | Superseded by | Evidence |
|---|---|---|---|---|
| `pipeline\README-v0.md` | Notes on the v0 orchestrator `orch.py` + `recipes.json` (runs on brokkr) | OBSOLETE | 04a, 02 | Front matter "built and tested 2026-11-13; not yet the full pipeline"; `NOTES.md` 2026-11-13 audit retired the brokkr flow scripts, 2026-12-07 "All production stays on loki". |
| `pipeline\RESULTS-takes.md` | Take-count analysis (8 takes, Whisper-medium scores) for XTTS | OBSOLETE | 04a (current voice QA: VoxCPM2 + per-chunk Whisper check) | Data from Ep1 PL+EN XTTS picks (435 chunks); XTTS retired. |
| `pipeline\SAMPLE-SET.md` | Validation sample set draft (seed 20261113) | OBSOLETE | none | "status: draft"; refers to the 16-episode corpus of the old plan. |
| `pipeline\lint-ep01-EN.md`, `lint-ep01-PL.md` | Generated lint reports for Ep1 EN/PL text | OBSOLETE | 04a (`check_jobs2`/text gate) | Generated 2026-11-13; Ep1 text was re-cut on 2026-11-30 (ends after the summary, EN sentence 107 / PL 86), so the sentence numbering differs. |
| Other items in `pipeline\` (`orch.py`, `lint.py`, `check_split.py`, `tail_trim.py`, `period_fx.py`, `post_trim.sh`, `recipes.json`, `sample-set.json`, `ledger-brokkr.jsonl`, `jobs\`, `face\`, `review\`, `bk\`) | Code and data of the same retired pipeline | OBSOLETE (code/data; not docs) | `lab\` and `tools\` scripts (04a/04b) | `.gitignore` already lists `/pipeline/ledger-brokkr.jsonl` and `/pipeline/jobs/*.json.bak`; same dates 2026-11-13/14. |

## 3. `prompts\` (sub-agent prompts, 2026-11-13)

All prompts were written for the 4-episode working set and an older layout; none is used by the current process.

| Path | What it was for | Status | Superseded by | Evidence |
|---|---|---|---|---|
| `prompts\README.md` | Convention v1 for sub-agent prompts | OBSOLETE | 02 (current delegation is described in 01/02) | "status: convention v1", 2026-11-13; refers to `Hub\diary-tasks.md`. |
| `prompts\storyboard-enrich.md`, `storyboard-enrich-tasks.md` | Enrich storyboards with landmarks and events | OBSOLETE | 02, 03 (storyboards are generated by `mk_storyboards.py`; Decision-Log 2026-12-07) | `arguments: EPISODE (1-4)`; reads `Text\EN\<page>.txt` per page of the old layout. |
| `prompts\storyboard-revise.md`, `storyboard-revise-tasks.md` | Revise storyboards for Episodes 1-4 | OBSOLETE | 02, 03 | `arguments: none (one run covers Episodes 1-4)`; storyboards regenerated for 19 episodes on 2026-11-30 / 12-02. |
| `prompts\tts-prep-pl.md`, `tts-prep-pl-tasks.md` | Draft digit-free Polish spoken text for Episodes 2-4 | OBSOLETE | 04a (flow files + `mk_jobs`, Decision-Log rules for dates and numbers) | "one run covers Episodes 2-4"; Polish date/number rules were rewritten 2026-12-07. |
| `prompts\event-openings.md` | Haiku prompt: identify major world events for episode openings | OBSOLETE | `Newsreel-Candidates.md` / 08 | Pre-rescope; world-event candidates now come from the generated series overview. |

## 4. `tools\status\` (dashboard documentation; code is in 05)

| Path | What it was for | Status | Superseded by | Evidence |
|---|---|---|---|---|
| `tools\status\README.md` | How the local dashboard works; health definitions; start/stop | PARTLY OBSOLETE | 05-Status-Page | Health section predates the 2026-12-08 liveness patch (no CPU/IO/GPU, no `_home` logs, old class list). The component list, ports and start/stop text are still right. |
| `tools\status\INTEGRATION.md` | Proposed `emit` hook points for pipeline scripts | PARTLY OBSOLETE (proposal, nothing implemented) | 05 section 12 | Header "(not done)"; no pipeline script calls `emit` (searched); it names `lab\drive2.py` while the running TTS job is `tts_jobs2.py`. |
| `tools\status\TEST-LOG.md` | Test record of 2026-12-05 | HISTORICAL LOG | 05 (behaviour), 07 | Dated 2026-12-05; some described rules were later changed (liveness, classes). |
| `status\open-items.md` (dashboard data, outside `tools\status\`) | Hand-edited bullets shown in "Open items" | DATA (partly stale) | prerequisites per episode (`Episode-NN_prereqs.json`) | Last write 2026-12-05; line "Ep3 PL flags ... unanswered" is contradicted by Decision-Log entries of 2026-12-07 recording Jim's answers to Ep3 PL flow items. |

## 5. `Episodes\_series\` (series control files) and `Episodes\README.md`

| Path | What it was for | Status | Superseded by | Evidence |
|---|---|---|---|---|
| `Episodes\README.md` | Layout of `Episodes\NN-Title\` after the restructure | CURRENT | 03-Data-Formats (complete schemas) | 2026-12-05; matches `tools\epaths.py` (read). |
| `Episodes\_series\00-Series-Overview.md` | Series storyboard table generated from partition + prereqs + newsreel candidates | CURRENT (generated; do not edit by hand) | none | Header "Generated 2026-12-07 by tools\mk_prereqs.py"; Decision-Log 2026-12-07. |
| `Episodes\_series\Decision-Log.md` | Decisions with reasons, newest first | CURRENT | none | Updated 2026-12-07; the rule file for decisions. |
| `Episodes\_series\Lessons-Learned.md` | Pipeline lessons (kropka stray sound, GPU contention, status liveness) | CURRENT | 07-Debugging-Playbook (summary) | Updated 2026-12-08 10:37. |
| `Episodes\_series\Series-Retro-Log.md` | One line per episode: builds, who caught issues, new rules | CURRENT (log) | none | 2026-12-05, one row so far. |
| `Episodes\_series\partition.json` | Scope source of truth: 19 episodes, titles, page ranges | CURRENT (data) | 03-Data-Formats | Corrected 2026-12-07 (Decision-Log). |
| `Episodes\_series\partition-v1-2026-11-30.json` | First 19-episode partition | HISTORICAL LOG | `partition.json` | Kept per NOTES 2026-12-02. |
| `Episodes\_series\partition-v2-proposal.json` | Page-aligned proposal, dry run | OBSOLETE | `partition.json` | NOTES 2026-12-01 "proposal only"; applied 2026-12-02 into `partition.json`. |
| `Episodes\_series\Prereq-Template.json` | Template of per-episode prerequisite items, with `lesson` fields | CURRENT (data) | 03-Data-Formats, 02 | 2026-12-07; Decision-Log: retro lessons roll forward here. |
| `Episodes\_series\prep-EN-splits.md` | Manual EN sentence splits for XTTS 250-character limit | OBSOLETE | 04a | 2026-11-14; XTTS limit no longer applies (VoxCPM2). |
| `Episodes\_series\prep-PL-flags-ep2-4.md` | Flags for spoken text of Ep2-6, answered by Jim | OBSOLETE | flow files with `Q:`/`C:` rows and `Episode-NN_prereqs.json` (Decision-Log 2026-12-07) | 2026-12-02; Ep2 flags answered 2026-12-02, Ep3 answers logged 2026-12-07; flags now live on flow-file rows. |
| `Episodes\_series\RESTRUCTURE-MAP-2026-12-05.csv` | Old path to new path map of the restructure | HISTORICAL LOG (data) | `Episodes\README.md`, `tools\epaths.py` | 64 KB map dated 2026-12-05; needed only to read old logs. |
| `Episodes\_series\wiki-research\*` (`README.md`, `Image-Candidates.md`, `Wiki-Intersections.md`, `Entity-Index.csv`) | Read-only Wikipedia research for Notebook 1 entities and image candidates | DATA | 08-Rights-and-Media (rules), 04b | README "Date of work: 2026-12-05. Read-only research". Not re-read in full. UNVERIFIED: that the candidate lists have been reviewed by Jim. |

## 6. Summary counts

- Rows: root 36 table rows (several cover two related files), `pipeline\` 5 rows, `prompts\` 5 rows, `tools\status\` 3 rows + `status\open-items.md`, `Episodes\_series\` 12 rows + `Episodes\README.md`. Status tally of the root rows: 1 live HISTORICAL LOG (`NOTES.md`), 6 PARTLY OBSOLETE docs of the pipeline era plus `Vision.md`, `Credits.md`, `NB1-PHOTO-MAP.md`, `Production-Tracker.csv`, 4 OBSOLETE, the rest HISTORICAL LOG, DATA or CURRENT.
- CURRENT: `Rights-Register.md`, `Outreach-template.md` (draft), `MAKING-OF.md` (side project), `Episodes\README.md`, `00-Series-Overview.md`, `Decision-Log.md`, `Lessons-Learned.md`, `Series-Retro-Log.md`, `partition.json`, `Prereq-Template.json`.
- Docs that most need a successor before anyone relies on them: `BUILD-EPISODE.md`, `PRODUCTION-SPEC.md`, `PRODUCTION-GUIDE.md`, `PIPELINE-TTS.md` (all four still carry rules, all four are pre-restructure or Ep1-era).
- UNVERIFIED items in this file: 1 (wiki-research review state). Judgements for files marked "not re-read in full" rest on their headers and the evidence column; the full bodies of the large historical logs (`LAB-LOG.md`, `RUNLOG-*`, `MAKING-OF.md`) were not re-read.
