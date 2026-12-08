# Sources read

Reliability grades: A = timestamped append-only log written at the time; B = living doc edited over time; C = summary or secondary; D = file timestamps only. All paths relative to D:\Claude\Projects\Diary unless stated.

## Project files

| Source | Date range | Reliability notes |
|---|---|---|
| NOTES.md | 2026-11-11 to 2026-12-08 | A/B. Dated one-liners tagged [A][B][C]; the main spine. Some lines lack a date prefix. 2026-12-08 entries written by Claude. |
| RUNLOG-A.md; RUNLOG-B.md; RUNLOG-C.md | 2026-11-11 to 2026-11-12 | A. Very detailed; written by Claude about itself; includes failures. |
| STATUS-A/B/C, STATUS-PIPELINE, C-tasks, B-tasks | 2026-11-11 to 2026-11-20 | B. Not read in full; C-tasks head read; others skimmed through NOTES cross references. |
| LAB-LOG.md | 2026-11-14 to 2026-11-20 | A/B. Measured tests plus Jim's listening notes; best source for model choices. Two backups (.bak) not read. |
| MAKING-OF.md (v0 outline) | written 2026-11-17 | C. Partly inferred; marks gaps itself. Superseded by this folder. |
| MAKING-OF-LOG.md | 2026-11-11 to 2026-11-18 | A. Short; budget notes. |
| JIM-TODO-2026-11-19.md; HANDOFF-EP1-BUILD.md; EP1-EP2-CODE-COMPLETE.md | 2026-11-19 to 2026-11-25 | B. Honest checklists. |
| PIPELINE-TTS.md; PIPELINE-SPEC.md; PRODUCTION-SPEC.md; PRODUCTION-GUIDE.md; BUILD-EPISODE.md | 2026-11-13 to 2026-12-05 | B. Only PIPELINE-TTS and PRODUCTION-SPEC sampled; spec says "trust the script". |
| Vision.md; TTS-Prep-Report.md; Rights-Register.md | 2026-10-30 to 2026-12-03 | B. |
| Episodes\_series\Decision-Log.md; Lessons-Learned.md; Series-Retro-Log.md | 2026-12-05 to 2026-12-08 | B. Decision-Log dates differ in places from NOTES (EN names 12-03 vs 12-06). |
| Episodes\02-Winter-Quarters\Episode-02_retro.md; prep-PL-flags.md | 2026-12-05 to 2026-12-07 | B. |
| Process\01, 07, 08 (another agent's docs) | 2026-12-08 | C. Read only; not edited. |
| tools\status\TEST-LOG.md; tools\backup.log | 2026-12-05; 2026-11-13 to 11-16 | A. backup.log ends 2026-11-16. |
| git log (34 commits) | 2026-11-11 to 2026-11-16 | A. Nothing committed after 11-16 (later backup by other means; not documented). |
| File timestamps: root documents; Episodes\*\audio manifests; FINAL folders; D:\Claude\_home\*.log (list only) | 2026-07-31 to 2026-12-08 | D. Copy or edit dates can differ from creation; _home logs not opened in detail. |
| Line count of tools\, lab\, pipeline\ scripts | 2026-12-08 | Computed read-only. |

## Not read (or only listed)

Credits.md, Production-Tracker.csv, Newsreel candidate files, storyboards other than Ep2 retro, flow files' content, prompts\*.md, pipeline\*.md (listed only), Episodes\02\text overrides, Archival-Images CSVs, Diary-EN/PL texts (not opened), Notebook2 files, STATUS-A/B/C bodies, HANDOFF-MUSIC.md, SHORTLIST-MUSIC.md, Process\02-06, 09-10.

## Chats (claude.ai, via conversation_search / recent_chats)

| Chat title | Updated | Used for |
|---|---|---|
| Getting Amazon Polly API credentials | 2026-10-07 | Early TTS exploration (relevance low) |
| Synchronizing Polish diary voiceover with slideshow | 2026-10-30 | Chunking advice; XTTS-v2 |
| Diary project state documentation | 2026-11-07 | Vision; notebook 2; AI error |
| Project plan review | 2026-11-08 | Making-of decision; Python error |
| Retired. A: Polish zeszyt 2 transcript | 2026-11-11 | Workstream A; base64; subagent failures |
| A: Notebook 2 transcription pilot | 2026-11-11 | Three-model pilot; contamination |
| Blind Sonnet transcription pilot | 2026-11-11 | Wrong tool claim |
| Used: B: archival image sourcing | 2026-11-11 | (summary not opened; covered via B chat) |
| Fable - start Notebook 2 transcription calibration | 2026-11-12 | (listed only) |
| Used: Notebook 2 transcription; Notebook 2 transcription run | 2026-11-12 | Calibration run |
| Used C: Episode 1 TTS and lip-sync pipeline | 2026-11-12 | (listed only) |
| B: Diary archival fetch tool | 2026-11-13 | Fetcher; credits |
| C: Workstream C TTS pipeline | 2026-11-13 | Overnight failure; recipes |
| Diary project coordination | 2026-11-17 | App auto-update outage; misdiagnosis |
| Diary project making-of notes | 2026-11-17 | MAKING-OF outline |
| Ep1 audio and Ditto lipsync build | 2026-11-20 | v7 build |
| Ep1 music retrieval | 2026-11-20 | Music sourcing |

Chat summaries are machine-written; quotes from chats were limited to short paraphrases. No chats were found after 2026-11-20 (the later work happened in Claude Code sessions that are not searchable here).

## Gaps (not documented; capture going forward)

1. How the English translation was made and checked (July/August).
2. Anything from 2026-08-05 to 2026-10-29 (tool choices; the Hive coordination layer).
3. Jim's hours of listening and review; the time of day work happened.
4. Token and cost totals per phase (only percentages).
5. 2026-11-21 to 2026-11-24 (nothing in logs; possibly Jim's non-project days).
6. The decisions behind Ep1 v1 to v8 beyond NOTES one-liners; screenshots of before/after.
7. Which model did which task after 11-12.
8. The exact day of the notes-wiped incident and its time lost.
9. Whether Ep2 v11 was accepted by Jim (status at 2026-12-08: candidate).
10. A git record after 2026-11-16.
11. Reconciliation of Ep2 version numbering (audio v vs release v).
12. Reconciliation of "78 chunks" (total vs per language).
13. The Hive system's final status for this project.
