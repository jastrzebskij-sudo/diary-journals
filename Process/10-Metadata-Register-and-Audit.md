# 10 - Metadata register and audit

Audit date: 2026-12-08, 10:40-10:55 local (snapshot). Mode: read-only. Scripts used are in `D:\Claude\_home\audit_scratch\` (a1 to a12; they only read project files). Other agents and the running Ep2 v11 build were writing files during the audit (flow files of Ep4-19 changed at 10:43, `Episode-02_config.json` at 10:50, NOTES.md grew from 37,345 to 38,463 bytes), so counts are a point-in-time snapshot.

Not checked (UNVERIFIED): translation faithfulness of EN versus PL scripts; page images versus transcribed text (no image was opened); durations of the FINAL mp4 files (no ffprobe run, so README/description runtimes are unchecked against the files); the three `Process\*.md` files written by other agents; `pipeline\`, `Publish\`, `Review\`, `prompts\`, `FaceTest\` (legacy, listed only).

Counts: 30 findings: 3 High, 14 Medium, 13 Low. Six can be fixed fully by a script or a generator re-run (column "Script safe?" = Y) and 15 partly (P); 9 need a decision from Jim (column "Jim?" in section B).

---

## (A) Register

Legend. Owner: J = Jim, C = Claude (hand-edited), S = script (generated, do not hand-edit). Status: OK, STALE (generated or written earlier than its inputs), INCONSISTENT (contradicts another artefact), UNVERIFIED. Paths are relative to `D:\Claude\Projects\Diary\`. `VMD` = proposed `tools\validate_metadata.py` (section D); a check named there does not exist yet. Plain python one-liners below use `D:\AI\envs\ditto\Scripts\python.exe`.

### A1. Series-level files (`Episodes\_series\`)

| Artefact | Path pattern | Purpose | Owner / generator | Update trigger | Validation | Status |
|---|---|---|---|---|---|---|
| Partition (truth for scope) | `Episodes\_series\partition.json` | per episode: titles EN/PL, folder, first/last page, first/last entry, en_words, pl_words | S originally (`mk_partition2.py`, page-aligned 12-02); since 12-06 hand-edited by C (the `.2026-12-07-wrapped.bak` shows a PowerShell edit wrapped as `{value,Count}`); no script recomputes word counts | scope or boundary change (Jim decision) | VMD `partition_vs_scripts`; manual: json loads, 19 rows, pages exist in `Images\` (done, passes) | INCONSISTENT (M-02: Ep2 and Ep3 words stale) |
| Partition history | `partition-v1-2026-11-30.json`, `partition-v2-proposal.json`, `partition.json.2026-12-07-wrapped.bak` | superseded versions | S/C | never (archive) | json loads (done: all 3 parse; v1 lists Ep2 to 28 Jan, v2 proposal has null titles) | OK (archive; hygiene L-09) |
| Series overview | `00-Series-Overview.md` | series table, generated block plus hand-kept tail ("Research files", "Visual concept", "Archival sourcing notes") | S `mk_prereqs.py overview()` (keeps the tail from `## Research files keyed`); ALSO written by `mk_storyboards.py` L101 | any prereqs change or partition change | VMD `overview_vs_partition` (done by a1: titles, dates, pages, READY, open Q all match partition and prereqs for 19 rows) | INCONSISTENT (55 of 58 links broken, M-01; two generators, H-02) |
| Decision log | `Decision-Log.md` | decisions with reasons, newest first | C | every decision | VMD `decisions_vs_notes` (lists NOTES lines with "DECISION"/"Jim:" not in log) | INCONSISTENT (incomplete, M-09) |
| Series retro log | `Series-Retro-Log.md` | one row per episode: builds, who caught issues | C | episode completes | VMD `retro_rows` (row per started episode) | STALE (L-02) |
| Lessons learned | `Lessons-Learned.md` | rules from incidents | C | any incident | manual | OK (missing the mojibake lesson, L-11) |
| Prereq template | `Prereq-Template.json` | 15 checklist items with `blocks`, `auto`, `lesson` | C plus `mk_prereqs.py` (DEFAULT_TEMPLATE duplicates it) | new lesson | a5: item ids and labels of all 18 prereqs.json equal the template | OK |
| Restructure map | `RESTRUCTURE-MAP-2026-12-05.csv` | old path to new path, 407 rows | S `tools\restructure_2026-12-05.py` | never (historic) | VMD `restructure_map_targets`: 405 of 407 targets exist | INCONSISTENT (L-08, two typo paths) |
| Prep flags (old master) | `prep-PL-flags-ep2-4.md` (+2 .bak) | spoken-form questions Ep2-4, master | C | never (superseded by per-episode `prep-PL-flags.md`) | link check: 112 of 112 links broken | STALE (L-03) |
| Prep EN splits | `prep-EN-splits.md` | EN split notes (11-14) | C | never | UNVERIFIED (not read) | STALE (not used by any current generator, UNVERIFIED) |
| Wiki research | `wiki-research\` (README, Entity-Index.csv 90 rows, Image-Candidates.md, Wiki-Intersections.md) | Wikipedia cross-check of entities | C (agent, 12-05) | on request | csv shape ok (6 columns); coverage Ep1-2 deep, Ep3-19 sweep per its README | OK but predates the 12-06/07 partition change (UNVERIFIED which rows) |
| Superseded finals / backups | `_superseded-finals\`, `_backup-2026-11-30-pre-repartition\`, `_backup-2026-12-02-pre-page-aligned\`, `_storyboards-backup-*` | rollback | C | never | sizes in M/L-09 | OK |

### A2. Per-episode files (`Episodes\NN-Title\`)

| Artefact | Path pattern | Purpose | Owner / generator | Update trigger | Validation | Status |
|---|---|---|---|---|---|---|
| Storyboard | `Episode-NN_storyboard.md` | scope, words, page table, generated prereq block, assets | S `mk_storyboards.py` (header, page table), `mk_prereqs.py` (block between PREREQS markers), `fill_storyboard_times.py` (Start EN/PL) | partition change, prereq change, audio change (times) | VMD `storyboard_vs_partition` (a1) | Ep1, Ep4-19 OK; Ep2, Ep3 INCONSISTENT (M-02) |
| Prereqs | `Episode-NN_prereqs.json` (Ep2-19; none for Ep1) | checklist state, open Q/C counts, global events | S `mk_prereqs.py` (auto items) plus `mk_prereqs.py set` (manual items) | any flow-file change, any gate change | VMD `prereqs_fresh` (a2: 17 of 18 older than flow files) | STALE (M-03) |
| Config | `Episode-NN_config.json` (Ep1-3 only; Ep4-19 are made at video stage) | compositor config: version, anchors, images, events, title/credit text, music | S `mk_config_ep.py` defaults, then `remap_config_ep2.py`, `config_v10_ep2.py`; C edits | version bump, audio change | VMD `config_version` and `json_utf8` | Ep1 OK; Ep2 OK now (mojibake fixed 10:50, H-03); Ep3 OK (placeholder opener, L-12) |
| Photos | `Episode-NN_photos.json` (Ep2 only) | captioned-photo cue source | S `mk_config_ep.py` | photo set change | VMD `photos_vs_config` | STALE (M-07, 5 ids vs 6 in config) |
| Chunks | `Episode-NN_{EN,PL}_chunks.json` (Ep2, Ep3) | chunk map with timing, spoken text, gate status | S (flow generator, from manifest plus compose timeline) | any audio change | VMD `chunks_vs_flow_vs_manifest` (a2/a3: Ep2 128/107, Ep3 117/117 equal flow, jobs, manifest) | OK |
| Flow files | `Episode-NN_{EN,PL}_flow.md` (Ep2-19) | review table, one row per chunk, JIM and CLAUDE cells | S `mk_flow_ep.py` (with audio, Ep2-3), `mk_flow_text_ep.py` (text-only, Ep4-19), `add_source_col.py`, `add_clip_links.py`, `merge_media_cues.py` (EN only); Jim writes JIM cell; `clear_flow_notes.py` | text or audio change; Jim answers | VMD `flow_rows` (a2: rows equal jobs equal chunks for all 36 files; 0 missing Source scans) | OK (one missing wav in Ep3 PL, deferred by design; Ep4-19 text-only) |
| Flow snapshots | `*.annotated-DATE-*.md`, `*.with-notes-*`, `*.with-old-notes-*`, `*.pre-media-2026-12-08.md`, `*.md.bak` | rollback of Jim's notes | C | before every regeneration | none | OK; duplicates (L-09) |
| Jobs | `audio\jobs\epNN_{en,pl}2.json` (`{name, items}`) | TTS job files, source of spoken text | S `mk_jobs_ep.py` (in lab) | text change | VMD `jobs_vs_flow` (a2: counts equal) | OK |
| Audio manifests | `audio\epNN_{en,pl}_vN_manifest.json`, `_48k.wav` | per-version master and chunk timing | S `concat_paced` (lab) | every audio change | VMD `latest_manifest_vs_config` (a3) | OK Ep1-3; Ep2 v11 consistent with config v11, chunks v11, flow v11 |
| Text scripts | `text\script-{EN,PL}.txt`, `script-PL-tts-reflowed.txt`, `prep-PL-replacements.tsv` (Ep2-5 only), `mkjobs-report.json` | source scripts for jobs | S (`mk_partition2.py` cut) plus C edits | scope change | VMD `scripts_vs_partition` (a1/a5: first and last date match partition for all 18, with the Ep14 caveat M-04; words match for Ep4-19, not Ep2/3) | INCONSISTENT for Ep2, Ep3 (M-02) |
| Overrides | `text\spoken-overrides-*.json` (Ep2) | per-chunk spoken-text edits from review | C (`apply_batch*`) | Jim review batch | json loads (done) | OK |
| Media plan and cues | `Episode-NN_media-plan.md`, `Episode-NN_media-cues.json` (Ep2-19; new 12-08) | image and clip suggestions per EN chunk | C (media review agents) | scope change, new research | VMD `media_cues` (a3/a11: all cue chunk ids exist in EN flow except pseudo ids `intro`/`outro` in Ep17-19; 16 of 111 `have` paths missing) | OK with schema variance (M-12) |
| Retro | `Episode-NN_retro.md` (Ep2 only) | post-episode retrospective | C | episode completes | VMD `retro_rows` | OK (Ep2 seeded, unfinished) |
| FINAL | `FINAL\` (Ep1, Ep2) | released or candidate mp4, subtitles, descriptions, README, `_vN-date` folders | S `run_ep_video.ps1`, `gen_subs_ep.py`, `mk_desc_ep.py`; README by C | each build accepted | VMD `final_version` (needs a version stamp, L-05) | Ep1 OK; Ep2 README STALE (L-05) |
| Retro-seed prep flags | `prep-PL-flags.md` (Ep2-5) | per-episode flag questions | S `seed_flags_ep.py` | text change | link check | OK (Ep2-5 only; Ep6-19 have flags only in flow files) |

### A3. Root and shared files

| Artefact | Path | Purpose | Owner / generator | Update trigger | Validation | Status |
|---|---|---|---|---|---|---|
| Notes log | `NOTES.md` (38 KB) | chronological decisions and facts, tags A/B/C/M | C (append) | every session | VMD `notes_markers` (superseded lines carry a marker) | STALE and contradictory lines (M-10) |
| Titles | `Episode-Titles.csv` | title EN/PL and folder per episode | S `mk_partition*.py` (git shows it modified) | title change | a1: 19 rows equal partition | OK |
| Tracker | `Production-Tracker.csv` | per episode/language booleans | S (partition script) + C | each stage | a1: words and titles equal partition for 38 rows; pages wrong for Ep2/3 | STALE (M-11) |
| Rights register | `Rights-Register.md` | items used without cleared licence | C | any uncleared item | VMD `rights_coverage` | INCONSISTENT (M-08) |
| Credits | `Credits.md`, `Archival-Images\credits.csv` (70 rows) | credit lines for descriptions and end roll | S `b_credits.py` (merges old manifests) | new image | VMD `credits_join` | STALE, old numbering (M-06) |
| Archival manifest | `Archival-Images\manifest.csv` (21 rows) | General library and early picks | C | new image | VMD `csv_shape` (6 of 21 rows malformed) | INCONSISTENT (M-06) |
| Newsreel candidates | `Newsreel-Candidates.md`, `Newsreel-Polish-Candidates.md` | intro/outro candidates | C (research agents, 12-03) | partition change, Jim picks | VMD `newsreel_ranges` | STALE (M-13) |
| Photo map | `NB1-PHOTO-MAP.md` | scan to photo contents | C (11-19) | new review | UNVERIFIED | STALE (L-06) |
| On-screen typos | `ON-SCREEN-TYPOS.md` | typos to show on screen, 1 row | J/C | typo found | manual | OK (page ref still "to be filled") |
| Lexicon | `Lexicon\corrections-{pl,en}.tsv` (4 rows each) | name corrections | C (11-13) | name decision | no tool reads it (grep of `tools\` and `lab\*.py`: 0 hits) | ORPHAN (L-07) |
| Open items | `status\open-items.md` | short open list | C (12-05) | continuous | manual | STALE (L-01) |
| Status data | `status\status.json`, `events.jsonl`, `index.html`; `tools\status\collector_state.json`, `collector.log` | live dashboard | S `collect_status.py` (restarted 10:36) | automatic, 20 s | VMD `status_vs_prereqs` | OK; stage states are not version-aware (L-10) |
| Backup/snapshot | `tools\backup.ps1`, `backup.log`, `snapshot.ps1`, `D:\Claude\.backup-brokkr.stamp` | backup to NAS and brokkr, local git | S | scheduled | `git log -1`, last line of `backup.log` | STALE (H-01) |
| Diary source texts | `Text\EN\`, `Text\PL\` (195 each), `Images\*.jpg` (195), `Diary-*.txt` | source | J | never | a4: 195 = 195 = 195, no orphans | OK |
| Notebook 2 | `Notebook2\` (87 scans, manifest.csv, glossary.csv 91 terms, glossary_candidates.csv 325, viewer.html, pilot and model-transcript folders) | staging for the handwritten notebook (Feb-Dec 1942) after the 19 episodes | S `a_*.py` | when Notebook 2 work starts | VMD `notebook2_status` | INCONSISTENT with NOTES (L-04) |
| Active procedure docs | `BUILD-EPISODE.md`, `PRODUCTION-SPEC.md`, `PRODUCTION-GUIDE.md`, `PIPELINE-TTS.md`, `Episodes\README.md` | how to build | C | process change | VMD `stale_paths` | STALE paths (M-14) |
| Legacy docs | `STATUS-A/B/C/PIPELINE.md`, `RUNLOG-*.md`, `LAB-LOG.md`, `HANDOFF-*.md`, `JIM-TODO*`, `PIPELINE-SPEC.md`, `EP1-EP2-CODE-COMPLETE.md`, `Vision.md`, `MAKING-OF*.md` | history | C | never | none | historic; not audited line by line |
| Making of | `Making-Of\` (new 12-08) | honest record of the build | C | after each session | UNVERIFIED (folder exists, contents not read) | UNVERIFIED |

---

## (B) Findings

Fix-by-script column: Y = a read-only validator or a generator re-run can fix it without losing hand-written content; P = partly; N = needs hand editing. "Jim?" = needs a decision from Jim.

### High

| Id | Artefact(s) | What is wrong | Evidence | Proposed fix | Script safe? | Jim? |
|---|---|---|---|---|---|---|
| H-01 | git, `tools\backup.log`, `.backup-brokkr.stamp` | Nothing has been versioned or backed up since 2026-11-16. All of the 12-05 restructure, the per-episode metadata, partition changes and decision log live only in the working tree. | `git log -1` is 533aeaa dated 2026-11-16; `git status --short` shows 8 modified, 166 deleted, 121 untracked paths; last `backup.log` line is 2026-11-16 23:53:59; `.backup-brokkr.stamp` is 11-16 23:53. Only the manual `D:\Claude\_backup_2026-12-05_pre-restructure` exists. | Run `tools\snapshot` (local commit only) after Jim agrees to commit the restructure (166 deletions plus new paths); schedule backup.cmd again or note it is retired. | P (snapshot.ps1 exists) | Yes: approve first big commit, confirm backups still wanted |
| H-02 | `tools\mk_storyboards.py`, `00-Series-Overview.md`, storyboards | A second generator still writes the overview and storyboards with pre-restructure layout. Re-running it after a partition change (the documented trigger) would overwrite the overview table with the old format and write storyboards without the prereq block and with old paths. | `mk_storyboards.py` L2 "Generate Storyboards/Episode-NN.md ... + 00-Series-Overview.md from episodes/partition.json"; L79 writes `Episodes\<folder>\archival-images\` (current layout is `images\archival\`, Ep1 has 22 archival files); L101 writes `00-Series-Overview.md`; `mk_prereqs.py` L138-154 also writes it. Decision-Log 2026-12-07: overview is generated from partition.json (by mk_prereqs). | Split duties: `mk_storyboards.py` only header and page table per episode; `mk_prereqs.py` only overview and block; fix paths (use `epaths.py`); document the order in section E. | N (code change) | No |
| H-03 | `Episodes\02-Winter-Quarters\Episode-02_config.json` | Double-encoded UTF-8 (mojibake) in `title_lines` and `credit_lines` of the v11 config, i.e. the title card and credit roll text, while the v11 chain was running. FIXED between my check at about 10:45 and 10:50 (verified: 0 mojibake sequences, no BOM, version v11, mtime 10:50:05). Writer of the bad version unknown (UNVERIFIED; typical cause is PowerShell 5.1 `Get-Content` without `-Encoding UTF8`). No check would have caught it. | a4 output: v11 file had 7 sequences, e.g. `"Episode 2  Â·  Winter Quarters"`, `"PamiÄ™tnik Stefana"`, `"Credits / Å¹rÃ³dÅ‚a"`; `Episode-02_config.pre-v11.json` (v10) and older had 0. a12 re-run: 0. a3 scanned 247 JSON files: only this one was affected. | Keep the fix; add VMD `json_utf8` (no BOM, parses, no mojibake pattern) and run it before every compose; add lesson to Lessons-Learned. Check that compose chunks rendered 10:09-10:50 (title card, credits) used the clean text; `work\compose` had no seg files at 10:46 so the risk looks low (UNVERIFIED). | Y (validator) | No |

### Medium

| Id | Artefact(s) | What is wrong | Evidence | Proposed fix | Script safe? | Jim? |
|---|---|---|---|---|---|---|
| M-01 | `00-Series-Overview.md` | 55 of its 58 relative links are broken (every storyboard and flow link). Links are written relative to `Episodes\` but the file is in `Episodes\_series\`. Generator bug. | a7: `01-Invasion-and-Flight/Episode-01_storyboard.md` resolves to `Episodes\_series\01-...` which does not exist; only 3 links resolve. Generator: `mk_prereqs.py overview()` L138-154. | Prefix `../` in `overview()` and re-run `mk_prereqs.py`. | Y | No |
| M-02 | partition.json, Ep2 and Ep3 storyboards, Production-Tracker, Newsreel-Candidates, prereqs notes | The 12-06/12-07 scope change (Ep2 now ends 29 Jan, Ep3 starts 30 Jan, Ep18 ends 23 Dec, Ep19 31 Jan) reached the scripts and the overview but not these. NOTES 12-06 already says "word counts not yet recomputed". | Words: partition Ep2 2666/2021 vs scripts 2737/2082; Ep3 2556/1954 vs 2476/1893 (Ep4-19 equal). Tracker pages Ep2 `2-3..2-14` (partition 2-3..2-15), Ep3 `2-14..2-26` (partition 2-15..2-26). Ep2 storyboard: page table ends at 2-14 (12 rows, partition ends 2-15), "Ends at: ... (28 Jan 1940)", status line "Scripts cut; ... awaiting Jim's answers (Episodes\prep-PL-flags-ep2-4.md)"; Ep3 storyboard page table starts 2-14. `Newsreel-Candidates.md` headings: Ep2 "to 27 Jan", Ep3 "from 28 Jan", Ep18 "to 22 Dec", Ep19 "to 30 Jan". | Recompute en_words/pl_words from scripts (add to a script, see D), regenerate storyboards (after H-02 fix), tracker and newsreel headings from partition. | P | No |
| M-03 | `Episode-NN_prereqs.json`, storyboard blocks, overview, status page | Generated 2026-12-07 18:45, older than the flow files they summarise (17 of 18). Open Q/C counts differ from a recount. Ep2 gate notes still say "v10" although config, audio, chunks and flow are v11. A possible side effect: the 12-08 10:43 media merge puts text into the CLAUDE column and the counting regex `([QC]): ` is unanchored (UNVERIFIED whether it changed counts). | a2: Ep3 C stored 11 vs recount 1 (Jim answered 13 PL rows at 22:43); Ep4 C 5 vs 6; Ep15 C 0 vs 1; Q counts equal. Ep2 `audio_gate` note "Ep2 v10 in Jim's review"; `journal_pages` "remap to v10 audio". `mk_prereqs.py` L46-58. | Re-run `mk_prereqs.py` after the other agents finish writing flow files; anchor the regex to `^[QC]: `; make Ep2 notes version-free ("current candidate"). | Y (re-run) | No |
| M-04 | Ep14 partition/script, `script_cut` auto check | The last entry of Ep14 is headed "4 VI 1941 Friday" (script-EN "June [sic] 4, 1941, Friday"). 4 June 1941 was a Wednesday; 4 July 1941 was a Friday, so the diary heading is a slip for 4 July. Partition and overview say Ep14 ends 3 Jul. The `script_cut` check passes because its date regex does not match `[sic]` headings, so it compares the last parsable date (3 Jul). | a11: weekdays Wednesday vs Friday. `script-EN.txt` tail of Ep14. Ep15 starts 5 Jul. | Decide how to date it (Jim's rule: keep grandfather's wording as written). Then set partition `last_entry` to [7,4] or add a field `last_entry_as_written`; make the check tolerant of `[sic]`. | N | Yes |
| M-05 | Storyboard runtime estimates | Estimates are systematically short and Ep2/Ep3 exceed the "same length as Ep1" target. | Ep2: est EN 21:08 / PL 18:39, flow totals 24:23 / 22:19 (Ep1 measured 21:34 / 19:27). Ep3: est 20:20 / 18:06, flow 22:51 / 20:14. Ep2 EN speech about 1403 s for 2737 words (117 words/min) vs Ep1 about 127. | Recalibrate estimator to measured words/min (EN 117, PL about 90-100 UNVERIFIED) and show estimated runtime from the latest chunks.json total when audio exists. | Y | Yes: duration target is a decision (Decision-Log "duration consistency" is only in NOTES) |
| M-06 | `Archival-Images\manifest.csv`, `credits.csv`, `Credits.md` | Old 16-episode numbering and folder names; one csv malformed; credits do not join to files on disk. The "episode" labels collide with the new numbering (`03-The-Storm-Breaks`, `04-The-Fall-of-France` vs new Ep3 South to the Vaucluse, Ep4 Storm Breaks). Credits assembly for Ep3+ cannot be verified automatically. | manifest.csv: header has 7 columns; row field counts `[7,7,7,7,7,7,9,10,7,7,7,11,7,8,8,7,7,7,8,7,7]` (6 malformed, unquoted commas; e.g. date_retrieved column holds `' per Wikimedia Commons file page)'`). credits.csv: 70 rows, episode values `02`x25, `01`x15, `04`x11 (old numbering); `file` column holds Commons titles for 47 of 70 rows; the 4 images used in Ep1 (`E1-L2__...` etc.) have no row by file name; 1 duplicate file row. Credits.md headings "Episode 01".."Episode 15" (no 05, 06). Overview itself warns about old numbers; `b_credits.py` regenerates from the old manifests. | Add a `new_ep` column (or map by date range) and a stable `local_path` column; fix quoting; regenerate or retire `b_credits.py`. | P | Yes (which numbering credits use) |
| M-07 | `Episode-02_photos.json` | Stale: 5 ids, config has 6 images (`ph6` is the Ep1 scan `s033_W_i1.jpg`) and events using ph6. File dated 12-02, config 12-08. Prereq item `photos` is marked done. | a8: photos.json ids ph1-ph5; config images ph1-ph6; config events 9, first two `ph4` EN [14,14], `ph6` EN [15,15]. | Regenerate (`mk_config_ep.py` side output) or retire the file in favour of config; update `Episodes\README.md`. | P | No |
| M-08 | `Rights-Register.md` | Covers only the Ep2 intro. The released Ep1 has six open third-party items recorded only in its FINAL README; Ep3-19 media cues carry licence and risk fields with no register link. | Register has one section "Ep2 intro". `Episodes\01-...\FINAL\README.md` L22-30: IWM HU106377 caption guessed, ruins photo, BA-10, NYPL "could not be conclusively determined", Paris-soir, Bundesarchiv 183-1987-1210-502 licence link. | Add Ep1 items and a "per episode" table (item, source, status, episode); generate the Ep3-19 part from media-cues `risk != clear` when an image is actually used. | P | Yes (policy for Ep1 already released) |
| M-09 | `Decision-Log.md` vs `NOTES.md` | Decisions made in NOTES are not in the log (log starts 12-05). | Not in log: 19-episode rescope and page-aligned boundary rule (11-30, 12-01); "eye" respelling for pronoun I (12-02); 1 s black + 1 s portrait lead standard (12-04); numbers lists without commas (12-04); Ep3 weekday labels read as written (12-07); one GPU job at a time (12-08); Ep2 v11 as final-run candidate (12-08); "all metadata must stay correct" (12-08). | Back-fill rows with date and reason; adopt the rule in section E(e). | N | No |
| M-10 | `NOTES.md` | Stale and contradictory lines without a superseded marker (log is append-only, which is fine, but readers cannot tell what is current). | (1) 11-11 "transcripts are Notebook2\transcripts\<id>.txt": folder is empty (0 files). (2) 11-13 "Ep1/Ep2 boundary is inside page 2-6", "Ep1 ends at end of year": Ep1 re-cut 11-30, now pages 1-1..2-2. (3) 12-02 "Ep2 = 15 Dec-27 Jan; Ep3 starts 28 Jan": superseded by 12-06/12-07. (4) 11-30 "Storyboards\Episode-NN.md", "Final\Episode-01", "episodes/partition.json", "episodes/NN.json": moved 12-05 (15 matches of old paths in NOTES). (5) 11-30 "Ep2 jobs EN162/PL145", 12-02 "EN127/PL104": now flow 128/107. (6) 12-02 "Ep2 uses version v6": v11. (7) 12-08 "Ep5-10 pending" media files: all of Ep5-19 exist. (8) 12-08 line says Making-Of\ with five files: folder exists (12-08), contents UNVERIFIED. (9) 11-30 "titles for Ep8 and Ep13 working" vs 12-02 "Ep8,10,12,13,18": partition has 5 working titles (current). (10) line formats vary (`[C] 2026-11-11`, `2026-11-25:`, `- 2026-11-26:`, undated `[C] Narration v3`). | Add a `SUPERSEDED by <date/line>` convention; a `NOTES-current-state.md` (or the register) as the single current-state page; fix the empty-transcripts statement (L-04). | P | No |
| M-11 | `Production-Tracker.csv` | Not updated since 12-03 02:15; no gate or version columns; semantics unclear. | Pages wrong for Ep2/3 (M-02). Ep3 `audio_generated` FALSE although EN v1 exists and PL has 116 of 117 clips; Ep2 `video_rendered` TRUE (v10) with no v11 status; `published` FALSE for Ep1 while the overview says "released" and NOTES say "complete" (three words for one state). `archival_images_sourced` conflict already noted 11-11/11-12 (TRUE for Ep1,3,4 under the old numbering). | Make the tracker a generated view from partition, prereqs and status stages; define state words (complete, released, published) in the register. | P | Yes (state vocabulary) |
| M-12 | `Episode-NN_media-cues.json`, `merge_media_cues.py` | Cues are keyed to EN chunk ids only; PL flows (different chunk count) get no cues. Schema variance. | Ep2 EN 128 chunks vs PL 107; `merge_media_cues.py` touches `Episode-NN_EN_flow.md` only. Ep17-19: 6 cues use `chunk_id` "intro"/"outro". `have` mixes absolute `D:\...` paths, relative paths and free text ("in-journal photos (Mar-Apr scans)", Ep12); 16 of 111 file paths missing (Ep3 x4, Ep5 x3, Ep8 x3, Ep2 x2, Ep4 x2, Ep6 x1, Ep14 x1; names truncated by my parser, so UNVERIFIED which are real). | Add `chunk_ids_pl` or key by source page and entry date; one path form (relative); a `kind` field for pseudo ids. | P | No |
| M-13 | `Newsreel-Candidates.md`, prereqs `global_events`, overview column | Candidate headings carry old ranges (M-02); prereqs events are parsed from this file, so the overview still shows Ep2 intro candidates "Graf Spee" and "Winter War" although the intro was decided 12-03 as the League of Nations expulsion (14 Dec 1939) with the Guardian clipping. INTRO #2 date 1939-11-30 precedes the episode start. Downloaders still write to the old folders (open item). | Overview row Ep2; `Decision-Log` 12-06 (Ep2 intro); NOTES 12-03; `mk_prereqs.py events_for()` L60-66; `status\open-items.md`. | Record chosen intro/outro per episode in prereqs (field `chosen`) and show it instead of candidates; add range check on candidate dates. | P | No |
| M-14 | Active procedure docs | Old paths remain in the documents people follow. | Grep: 118 matches in 29 files (`Storyboards\`, `Final\Episode`, `episodes/partition`, `Episodes\prep-PL`): `BUILD-EPISODE.md` 3, `PRODUCTION-SPEC.md` 6 (also "16 episode"), `PRODUCTION-GUIDE.md` 8, `PIPELINE-TTS.md` 1, `Episode-01/02/03/04/05_storyboard.md` 1-2 each (Ep1 "see Final\Episode-01"). Which hits are harmful: UNVERIFIED. | Replace with `epaths.py` terms; run VMD `stale_paths`. | P | No |

### Low

| Id | Artefact(s) | What is wrong | Evidence | Proposed fix | Script safe? | Jim? |
|---|---|---|---|---|---|---|
| L-01 | `status\open-items.md` | Last edited 12-05. "Ep3 PL flags (prep-PL-flags-ep2-4.md) unanswered": that file is superseded and Ep3 PL has 13 JIM cells filled and Decision-Log answers (12-07). "brak wpisu at 4:36" and "EN voice-line start pops": status unknown after v10/v11 (UNVERIFIED). "Ep1 lacks black/portrait lead": still true. | file text, a2 JIM-filled 13 for Ep3 PL | Rewrite from prereqs and flow flags (generate). | P | No |
| L-02 | `Series-Retro-Log.md` | "v10 and counting"; Ep2 is at v11; Ep3 row absent. | file lines 7-8 | Update on version bump (section E(b)). | N | No |
| L-03 | `prep-PL-flags-ep2-4.md` | Master file, all 112 links broken (`../Images/2-6.jpg`, `02-Winter-Quarters/script-PL.txt`); Ep2-5 have per-episode copies. | a7 | Archive or fix links. | Y | No |
| L-04 | `Notebook2\` | Manifest has 87 rows but the transcription columns (date, words, model, transcribed_on) are empty in all 87; `transcripts\` is empty; transcripts exist only in `calib-fable` (87 files), `read2-fable` (40), `gemini-raw`, `gemini-raw2`, `pilot`. NOTES 11-11 claims transcripts live in `transcripts\`. No README states the status. | a8, a9 | Add `Notebook2\README.md` (status, which folder is authoritative); run `a_stamp.py`/`a_manifest.py` when a set is accepted. | P | No |
| L-05 | `Episodes\02-Winter-Quarters\FINAL\` | README (12-03) describes v7 (EN 23:47, PL 20:52) while the mp4 files are v10 (EN 12-07 20:29, PL 12-07 18:56); its open items are outdated. Descriptions were regenerated 12-07 22:04. No file records which version an mp4 is. | a3 | Write `FINAL\VERSION.txt` (version, date, source manifest) at each package step; regenerate README. | P | No |
| L-06 | `NB1-PHOTO-MAP.md` | Written 11-19 against 128 spread scans and the old Ep1 scope ("Sept - 24 Dec; pages 1-1 to 2-5"); Ep1 now ends 2-2 and the Ep2 scope changed. | file | Mark as historic or regenerate from `Archival-Images\nb1\nb1-photos.csv`. | N | No |
| L-07 | `Lexicon\` | Orphan: no script in `tools\` or `lab\*.py` reads it. Live mechanisms are `text\prep-PL-replacements.tsv` (Ep2-5 only) and spoken-overrides. EN rows still say "assumed from PL decision (Jim to confirm)". | greps | Decide whether Lexicon is the master; if yes make `mk_jobs_ep.py` read it, else archive. | N | Yes |
| L-08 | RESTRUCTURE-MAP csv | 2 target paths do not exist: `Episodes\_series\storyboards_backup-2026-11-30` and `...-12-02` (real folders are `_storyboards-backup-...`). | a6 | Correct the two cells (historic file, optional). | Y | No |
| L-09 | Hygiene | Backups and duplicates (sizes, nothing touched). | `.bak` and `.pre-*` files: 138, 7.3 MB; flow snapshots: 12, 1.6 MB; `_backup*` and `_superseded*`: 238 files, 872 MB (of which `_superseded-finals` 853.7 MB, two Ep1 mp4 of 449.6 MB and 403.9 MB); `_archive` 28 files; `_to_delete` empty. Ep2 `audio\`: 11 EN and 7 PL wav masters = 1.44 GB and 0.82 GB; Ep2 FINAL 4.43 GB. Three byte-identical-size copies of the 12-07 EN snapshot (83,576 bytes: `.md.bak`, `.annotated-...v10review.md`, `.with-notes-2026-12-08.md`); PL 157,424 bytes twice. Ep3-19 each carry `.md.bak` flows (about 4-5 KB smaller or 100+ KB larger). `partition.json.2026-12-07-wrapped.bak` (14.6 KB, wrapped format). | a8, a11, dir listings | Jim decides what may be deleted; a retention rule goes in section E; no deletion now. | N | Yes |
| L-10 | `status\status.json`, `collector_state.json` | Stage states are not version-aware: `2:en:final` and `2:pl:final` read "done" while FINAL holds v10 and v11 PL lipsync/compose is running; `3:pl:voice` "stale" is correct. | collector_state.json stages | Add `version` to stage states (compare config version with the FINAL stamp, L-05). | P | No |
| L-11 | `Lessons-Learned.md` | Rule "never write JSON with `Set-Content -Encoding utf8`" exists; no rule for the read side. | H-03 | Add: on PowerShell 5.1 always pass `-Encoding UTF8` to `Get-Content`; validate JSON after any hand edit. | N | No |
| L-12 | `Episode-03_config.json` | Placeholder opener: points to `lab/video/opener/opener_en_proof.mp4` (Ep1 proof), `opener_len` 71.12, `O` 73.12 (Ep1 timing). Intro for Ep3 is not chosen (prereq `intro_outro` open). Flow OPEN/BLACK/HOLD rows (0:00, 1:11, 1:12) depend on this. | a3, a8 | Regenerate config and flows when the intro is picked. | P | Yes (intro pick, already tracked) |
| L-13 | Misc small | (a) `audio\jobs\ep02_build_report.json` has a UTF-8 BOM (only BOM file of 247). (b) Two Ep1 `work\video\ep01_{en,pl}_v8_fix\plan.json` fail JSON parsing (Windows backslashes, frozen history). (c) `Episode-05_media-plan.md` header "28 May - 1 Jun 1940 start; ends 1 Jul 1940"; Ep8, Ep10, Ep12, Ep13, Ep18 plan headers drop "(working title)". (d) `Episodes\README.md` says chunks.json holds "status"; the key is `gate_status` (all None, 128 of 128). (e) Ep2 storyboard "Start EN/PL" times predate v10/v11 (first page 1:11 vs first chunk 0:45) and two EN cells are blank (UNVERIFIED which build). (f) Ep1: `first_entry`/`last_entry` are null in partition, so `boundary` for Ep2 is hard-coded ("previous episode is Ep1 (released)"); Ep1 has no prereqs, flow, photos or retro. | a3, a8, a10 | Fix individually; add `fill_storyboard_times.py` to the "version bump" step. | P | No |

---

## (C) Cross-check results

All tables below were produced by the scripts in `D:\Claude\_home\audit_scratch\` at 10:40-10:55 on 2026-12-08.

### C1. Per-episode consistency (a1; partition is the reference)

Columns: partition pages | partition dates | partition words EN/PL | script words EN/PL | storyboard est. runtime EN/PL | tracker pages.

| Ep | Pages | Dates | Words (partition) | Words (scripts) | Est. runtime | Tracker pages |
|--:|---|---|---|---|---|---|
| 1 | 1-1..2-2 | (summary, null) | 2735/2109 | 2735/2109 | 21:38 / 19:24 | 1-1..2-2 |
| 2 | 2-3..2-15 | 15 Dec..29 Jan | 2666/2021 | **2737/2082** | 21:08 / 18:39 | **2-3..2-14** |
| 3 | 2-15..2-26 | 30 Jan..23 Mar | 2556/1954 | **2476/1893** | 20:20 / 18:06 | **2-14..2-26** |
| 4 | 2-26..2-39 | 24 Mar..27 May | 3052/2389 | 3052/2389 | 23:57 / 21:45 | ok |
| 5 | 2-39..2-49 | 28 May..1 Jul | 2728/2103 | same | 21:35 / 19:21 | ok |
| 6 | 2-49..2-60 | 2 Jul..24 Jul | 2718/2052 | same | 21:31 / 18:55 | ok |
| 7 | 2-60..2-73 | 25 Jul..2 Sep | 2846/2190 | same | 22:27 / 20:05 | ok |
| 8 | 2-73..2-84 | 3 Sep..29 Sep | 2955/2292 | same | 23:15 / 20:56 | ok |
| 9 | 2-84..2-96 | 30 Sep..11 Nov | 2679/2054 | same | 21:14 / 18:56 | ok |
| 10 | 2-96..3-1 | 12 Nov..17 Jan | 3050/2370 | same | 23:56 / 21:35 | ok |
| 11 | 3-2..3-14 | 20 Jan..15 Mar | 2824/2215 | same | 22:17 / 20:17 | ok |
| 12 | 3-14..3-26 | 16 Mar..18 Apr | 2735/2192 | same | 21:38 / 20:06 | ok |
| 13 | 3-27..3-38 | 19 Apr..31 May | 2728/2158 | same | 21:35 / 19:49 | ok |
| 14 | 3-39..3-48 | 1 Jun..3 Jul (see M-04) | 2711/2158 | same | 21:28 / 19:49 | ok |
| 15 | 3-48..3-60 | 5 Jul..19 Aug | 2688/2129 | same | 21:18 / 19:34 | ok |
| 16 | 3-62..3-74 | 20 Aug..18 Oct | 3013/2425 | same | 23:40 / 22:03 | ok |
| 17 | 3-76..3-86 | 19 Oct..24 Nov | 2764/2219 | same | 21:51 / 20:19 | ok |
| 18 | 3-86..3-96 | 25 Nov..23 Dec | 2624/2135 | same | 20:50 / 19:37 | ok |
| 19 | 3-96..3-108 | 24 Dec..31 Jan | 2976/2410 | same | 23:24 / 21:56 | ok |

Matches across overview (title EN/PL, start and end date, pages, READY or blocked count, open Q), `Episode-Titles.csv` (title EN/PL, folder), storyboard H1 and scope line, prereqs title and scope note, tracker titles and word counts: 0 mismatches except those in bold and listed in C2.

Working-title flags: partition marks Ep8, 10, 12, 13, 18 as "(working title)"; overview, Episode-Titles.csv, tracker, Newsreel-Candidates and prereqs `title` state (open for exactly these five) all agree.

### C2. Mismatch list printed by a1 (11) and a2 (25)

```
2 storyboard      Status line text            "Scripts cut; Ep2 job files generated; awaiting Jim's answers (Episodes\prep-PL-flags-ep2-4"
2 storyboard      page table first/last       2-3..2-14 (12 rows)  vs partition 2-3..2-15
2 Production-Tracker EN/PL pages              2-3..2-14 vs 2-3..2-15
2 script-EN/PL    word count                  2737 / 2082 vs 2666 / 2021
3 storyboard      page table first/last       2-14..2-26 (13 rows) vs 2-15..2-26
3 Production-Tracker EN/PL pages              2-14..2-26 vs 2-15..2-26
3 script-EN/PL    word count                  2476 / 1893 vs 2556 / 1954
3 EN, 3 PL flow   older than jobs json        flow 12-07 22:43 vs jobs 12-07 23:15 / 12-08 10:10
3 PL              clip link to missing wav    1 of 117 (e03pl024, regeneration deferred until Ep2 PL Ditto ends)
3 PL              wav files fewer than rows   116 vs 117
prereqs.json      older than flow files       Ep2-19 (17 of 18; generated 12-07 18:45)
3 prereqs         open C stale                stored 11 vs recount 1
4 prereqs         open C stale                stored 5 vs recount 6
15 prereqs        open C stale                stored 0 vs recount 1
```

### C3. Flow files versus jobs, chunks, wav clips (a2)

Flow rows = rows whose ID matches `eNNxxNNN`; the fixed OPEN/BLACK/HOLD/CREDITS rows are excluded.

| Ep | EN flow rows | EN jobs | EN chunks.json | EN wav | PL flow rows | PL jobs | PL chunks.json | PL wav | Header | Total EN / PL | Q open EN+PL | C open | JIM cells filled |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|---|--:|--:|--:|
| 2 | 128 | 128 | 128 | 128 | 107 | 107 | 107 | 107 | 12-08 / v11 | 24:23 / 22:19 | 0 | 0 | 0 (cleared for v11) |
| 3 | 117 | 117 | 117 | 117 | 117 | 117 | 117 | 116 | 12-07 / v1 | 22:51 / 20:14 | 2 | 1 | 13 (PL) |
| 4 | 129 | 129 | none | 0 | 94 | 94 | none | 0 | text-only | - | 7 | 6 | 0 |
| 5 | 106 | 106 | none | 0 | 68 | 68 | none | 0 | text-only | - | 4 | 5 | 0 |
| 6 | 106 | 106 | none | 0 | 70 | 70 | none | 0 | text-only | - | 5 | 1 | 0 |
| 7 | 128 | 128 | none | 0 | 106 | 106 | none | 0 | text-only | - | 10 | 2 | 0 |
| 8 | 123 | 123 | none | 0 | 80 | 80 | none | 0 | text-only | - | 3 | 1 | 0 |
| 9 | 118 | 118 | none | 0 | 93 | 93 | none | 0 | text-only | - | 2 | 1 | 0 |
| 10 | 124 | 124 | none | 0 | 81 | 81 | none | 0 | text-only | - | 6 | 11 | 0 |
| 11 | 124 | 124 | none | 0 | 101 | 101 | none | 0 | text-only | - | 3 | 4 | 0 |
| 12 | 109 | 109 | none | 0 | 89 | 89 | none | 0 | text-only | - | 10 | 0 | 0 |
| 13 | 125 | 125 | none | 0 | 113 | 113 | none | 0 | text-only | - | 1 | 0 | 0 |
| 14 | 106 | 106 | none | 0 | 95 | 95 | none | 0 | text-only | - | 0 | 2 | 0 |
| 15 | 111 | 111 | none | 0 | 112 | 112 | none | 0 | text-only | - | 2 | 1 | 0 |
| 16 | 119 | 119 | none | 0 | 89 | 89 | none | 0 | text-only | - | 1 | 0 | 0 |
| 17 | 105 | 105 | none | 0 | 73 | 73 | none | 0 | text-only | - | 2 | 3 | 0 |
| 18 | 90 | 90 | none | 0 | 64 | 64 | none | 0 | text-only | - | 1 | 2 | 0 |
| 19 | 111 | 111 | none | 0 | 80 | 80 | none | 0 | text-only | - | 6 | 3 | 0 |

Results: 0 duplicate ids; all rows have the header's column count (11 columns); ids of flow, jobs and (Ep2-3) chunks.json are identical sets; every `Source` link (scan) of every flow file resolves (0 missing); Ep2 all 235 clip links resolve; Ep3 233 of 234. The Q/C columns are the a2 recount (JIM cell empty and CLAUDE cell holds `Q:`/`C:`); they differ from stored prereqs for Ep3, 4, 15 (see C2). EN and PL chunk counts differ for the same text in every episode (EN is finer), so chunk ids cannot be compared across languages (M-12).

### C4. Versions (a3)

| Ep | config.version | EN latest manifest | PL latest manifest | chunks.json version / generated | flow header | FINAL mp4 | Verdict |
|--:|---|---|---|---|---|---|---|
| 1 | v8 | v8 | v8 | none | none | 11-30 (v8 cut) | OK |
| 2 | v11 | v11 (12-08 00:45) | v11 (12-08 00:26) | v11 / 2026-12-08 (EN 1463.3 s, PL 1339.19 s; equal to flow totals 24:23 and 22:19) | v11, 12-08 | EN 12-07 20:29, PL 12-07 18:56 (v10, by design until v11 accepted) | consistent; v11 build in progress (PL Ditto 0/4 segments at 10:46); FINAL README says v7 (L-05) |
| 3 | v1 | v1 | v1 | v1 / 2026-12-07 (EN 1371.19 s = 22:51, PL 1214.83 s = 20:14) | v1, 12-07 | none | consistent; PL one clip pending |

Ep2 manifest lists v1-v11 (EN) and v1, v6-v11 (PL): the PL chain has no v2-v5 because "PL audio v1 copied to v6" (NOTES 12-02), as documented. `v8t` is an unexplained "t" suffix (EN and PL) that sorts before v7 by file time.

### C5. Partition dates versus primary text (a4, a5)

Method: first dated entry on `first_page` and last dated entry on `last_page` from `Text\PL\<page>.txt`, plus the head and tail of each `script-PL.txt` and `script-EN.txt`. All partition page ids exist as `Images\<page>.jpg` (38 of 38).

| Ep | First entry (partition) | Found | Last entry (partition) | Found |
|--:|---|---|---|---|
| 2 | 15 Dec | page 2-3 starts "15/XII/1939" | 29 Jan | page 2-15 holds "29.I 40 Poniedziałek", script ends there |
| 3 | 30 Jan | 2-15 and script head "30 I 40" | 23 Mar | 2-26 "23 III Sobota", script tail |
| 4 | 24 Mar | 2-26 and EN head "Sunday, March 24, 1940" | 27 May | 2-39 lists 27 and 28 May |
| 5 | 28 May | script head "28 V 40 Wtorek" | 1 Jul | script tail "1 lipiec 1940 r." |
| 6 | 2 Jul | script head "2 lipiec 1940 Wtorek" | 24 Jul | script tail; 2-60 begins 25 Jul |
| 7 | 25 Jul | 2-60 | 2 Sep | 2-73 lists 1, 2, 3 Sep |
| 8 | 3 Sep | 2-73 | 29 Sep | 2-84 lists 28, 29, 30 Sep |
| 9 | 30 Sep | 2-84 | 11 Nov | 2-96 lists 10, 11, 12 Nov |
| 10 | 12 Nov | script head | 17 Jan | script tail (3-1 has no date line) |
| 11 | 20 Jan | script head "20 styczeń 1941 roku. Oran" | 15 Mar | 3-14 and tail "15 III 41 Sobota" |
| 12 | 16 Mar | script head | 18 Apr | script tail |
| 13 | 19 Apr | 3-27 | 31 May | 3-38 |
| 14 | 1 Jun | script head "1 Czerwiec 1941 Niedziela" | 3 Jul | **tail heading is "4 VI 1941 Piątek" (M-04)** |
| 15 | 5 Jul | script head | 19 Aug | 3-60 |
| 16 | 20 Aug | 3-62 | 18 Oct | 3-74 |
| 17 | 19 Oct | 3-76 | 24 Nov | script tail; 3-86 lists 25 Nov |
| 18 | 25 Nov | 3-86 | 23 Dec | 3-96 lists 22, 23, 24 Dec |
| 19 | 24 Dec | script head | 31 Jan | script tail; 3-108 is the last page ("Koniec Zeszytu Pierwszego") |

Result: 18 of 18 first dates and 17 of 18 last dates confirmed; one exception (Ep14). My first automated PL regex missed three heading formats ("2 lipiec 1940", "20 styczeń 1941", "1 Czerwiec 1941") and "[sic]" headings; the `script_cut` auto item has the same blind spot (M-04). Date heading formats seen: `15/XII/1939.`, `16.XII.`, `29.I 40`, `14 VIII 1941 Czwartek`, `2 lipiec 1940`, `20 styczeń 1941 roku.`, `1 Czerwiec 1941`; this variety is why a single regex is fragile.

Page and scan facts: `Images\` holds 195 jpg; `Text\PL` and `Text\EN` 195 each, no orphan in either direction. Page ids `2-72` is absent (2-71 then 2-73), `2-74 (2)` and `2-103 (2)` exist as extra files, and from `3-42` onward only even page ids exist (3-43, 3-45 ... 3-107 absent: scans are spreads). So `3-61` and `3-75` are not scans: Ep15 ends `3-60`, Ep16 starts `3-62`, which is correct but a naive "next page = +1" check would fail.

### C6. Other check results

| Check | Result |
|---|---|
| JSON files scanned (all `*.json`, `*.jsonl` under the project except `.git`) | 247; 1 with BOM (`Episodes\02-Winter-Quarters\audio\jobs\ep02_build_report.json`); 2 unparsable (Ep1 `plan.json` x2, frozen history); 1 with mojibake (Ep2 config, then fixed, H-03) |
| Markdown links (25 files with links, 559 links; flow files, snapshots, backups excluded) | 167 broken: overview 55, `prep-PL-flags-ep2-4.md` 112, storyboards 0 |
| Flow `Source` links | 0 broken across 36 flow files |
| Media cues (Ep2-19, 331 cues) | every cue chunk id exists in the EN flow except pseudo ids `intro`/`outro` (Ep17, 18, 19: 2 each); `have` paths: 111 checked, 16 not found (M-12) |
| Prereq items versus template | identical ids and labels in 18 of 18 |
| Titles, tracker, overview versus partition | see C1 |
| `RESTRUCTURE-MAP` | 405 of 407 targets exist |
| `manifest.csv` | 6 of 21 rows malformed; episode labels in old scheme |
| `credits.csv` | 70 rows; 47 `file` values are Commons titles that do not match files on disk; 23 resolve by file name |
| Notebook 2 | `manifest.csv` 87 rows, 18 columns, 0 rows with transcription metadata; `transcripts\` empty |
| git | last commit 2026-11-16; 295 uncommitted paths |

Spot-check ledger (facts verified against primary data): partition 38 date facts (above) and 38 page-id facts; overview 19 rows x 5 fields; `Episode-Titles.csv` 19 rows x 3 fields; tracker 38 rows x 3 fields; storyboards 19 x (title, scope dates, pages, words, ready, open Q); prereqs 18 x (title, scope note, title state); flow files 36 x (row count, id set, columns); chunks.json 4 x (count, total seconds equals flow total); manifests 4 x (entry count, last end); config 3 x (version, referenced paths exist: opener, pages, notebook, outdir, 6 Ep2 images); Rights-Register 1 item set against Ep1 README (6 items missing); Notebook 2 manifest 87 rows against scans.

---

## (D) Proposed `tools\validate_metadata.py` (design only)

Principles: read-only; Python 3 with only stdlib; paths through `epaths.py`; reads JSON with `utf-8` (reports BOM instead of tolerating it silently); one line per check `PASS|WARN|FAIL <check> <detail>`; exit code 0 if no FAIL, 1 otherwise; `--episode N` and `--json` options; `--hints` prints the generator command that would fix a stale artefact (never runs it); about 10 s runtime so it can run from the status collector and before every compose.

| Check | What it does | Prints |
|---|---|---|
| V01 `json_utf8` | every `*.json`/`*.jsonl`/`*.csv` under project (excluding `.git`, `work\compose`, backups): decode, parse, report BOM, mojibake patterns (`Â`, `â€`, `Ä`, `Å` followed by a symbol) | FAIL path + first offending key |
| V02 `partition_schema` | partition rows 1..N consecutive, folder exists, `title_pl` present, working-title flag format, `first_page` <= `last_page` in scan order, page id exists in `Images\`, next episode's `first_entry` > previous `last_entry`, `notebook` field (see E(f)) | PASS/FAIL per row |
| V03 `partition_vs_scripts` | first/last dated entry of `script-EN.txt` against partition (tolerant of `[sic]`, Roman, word-month and weekday formats); words of EN/PL scripts against `en_words`/`pl_words` | table of mismatches (M-02, M-04) |
| V04 `partition_vs_text` | first/last entry against `Text\PL\<page>.txt` | mismatches |
| V05 `derived_vs_partition` | titles, dates, pages, working-title flags in overview, `Episode-Titles.csv`, tracker, storyboard headers, prereqs, Newsreel headings, media-plan headers | table as in C1 |
| V06 `storyboard_tables` | page table first/last row equals partition pages; "Ends at" and status text not containing known stale phrases | mismatches |
| V07 `prereqs_fresh` | prereqs mtime >= newest flow, jobs, config for that episode; recount Q/C from flows with the same rule and compare | STALE list with the fix command |
| V08 `overview_links` | every relative link in generated markdown resolves from the file's own folder | broken links count (M-01) |
| V09 `flow_rows` | per flow file: row count, id set, column count, Source and Clip links resolve; ids equal jobs ids and (when present) chunks.json ids; header `vN` equals config version (Ep with audio) | per episode/language line |
| V10 `versions` | config.version, latest audio manifest, chunks.json version, flow header version, `FINAL\VERSION.txt`, `pages_pl.json` newer than latest manifest | one table per episode; WARN when FINAL is behind config (expected while a candidate is in review) |
| V11 `media_cues` | schema (required keys, `kind`), chunk ids in EN flow, PL mapping, local paths exist, rights `risk` values from a fixed list | counts and list |
| V12 `credits_join` | every image in `Episodes\*\images\archival` and every image in a config `images` entry has a `credits.csv` row by a stable key and a rights-register hook when `license` is not clear; no duplicate keys | FAIL list (M-06, M-08) |
| V13 `csv_shape` | all csv files: header width equals every row width (use `csv` module strictly) | row numbers |
| V14 `decisions_vs_notes` | NOTES lines containing "DECISION" or "(Jim)" dated after 12-05 that have no Decision-Log row on the same date | list |
| V15 `retro_log` | one row in `Series-Retro-Log.md` per episode with any audio; version mentioned equals config version | WARN |
| V16 `stale_paths` | grep active docs for old layout tokens (`Storyboards\`, `Final\Episode`, `episodes/partition`, `archival-images\`, `Episodes\prep-PL`) | file:line |
| V17 `status_vs_prereqs` | `status.json` prereq summary equals prereqs.json; stage `final: done` only when FINAL stamp equals config version | mismatches |
| V18 `git_backup_age` | days since last commit, uncommitted path count, age of backup stamp | WARN over 3 days, FAIL over 7 (H-01) |
| V19 `hygiene` | list `.bak`, `_backup*`, `_to_delete` by size; byte-identical duplicates (hash) | table, never FAIL |
| V20 `notebook2_status` | manifest rows, rows with transcription metadata, authoritative transcript folder from a small `Notebook2\STATUS.json` | table |
| V21 `rights_coverage` | each released or composed episode's used third-party items appear in `Rights-Register.md` | FAIL list |

Suggested wiring: run V01, V07, V09, V10 automatically before `run_ep_video.ps1` compose; run the full set at the end of each work session and paste the summary into `NOTES.md`.

---

## (E) Maintenance procedure

Order rule for generators (needed because of H-02): partition (hand or script) then `mk_storyboards.py` (header and page table only) then `mk_flow*.py` (flows) then `mk_prereqs.py` (prereqs, storyboard block, overview) then tracker and newsreel/credits views then `validate_metadata.py`. Never hand-edit generated tables; edit the source and regenerate. Snapshot flow files before any regeneration (existing rule).

### (a) A chunk or an audio file changes

1. Snapshot the flow files (`*.annotated-DATE-*.md`) before regenerating (Jim's notes live there).
2. Regenerate chunks.json and the flow files (`mk_flow_ep.py N`); `clear_flow_notes.py` only after it succeeded.
3. Remap the page-flip map `work\compose\pages_pl.json` by chunk id (`remap_pages_vNN.py`), because every audio change shifts it.
4. If the audio master changes, a new manifest version is mandatory (see b); if only one chunk changes inside a version, record it in `text\spoken-overrides-*.json` with date and reason.
5. Run `stray_scan.py` and listen (Lessons-Learned), then the ASR omission gate.
6. Re-run `mk_prereqs.py` (counts), `fill_storyboard_times.py` after the next compose, then V07, V09, V10.
7. Move aside `work\compose\seg_*` of the old version before composing (existing rule).

### (b) A version bumps (vN to vN+1)

1. Set `version` in `Episode-NN_config.json` (the compositor reads it) and keep the previous config as `Episode-NN_config.pre-vNN.json`.
2. Confirm manifests `epNN_{en,pl}_vNN_manifest.json`, chunks.json `version`, flow header, `pages_pl.json` all carry the new version (V10).
3. Prereq notes must not hard-code the version (write "current candidate"); update `Series-Retro-Log.md` (builds, trigger, who caught it) and `Episode-NN_retro.md`.
4. When the candidate is packaged into `FINAL\`, write `FINAL\VERSION.txt` (version, date, manifest names, mp4 durations), refresh README and descriptions (`mk_desc_ep.py`), move the previous files to `FINAL\_vNN-date-reason\`.
5. Update Production-Tracker (generated view) and the status stage for that version.

### (c) An episode completes

1. Jim declares it complete: Decision-Log row (date, state word "complete"), `Episode-NN_retro.md` finished, Series-Retro-Log row final.
2. `FINAL\` verified (V10), README lists open rights items; each of them is also added to `Rights-Register.md` (M-08); credits (`Credits.md` rows for images used) regenerated with new numbering.
3. Prereqs: all items done or `na`; overview shows the state word; tracker `video_rendered` and, only after upload, `published` and `publish_date`.
4. Archive: decide retention of superseded wav masters and compose chunks (L-09) with Jim; snapshot (git) and backup.
5. Add lessons to Lessons-Learned and, if they change the method, to `Prereq-Template.json` (`lesson` field).

### (d) Scope or partition changes

1. Decision-Log row first (reason), then edit `partition.json` (keep the previous copy as `partition-vN-date.json`).
2. Recompute `en_words`/`pl_words` from the re-cut scripts (add to the script that cuts them; today this is manual, M-02).
3. Re-cut scripts for both languages, regenerate jobs, flows, storyboards (header, page table), prereqs (script_cut and boundary are auto items), overview, tracker, Episode-Titles.csv, Newsreel-Candidates headings (and media plan headers), `Episode-NN_config.json` title lines (date range line, as the v7 to v10 configs show).
4. Re-check shared pages: the page that holds both episodes' boundary appears in both page tables (partial) and the flow `Source` column.
5. Run V02 to V06; update NOTES with one line pointing to the Decision-Log row.

### (e) A decision is made

1. Append a row to `Decision-Log.md` the same day: date, decision, reason, affects, status (active, superseded by date).
2. Add one NOTES line only as a pointer ("see Decision-Log 2026-12-08, row N") so the two do not drift; mark any older NOTES or Decision-Log row it supersedes with `SUPERSEDED by <date>`.
3. If it changes a rule that the generators apply (spelling out numbers, respelling, dates), change the generator or the template and note the version of the generator; if it is a one-off for an episode, put it in `text\spoken-overrides-*.json`.
4. If it changes the checklist, edit `Prereq-Template.json` and re-run `mk_prereqs.py`.

### (f) A new episode or extra content beyond the 19 (for example Notebook 2, Feb-Dec 1942)

1. Extend the model before adding content: add a `notebook` field (1 or 2) and a `series` or `kind` field (episode, bonus, making-of) to each partition row; page ids are `<notebook>-<n>` today and belong to Notebook 1 only (`Images\`, `Text\`, `Notebooks\1`); Notebook 2 needs its own scan, text and page-map location (`Notebook2\` plus `STATUS.json`, L-04).
2. Remove hard-coded "19 episodes" and "Ep1 (released)" special cases from `mk_prereqs.py` (L140 and the boundary shortcut) and from storyboard headers; compute counts from partition.
3. Append partition rows (new numbers 20 and up; never renumber existing ones); numbering rule for credits and archival files: always use the new episode number plus a date range, never the old scheme (M-06).
4. Create the folder from a template (`Episodes\NN-Title\` with the same shape as `Episodes\README.md`), generate text, jobs, flows, prereqs, storyboard, media plan, add rows to tracker, Episode-Titles.csv, Newsreel candidates (new research), Rights-Register (as items are used), Credits.
5. Add the episode to `Series-Retro-Log.md`, to the status collector's episode list (it reads `partition.json`; UNVERIFIED that it picks up new rows without a restart) and to V02/V05 expectations.
6. Wiki research, entity index and lexicon: extend `Entity-Index.csv` (it has an `episodes` column) with the new numbers.
7. Making-of material goes to `Making-Of\`, not into the episode series metadata.
