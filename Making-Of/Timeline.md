# Timeline (narrative), 2026-07-31 to 2026-12-08

Row-level evidence is in Timeline.csv (166 rows). Dates are YYYY-MM-DD. "Jim" = human decision or judgement; "Claude" = AI session work; "Tool" = a script, model or program acting alone. Where the record is thin it says UNVERIFIED. This file supersedes the chapter order in the root MAKING-OF.md (v0, 2026-11-17).

Evidence note: the claude.ai chat search only covers 2026-10-07 to 2026-11-20. Everything after 2026-11-20 comes from project files (NOTES.md, Decision-Log, Lessons-Learned, logs and file timestamps), not from chats. The git history stops at 2026-11-16.

## Headline numbers (all sourced in the other files)

| Item | Value | Source |
|---|---|---|
| Span | 2026-07-31 (text files) to 2026-12-08; active build 2026-11-11 onward | file timestamps; git log |
| Episodes released as FINAL | 2 of 19 (Ep1, Ep2); Ep3 voices generated | Episodes\*\FINAL; _home logs |
| Final lengths | Ep1 EN 21:34, PL 19:27 (11-30); Ep2 EN 23:47, PL 20:52 at v7 (12-03) | NOTES.md |
| Chunks per episode | Ep1 EN 139 / PL 113 (+14 captions); Ep2 EN 127 / PL 104 | LAB-LOG; NOTES.md |
| Names in pronunciation lexicon | 388 (708 audition clips) | LAB-LOG.md |
| TTS model test | XTTS inserted words in 9/60 sentences; VoxCPM2 in 1/60 | LAB-LOG.md |
| Notebook 2 first-draft transcription | 87 pages, about 18,300 words (computed from RUNLOG-A) | RUNLOG-A.md |
| Ep2 review rounds | 4 after first build; 7 Jim-caught issues; 0 caught by automatic gates | Episode-02_retro.md |
| Stray start-up sounds | 5 claimed by Claude; 44 PL + 31 EN (+3 Ep3) found | Lessons-Learned.md |
| Backups | 53.7 GB verified full backup before restructure (12-05) | NOTES.md |

## Phase P0: Genesis (2026-07-31 to 2026-10-30)

Story: Jim had his uncle's typed Polish transcription of two notebooks, an English translation, page scans and a PowerPoint slideshow (all dated 2026-07-31 on disk). A first 16-episode split and tracker appeared on 3-4 August. The record for August to October is thin. How the English was produced is not documented.
Key events:
- 2026-07-31 text, translation and slideshow files exist (Timeline.csv; UNVERIFIED origin).
- 2026-08-03/04 episode titles, scripts, tracker, first 20-row image manifest.
- 2026-10-30 chat: Claude advises per-entry audio chunks instead of one long voiceover; steers to free XTTS-v2. Same day, Polish TTS prep script and a 1,781-character trial text; counts of 1,895 digit tokens and 571 abbreviations.
Turning point: the chunking idea. Everything later (resumable rebuilds, re-render only what changed) depends on it.

## Phase P1: Vision and planning (2026-11-07 to 2026-11-08)

Story: Jim set the vision (sepia, sparing animated face, archival imagery dominant) and the deadlines (soft 15 Dec, hard 24 Dec). Planning exposed two facts: the text Claude had been treating as handwritten was a typed transcription, and notebook 2 had never been transcribed.
Key events: 11-07 vision recorded; Notebook 2 discovered; Claude corrects its wrong assumption; token-cost strategy proposed. 11-08 Making-of supplement added; Claude's wrong Python version corrected by Jim; Jim finds no recorded TTS decision.
Turning point: Notebook 2 discovery re-scoped the release into Christmas batch plus later episodes.

## Phase P2: Parallel workstreams kickoff (2026-11-11 to 2026-11-13)

Story: Jim ran three Claude chats in parallel (A: notebook 2 transcription; B: archival images; C: TTS/face pipeline) with scoped folders, append-only run logs and a "two failures then stop" rule. Many things failed in the first day and were reported rather than hidden.
Key events:
- 11-11 git baseline (484 files); SadTalker fails four times; ssh to brokkr refused three times; Claude wastes about 50k tokens reading scans as base64; Notebook 2 three-model pilot; Sonnet pass not blind; narrator chosen by Jim's ear; Wikimedia 429 throttling.
- 11-12 chunking confirmed; Otwock trailing-gibberish found; one-command Whisper-verified pipeline reproduces a byte-identical result; narration recipes approved; 38/38 archival downloads; all 87 notebook 2 pages given a draft transcript.
- 11-13 overnight run fails (no faces; six over-limit pages); Claude first misdiagnoses; audit retires early scripts; Ep1 made event-first.
Turning point: the byte-identical validation on 11-12 showed the pipeline could be trusted to run unattended.

## Phase P3: Voice and avatar lab (2026-11-14 to 2026-11-19)

Story: Jim set a goal of no audible TTS artifacts and a more alive avatar. A model bake-off replaced XTTS with VoxCPM2 and mouth-only animation with Ditto. The long tail of quality work came from Jim's ear: tone, names, start-of-chunk clicks, pauses.
Key events:
- 11-14 stress test 9/60 vs 1/60; Ditto variant C chosen at 21:28; date-only chunk artifact; tone metrics disagree with Jim's ear.
- 11-15 388-name lexicon built by Jim's ear; viewer blocks audio elements; 52 GB backup problem; English read through the Polish reference accepted.
- 11-16 "kh" click fixed with a lead-in word (64 of 113 chunks); Polish normalizer checked with Morfeusz2 (92.7 percent); emotion cues parked; Ep1 PL audio v3 locked.
- 11-17 first making-of outline. 11-18/19 pacing engine, name splices, budget at 93-94 percent weekly.
Turning points: the lead-in word fix (method over model) and "metrics do not capture perceived tone."

## Phase P4: Ep1 build and release (2026-11-20 to 2026-11-30)

Story: Ep1 audio v7 and Ditto video were built unattended, then Jim steered the composition by ear and eye in daily candidate versions (v1 to v8): opener, music levels, images, journal backgrounds. Jim declared EN and PL complete on 11-30 and then re-cut the episode shorter.
Key events: 11-20 portrait C chosen; v7 audio identical to v6; music retrieval (12 shortlisted plus 214 CC0 Chopin); Claude starts PL Ditto before Jim reviews EN and flags it. 11-25 five candidate versions in a day; five successive music-level cuts by Jim; code-complete checklist states what was not reviewed. 11-30 Ep1 final; recut; final EN 21:34 and PL 19:27.
Turning point: 11-30 reproduction of the released Ep1 byte-for-byte from a config file.

## Phase P5: Scale-up and process design (2026-11-30 to 2026-12-02)

Story: With Ep1 done, the problem became 18 more episodes. Claude wrote PRODUCTION-SPEC and a config-driven compositor; Jim rescoped to 19 episodes of Ep1 length and set page-aligned boundaries and reading rules (captions narrated, every date spoken).
Key events: 11-30 rescope and reproducibility proof; 12-01 premiere scope Ep1-5; boundary rule; 12-02 repartition applied; BUILD-EPISODE procedure; Ep2 job files regenerated (EN 127, PL 104).
Turning point: partition.json as the single source of scope.

## Phase P6: Ep2 build and review rounds (2026-12-02 to 2026-12-08)

Story: First full run through the new pipeline. Ep2 needed four review rounds after the first build. Jim caught seven issues by ear/eye; automatic gates caught none. Each round cost roughly 1-3 hours of machine time (estimate). The review found classes of problems that became rules.
Key events: 12-02 pronoun "I" read as Polish "ee"; 12-03 first candidate (EN 24:19, PL 21:14, 61/61 gates) and uncleared intro accepted by Jim; 12-04 off-by-one photo cues, number lists, mumbled numbers; 12-05 v10 released; 12-06 Jim's row-by-row flow-file review; 12-07 final videos; 12-08 v11 candidate after the stray-sound discovery.
Turning point: the retro table showing "7 Jim-caught, 0 gate-caught" which led to the three-gate review design.

## Phase P7: Metadata and status tooling, Ep3-19 prep (2026-12-05 to 2026-12-08)

Story: To stop Claude's own status reports going stale, a dashboard reads logs and files. Text flow files for Ep3-19 were built before any voice; Ep3 voices were generated on 12-07; six agents wrote media plans for Ep2-19 on 12-08. The last two days also contain the most instructive AI mistakes (miscounted defect population, lead-in omitted on retries, notes wiped by a failed regeneration, GPU contention).
Key events: 12-05 restructure after a 53.7 GB verified backup; status dashboard; 12-07 three gates and prereq JSON; Ep3 voices; Jim hears strays; 12-08 root cause and re-armed lead-in; collector liveness fix; one GPU job at a time; making-of record requested.
Turning point: 12-07 to 12-08 stray-sound episode, from "5 chunks" to a whole-population count.

## Version-number caveat

Ep2 uses version labels (v1 to v11) in two senses: audio versions (manifests dated 12-02 to 12-08) and release folders (FINAL\_v10-2026-12-05-pre-29jan). They do not line up (for example audio v9 dates from 12-06 while a "v10" release dates from 12-05). Treat version numbers across these as unreconciled.
