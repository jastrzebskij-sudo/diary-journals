# Episode 2: retrospective (seeded 2026-12-05; finish after the flow-table batch)

Purpose: decide, after each episode, which issues change the approach (new rule, new check) and which were local, and record how much post-generation iteration the episode needed, to plan the cadence for Ep3-19.

## Iteration cost so far (Ep2)
| Build | What changed | Stages redone | Trigger | Caught by |
|---|---|---|---|---|
| v6 -> v7 | first full build, then intro transition (1 s black + 1 s portrait hold) | compose only | Jim review | Jim |
| v7 -> v8 | EN photo cues were one chunk early | compose chunks | Jim review | Jim |
| v8 -> v9 | PL "plutonowy"; barracks lists read as full stops (PL + EN); EN chunk 51 mumbled numbers | TTS (3-4 chunks per lang), paced concat with anchors, lipsync segs 0-1, compose | Jim review | Jim (EN 51 found by me reading transcript numbers) |
| v9 -> v10 | EN "ten hundred" -> "a thousand" to match PL | TTS 1 chunk, concat with anchors, lipsync seg 0, compose chunks 0-3 | Jim review | Jim |
| open | PL "brak wpisu" (4:36) | not yet fixed | Jim review | Jim |
Pattern: 4 review rounds after the first full build; each round cost 1-3 h machine time (lipsync 15-19 min per 5-minute segment; compose 2.5 min per 100 s chunk); Jim-reported issues so far 7 (photo cue alignment, intro transition, EN line-start pops, plutonowy, number lists, ten hundred vs a thousand, brak wpisu); caught by the automatic gates first: 0. Machine-time per round is an estimate.

## Candidate rules and checks (approach-changing)
| # | Issue (local or approach-changing) | Proposed rule | Check that enforces it | Status |
|---|---|---|---|---|
| 1 | Photo cues off by one chunk in EN (indices differ per language) | validate every photo event against the caption text of the chunk it points at, per language | preflight/check: spoken text of events[k] chunk must contain the caption words | proposed |
| 2 | Number lists read as separate sentences; mumbled numbers pass the gate | write lists with no commas in one chunk; read back numbers from the transcript | add a numbers read-back to check_jobs2 (digits in the Whisper text must equal the expected number) | proposed |
| 3 | "plut." expanded to the wrong grammatical case | expansion table is case-aware: nominative by default after a date line | unit test on the abbreviation table with example sentences | proposed |
| 4 | "Brak wpisu" read for a date split by a page break | a lone day number at the end of a page followed by a month line is ONE date | guard in mk_jobs_ep.py; the flow table lists every spoken Brak wpisu / No entry for review | to fix in batch |
| 5 | Intro transition missing (black + portrait hold) | every episode uses the 1 s black + 1 s hold lead (config opener_len, O = opener_len + 2) | check_episode asserts O - opener_len >= 2 | done in mk_config_ep |
| 6 | Re-sync after a chunk edit forced full lipsync redo | use frame-quantized ANCHORS so only affected segments are redone | documented in NOTES.md | done |
| 7 | PowerShell BOM broke plan.json; wrong python env made the gate crash silently | write JSON without BOM; run drive2 with the score env; make the gate failure loud | drive2 prints the checker stderr instead of discarding it | proposed |
| 8 | Status page went stale | status comes from logs, not from Claude | local dashboard (in progress) | in progress |

## Local issues (no rule needed)
- EN voice-line pops at the start of some lines (minor; test whether a 20 ms fade-in at concat removes them: if yes it becomes a rule).

## Questions for the next episode
- Does the flow-table review replace the review-by-watching step, or sit alongside it? Measure Ep3: issues found per hour of reviewing, with and without the table.
## 2026-12-06 batch lessons (v9)
- Short dated entries were misread as date-only headings (DATE_PL regex), producing 'Brak wpisu'; fixed in mk_jobs_ep.py.
- The Whisper gate misses stray words and pops; strict per-chunk transcript check (tools\verify_loop.py) helps but over-rejects respellings and 'eye'/'I'; four takes had to be accepted by hand.
- Number words defeat Whisper word alignment, so pauses cannot be inserted after number lists automatically; use ',,' (1.6 units) and '..' (2.6 units) markers in the text.
- Compose chunks are reused across versions; clear them for a new version. Last chunk <30 s must merge into the previous one.
- Page scroll now follows text position (config scroll=chars) rather than time.
- Hand-patched job files drift from fresh generation; edits are now recorded in spoken-overrides logs.