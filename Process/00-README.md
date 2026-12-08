# Process documentation - start here

Single reference for how an episode of Stefan Pisulewski's Diary is built: the stages, who does what (Jim, Claude, tooling), every script, the data formats, the status page, the environment, and how to debug it. Written 2026-12-08 from the live system; each section states what was verified against source and what was not.

## Reading order

| If you want to... | Read |
|---|---|
| Understand the whole process and who does what | 01-Overview-and-Roles |
| Build or rebuild an episode, step by step | 02-Episode-Build-Runbook |
| Know a file's fields, who writes/reads it | 03-Data-Formats |
| Know what a text/voice/audio/flow script does, its arguments and failure modes | 04a-Tooling-Text-Voice-Audio |
| Know what a Ditto/compositor/subtitle/FINAL script does; the version-bump procedure | 04b-Tooling-Video-Release |
| Understand or fix the status page | 05-Status-Page |
| Know machines, environments, env vars, backups, PowerShell pitfalls | 06-Environment-and-Ops |
| Diagnose a symptom | 07-Debugging-Playbook |
| Handle rights, media candidates, newsreels | 08-Rights-and-Media |
| Find out whether an old doc is still valid | 09-Legacy-Docs-Disposition |
| Check that all project metadata is consistent and how to maintain it | 10-Metadata-Register-and-Audit (written 2026-12-08: 30 findings, 3 High) |
| Present the history (timeline, problems, decisions, AI/human roles) | `..\Making-Of\README.md` (written 2026-12-08: 166-row timeline, problems, decisions) |

Series-level living records stay where they are: `Episodes\_series\Decision-Log.md` (decisions with reasons, newest first), `Episodes\_series\Lessons-Learned.md` (what went wrong and the rule that came out of it), `NOTES.md` (one line per durable decision, newest last), `Rights-Register.md`.

## How accurate is this documentation

- 01, 02, 07, 08 were written by Claude from the session history and checked against 03-06. 03, 04a, 04b, 05, 06, 09 were produced by read-only passes over the source code and data files; each lists `UNVERIFIED:` items it could not confirm and the conflicts it found between older docs and code (code wins).
- A second, independent verification pass is planned (separate reviewer, spot-checking claims against source). Until it is recorded here, treat any statement without a `path (function)` citation as lower confidence.
- Legacy docs (`PIPELINE-SPEC.md`, `PRODUCTION-GUIDE.md`, `BUILD-EPISODE.md`, `RUNLOG-*`, `STATUS-*`, ...) are NOT maintained; 09 says which are obsolete. Nothing was moved or deleted.

## Maintenance rules

1. Any change to a script's behaviour, arguments, inputs or outputs: update its entry in 04a/04b in the same session and add a "Last verified" date.
2. Any new script type that runs for more than a minute: add it to the status collector CLASSES (05) so the page recognises it.
3. Any new incident: add a row to 07 (symptom, cause, check, fix) and a section to `Lessons-Learned.md`.
4. Any decision: `Decision-Log.md` (top of table) with reason, plus a one-line `NOTES.md` entry.
5. After each work session: append rows to `Making-Of\Timeline.csv` (protocol in `Making-Of\Capture-Protocol.md`).
6. Generated files (`00-Series-Overview.md`, storyboard prereq blocks, flow files) are never hand-edited; regenerate them with their script.

## Open defects in tooling and data (from the 2026-12-08 documentation pass)

Fixed the same day: Ep2 end date in `mk_desc_ep.py` (27 -> 29 January); `remap_pages_v11.py` can no longer run twice; Ep2 v11 config restored after a double-encoding error; status page liveness logic.

Still open (owner: Claude unless noted; none blocks Ep2/Ep3):

| # | Defect | Where | Risk |
|--:|---|---|---|
| 1 | The wait for the Ditto log marker "PROC EXIT" is inert (reads an old log); only the per-segment size check gates the join | `run_ep_video.ps1` | A partially written segment >100 KB would be joined |
| 2 | `check_episode.py composite` validates `FINAL\`, not the new candidate | `lab\check_episode.py` | False pass before release |
| 3 | `FINAL\README.md` of Ep2 still describes v7 | `Episodes\02-Winter-Quarters\FINAL\` | Misleading |
| 4 | `mk_storyboards.py` lacks `import sys`; `mk_config_ep.py` docstring paths stale; `mk_partition2.py` usage names the wrong script; `preflight_episode.py` looks for the wrong build-report path for Ep3 | `tools\` | Errors on first use |
| 5 | Flow-file "fixed rows" are two cells short; a `(gate: m; a; n...)` join bug | `mk_flow_ep.py` | Cosmetic/parse risk |
| 6 | Ep19 `last_entry` vs hard-coded "30 Jan 1942"; Ep2 storyboard says it ends 28 Jan (partition: 29 Jan) | partition / storyboard | Inconsistent dates |
| 7 | Ep2 `pages_pl.json` `a`/`b` fields stale; Ep2 `photos.json` stale vs config events | Ep2 metadata | Confusion when reused |
| 8 | `verify_loop.py` documentation says best-effort take is accepted, but the code deletes failed wavs and relies on the later fill + `fixok` | `tools\verify_loop.py` | Doc/behaviour mismatch |
| 9 | Backups: last logged run 2026-11-16; ~295 uncommitted changes; status files not git-ignored; brokkr reachability unverified | `tools\backup.ps1`, repo | Data-loss exposure - needs Jim's decision |
| 10 | Status "stalled" cannot fire while a GPU job is at >=20% load; no "slow" warning; no emit hooks installed in pipeline scripts | `collect_status.py` | A hung GPU-bound job would show ok |
| 11 | `mk_desc_ep.py` is Ep2-specific (hard-coded chapters/text) | `tools\mk_desc_ep.py` | Wrong descriptions if reused for other episodes |

## In progress (2026-12-08)

- `10-Metadata-Register-and-Audit.md` - a read-only audit of all metadata artefacts (running).
- `..\Making-Of\` - historical record for the making-of video (running).
- Independent verification pass over this folder (not started; planned with a stronger model, spaced out to protect the usage window).