# 03 - Data formats (every file type in the pipeline)

Scope: the files the PL/EN diary-to-video pipeline reads and writes. Everything here was checked against the code that touches the file and against a real file (mostly Ep2 `02-Winter-Quarters`, some Ep3/Ep1). Written 2026-12-08 while Ep2 Ditto and Ep3 TTS were running; nothing was executed.

Conventions used below
- `EPDIR` = `D:\Claude\Projects\Diary\Episodes\NN-Title\`. `LAB` = `D:\Claude\Assets\Diary\lab\`. `HOME` junctions: `D:\Claude\_home\mnt\Projects--Diary` -> `D:\Claude\Projects\Diary`, `D:\Claude\_home\mnt\Assets--Diary` -> `D:\Claude\Assets\Diary` (verified as Junctions). Scripts that build paths from `HOME` need `$env:HOME='D:\Claude\_home'`.
- "UNVERIFIED:" marks something I could not confirm; the text says what I checked.
- Where an older doc disagrees with code, code wins and the conflict is noted as "CONFLICT".

## 0. Encoding and line-ending facts (verified)

| File kind | BOM | Line endings | Why |
|---|---|---|---|
| Python-written JSON on Windows: `partition.json`, job files, manifests, `pages_pl.json`, `ids_*.json` | none | CRLF | `json.dump(open(f,"w"))` in text mode translates `\n` (verified: first bytes `91,13,10` for partition.json and `123,13,10` for `ep02_pl2.json`) |
| Job files last written by `write_bytes` scripts (`leadfix_patch.py`, `wd_patch.py`) | none | LF | those write encoded bytes directly (`_home\leadfix_patch.py`). A later `json.dump` flips them back to CRLF. Result: a mix across files and over time. All readers use `json.load`, so it does not matter |
| Flow files `Episode-NN_{PL,EN}_flow.md` | none | LF | `mk_flow_ep.py`, `mk_flow_text_ep.py`, `add_source_col.py` write with `newline="\n"` (verified: no CRLF in Ep2 PL flow). `clear_flow_notes.py` writes `newline=""` after `"\n".join` so also LF |
| `prep-PL-replacements.tsv` | none (verified `112,97,103` = "pag") | CRLF-tolerant | reader uses `utf-8-sig` and `splitlines()` |
| PowerShell logs written with `*>` or `Out-File` (`_home\*.log`, `*_done.txt`) | UTF-16LE BOM `FF FE` | CRLF | verified on `leadfix.log`, `ep3_tts_pl.log`, `leadfix_done.txt`. Read them with `Get-Content` or `[IO.File]::ReadAllText(path, [Text.Encoding]::Unicode)`, not with Python `open(...,encoding="utf-8")` |
| Anything saved by PowerShell `Set-Content`/`>` | may add a BOM | - | Do not use these for JSON or scripts. The pipeline readers that tolerate a BOM: `mk_jobs_ep.py` (`utf-8-sig` on scripts/tsv), `check_episode.py` (`utf-8-sig` on jobs), stray/lead helpers in `_home` (`read_bytes().decode("utf-8-sig")`). Readers that do NOT: `tts_jobs2.py`, `check_jobs2.py`, `drive2.py`, `verify_loop.py`, `trim_edges.py`, `concat_paced.py`, `apply_batch*.py`, `fixok*.py` (all `json.load(open(f, encoding="utf-8"))`, which fails on a BOM). Rule: write JSON only from Python |

Edit rule: never hand-edit a job file with an editor that adds a BOM; never edit by search-and-replace while a TTS/verify run is open on it (the scripts rewrite the whole file after each item).

## 1. Folder layout (single source: `tools\epaths.py`)

```
EPDIR\
  Episode-NN_storyboard.md  Episode-NN_config.json  Episode-NN_photos.json  Episode-NN_prereqs.json
  Episode-NN_{EN,PL}_chunks.json  Episode-NN_{EN,PL}_flow.md  Episode-NN_retro.md
  Episode-NN_media-cues.json / _media-plan.md   (not covered here; written by media-research work)
  text\   script-EN.txt  script-PL.txt  script-PL-tts-reflowed.txt  prep-PL-replacements.tsv  spoken-overrides-*.json
  audio\  jobs\epNN_{pl,en}2.json  epNN_{pl,en}2\*.wav  epNN_{pl,en}_vN_manifest.json  epNN_{pl,en}_vN_48k.wav
          epNN_{pl,en}_asr.json  mp3\  refs\  _pre-*\ (backups)
  work\   compose\pages_pl.json  video\  logs\  config-backups\
  FINAL\  clips\  images\  music\
```
Functions: `epaths.epdir/text/audio/jobs/refs/mp3/work/video/compose/logs/final/clips/images/config/photos/storyboard/chunks/flow/retro/partition/res` (`tools\epaths.py`). `epaths.num()` takes `ep02`, `2` or `"02"`. `epaths.res(p)`: config paths starting with `Episodes/` are relative to the project root, anything else to the assets root.

## 2. `Episodes\_series\partition.json` (episode scope)

- Writer: `tools\mk_partition2.py --apply` (one-shot, 2026-12-02 page-aligned repartition; see 04a section "Historical"). Day-to-day it is edited by hand. Backups: `partition-v1-2026-11-30.json`, `partition-v2-proposal.json`, `partition.json.2026-12-07-wrapped.bak`.
- Readers: `mk_prereqs.py`, `add_source_col.py` (both accept a plain list or a `{"value": [...]}` wrapper), `preflight_episode.py`, `mk_config_ep.py`, `mk_storyboards.py` (these three iterate it directly as a list and would break on a wrapper). The current file is a plain list (verified: starts with `[`), 19 entries.

Fields (real, Ep2 and Ep19):
```json
{"ep": 2, "title_en": "Winter Quarters", "title_pl": "Zimowe kwatery", "folder": "02-Winter-Quarters",
 "first_page": "2-3", "last_page": "2-15", "first_entry": [12, 15], "last_entry": [1, 29],
 "en_words": 2666, "pl_words": 2021}
```
| Field | Type | Meaning |
|---|---|---|
| `ep` | int | episode number |
| `title_en` / `title_pl` | str | titles. A title containing the text `working` (EN `(working title)`, PL `(tytuł roboczy)`) is a placeholder: `mk_prereqs` item `title` stays open, `preflight_episode.py` warns |
| `folder` | str | directory name under `Episodes\` |
| `first_page`, `last_page` | str `"S-N"` | scan labels (`Images\S-N.jpg`); shared boundary pages are allowed (Ep2 last `2-15` = Ep3 first `2-15`) |
| `first_entry`, `last_entry` | `[month, day]` or `null` | first/last dated entry in the episode. Ep1 has `null` for both. No year is stored: the year is derived by `mk_prereqs.year_of()` and `mk_storyboards.years()` |
| `en_words`, `pl_words` | int | word counts of the cut scripts at partition time (not refreshed automatically) |

Gotchas
- `mk_prereqs` item `script_cut` compares the first/last dated heading found in `text\script-EN.txt` against `first_entry`/`last_entry` as `(month, day)` tuples. A mismatch keeps the episode blocked.
- CONFLICT: Ep19 `last_entry` is `[1, 31]` in partition.json, while `mk_storyboards.py` hard-codes "the end of the diary (30 Jan 1942)" and `mk_prereqs.year_of` comments say Ep19 ends 30 Jan 1942. Partition wins for scope; the storyboard text is stale.
- `mk_storyboards.py` "Ends at" line for Ep2 reads "(28 Jan 1940)" while partition says Ep2 ends 29 Jan (verified in `Episode-02_storyboard.md`). The `Scope:` line is refreshed by `mk_prereqs.py`; "Ends at" and "Status" are not.

## 3. Prerequisites: `Prereq-Template.json` and `Episode-NN_prereqs.json`

### 3.1 `Episodes\_series\Prereq-Template.json`
JSON array of 15 items (verified). If the file is missing, `mk_prereqs.py` writes `DEFAULT_TEMPLATE` (identical list) into it. Item fields: `id`, `label`, `auto` (bool), `blocks` (`voice` | `video` | `release`), optional `lesson` (text shown in the storyboard and carried into each prereqs file).

| id | auto | blocks | computed by (`mk_prereqs.auto_state`) |
|---|---|---|---|
| scope | yes | voice | episode exists in partition.json |
| script_cut | yes | voice | dated headings of `script-EN.txt` vs partition first/last entry |
| boundary | yes | voice | previous episode `last_entry` (with year) is before this `first_entry` |
| title | yes | release | `title_en` has no `working` |
| jobs | yes | voice | both `audio\jobs\epNN_{en,pl}2.json` exist |
| text_flow | yes | voice | both `Episode-NN_{EN,PL}_flow.md` exist |
| flags | yes | voice | no flow row has an open `Q:` (see 3.3) |
| text_gate | no | voice | manual (`mk_prereqs.py set`) |
| respell | no | voice | manual |
| audio_gate | no | video | manual |
| intro_outro | no | video | manual |
| rights | no | video | manual |
| photos | no | video | manual, but auto-flipped to `done` if `Episode-NN_photos.json` exists and the state is still `open` |
| journal_pages | no | release | manual |
| release_gate | no | release | manual |

Adding an item to the template makes it appear in every episode the next time `mk_prereqs.py` runs for that episode (items are rebuilt from the template each run; states of manual items are carried over by `id`).

### 3.2 `Episode-NN_prereqs.json`
Writer: `tools\mk_prereqs.py` only. Readers: `mk_prereqs.py` (carry-over of manual state), humans, storyboard block.
```json
{"episode": 2, "title": "Winter Quarters", "generated": "2026-12-07",
 "ready_for_voice": true, "ready_for_video": false, "open_voice": [], "open_questions": 0, "open_confirmations": 0,
 "global_events": [{"role": "INTRO #1", "event": "Graf Spee scuttled off Montevideo", "date": "1939-12-17"}],
 "items": [{"id": "scope", "label": "...", "state": "done", "auto": true, "blocks": "voice",
            "note": "15 Dec - 29 Jan, pages 2-3 -> 2-15", "lesson": "", "updated": "2026-12-09"}]}
```
- `state` is `done` | `open` | `na`. `updated` exists only on items changed with `set`.
- READY computation (`mk_prereqs.build`): `ready_for_voice` = every item with `blocks == "voice"` is `done` or `na`. `ready_for_video` = `ready_for_voice` AND every `video` item done/na. `release` items never gate READY. `open_voice` lists the ids of still-open voice items.
- `global_events` come from `D:\Claude\Projects\Diary\Newsreel-Candidates.md`: section `## EpN`, bullets of the form `- **INTRO #k: event** (date)` / `OUTRO`; "none" is skipped (`events_for`).
- Special case in code: for Ep2 with no previous file, manual items are seeded to `done` ("Ep2 built before this structure existed") except `audio_gate`, `release_gate`, `journal_pages` (`mk_prereqs.build`). That is why Ep2 `text_gate` and `respell` say that. Real states today: Ep2 ready_for_voice true; Ep3 blocked by `flags`, `text_gate`, `respell`; Ep14 blocked by `text_gate`, `respell` only.

CLI (run with the ditto python, no env vars needed, it uses `epaths`):
```
D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_prereqs.py            # all episodes 2-19
D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_prereqs.py 3 4        # only these
D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_prereqs.py set 3 text_gate done "Jim reviewed 2026-12-09"
```
`set` refuses auto items (assert) and only accepts `done|open|na`.

### 3.3 How `flags` counts questions (`flow_questions`)
For every row of both flow files that starts with ``| `e`` and has at least 11 split parts: JIM = `cs[-3]`, CLAUDE = `cs[-2]`. For each regex hit `([QC]): ` in the CLAUDE cell: a `Q:` with an empty JIM cell is an open question; a `C:` with an empty JIM cell is an open confirmation (never blocks). Consequences: one JIM word clears every `Q:` in that row; a `Q:` in a non-`e` row (OPEN/BLACK/HOLD/CREDITS) is not counted.

## 4. `Episode-NN_storyboard.md` and its generated block

Hand-readable per-episode summary. Two generators write it, with different scope:
- `tools\mk_storyboards.py` regenerates the whole file (scope lines, page table, notable pages, assets, open-questions line) and `00-Series-Overview.md`. It preserves `Start EN/Start PL` columns by reading the old file. CONFLICT/defect: the script uses `sys.path.insert` without `import sys` (first line imports `os,re,json,glob,datetime`) and builds paths from `HOME/mnt/...` and `Text\EN|PL\S-N.txt`; as written it raises NameError at line 5. UNVERIFIED whether a patched copy exists; I did not run it. Treat the storyboards as maintained by `mk_prereqs.py`.
- `tools\mk_prereqs.py` (current) replaces only the block between the markers and the `- **Scope:**` line (regex up to ` · folder`):
```
<!-- PREREQS:START (generated by tools\mk_prereqs.py from Episode-02_prereqs.json; edit states with `mk_prereqs.py set`) -->
## Prerequisites
**READY for voice** · not ready for video · open questions: 0 (confirmations with default yes: 0) · updated 2026-12-07
Working files: [PL flow](Episode-02_PL_flow.md) · [EN flow](...) · [prerequisites JSON](...) · [spoken-text overrides and logs](text/)
**Before voice generation**
- [x] Scope and boundaries set (partition.json) - 15 Dec - 29 Jan, pages 2-3 -> 2-15 *(auto)*
...
<!-- PREREQS:END -->
```
If the markers are missing, the block is inserted after the first `- **Status:**` line. `[x]` = done or na. Do not hand-edit between the markers. `mk_prereqs.py` also rewrites `Episodes\_series\00-Series-Overview.md` (table of episodes; keeps the text after `## Research files keyed`).

## 5. Spoken-text inputs in `EPDIR\text\`

| File | Writer | Reader | Notes |
|---|---|---|---|
| `script-EN.txt` | `mk_partition2.py --apply` (cut from the whole-diary scripts), later hand/batch edits | `mk_jobs_ep.py` (EN), `mk_prereqs.py` (script_cut), `mk_flow_*` (Original column), `check_episode.py` | English transcript. Paragraphs separated by a blank line; notebook page breaks are mid-paragraph line breaks. Backups `*.pre-batch.bak`, `*.2026-12-07-pre-cut.bak` |
| `script-PL.txt` | same | `mk_flow_*` (Original column, `align`), `preflight_episode.py` | Polish transcript as written (abbreviations, roman-numeral dates) |
| `script-PL-tts-reflowed.txt` | same (a re-flowed copy of the PL text) | `mk_jobs_ep.py` PL source (used if present, else `script-PL.txt`) | the PL text the voice job is built from |
| `prep-PL-replacements.tsv` | partition step (rows per page) and by hand | `mk_jobs_ep.py` (`paras()`) | see 5.1 |
| `spoken-overrides-*.json` | `apply_batch_ep2.py`, `apply_batch2_pl.py`, `apply_batch2_en.py` | humans; `verify_loop.py` can use one as its ids file | see 5.2 |
| `mkjobs-report.json` (Ep3) | UNVERIFIED who wrote it: `mk_jobs_ep.py` only prints the report to stdout, no code writes a file | `preflight_episode.py` reads a different path, see below | content has the same keys as the printed report |

### 5.1 `prep-PL-replacements.tsv`
Header (skipped via `[1:]`): `page<TAB>find<TAB>replace<TAB>kind<TAB>note`. Real rows:
```
2-6	1 I 1940 NOWY ROK	pierwszego stycznia tysiąc dziewięćset czterdziestego roku NOWY ROK	date	genitive as Ep1; year as ordinal
2-6	W kieszeni mam tylko 3 centymy	W kieszeni mam tylko trzy centymy	numeral	acc. pl.
```
Mechanics (`mk_jobs_ep.paras`): applied only to a path ending `.txt` whose name contains `script-PL` and only if the tsv exists. Column 0 is only a label. For each line with at least 3 columns: if `find` occurs in the text, replace the FIRST occurrence only (`t.replace(find, repl, 1)`), count `applied`; otherwise log `"<page>: <find[:40]>"` into `unmatched`. Rows are applied in file order on the raw script, before `pl_dates`, `pl_sup_times` and `pl_text.normalize`. Ep2 build report: 88 applied, 1 unmatched (`2-14: 28 I 40 Niedziela`). Gotchas: a `find` that occurs twice only fixes the first; a find string spanning a line break will not match (the text is not whitespace-normalised at this stage, only `\r` removed); keep `find` unique and exact.

### 5.2 `spoken-overrides-batch*.json`
Provenance log of a batch edit, keyed by chunk id (so `set(json.load(f))` yields the ids; `verify_loop.py` relies on that for its IDSFILE argument).
```json
{"e02pl000": {"old": "piętnastego grudnia ... roku Chorąży ...", "new": "piętnastego grudnia ... roku. Chorąży ...", "why": "Jim PL review 2026-12-07 (date full stop / pacing)"},
 "e02pl005": {"why": "retake: stray 'kropka' next to this chunk"}}
```
`old`/`new` are present only when the text changed; entries with just `why` are redo-only. `apply_batch_ep2.py` also uses key `new` alone for appended tail chunks. These files are logs, not inputs: nothing re-applies them.

CONFLICT (preflight): `preflight_episode.py` looks for `jobs\epNN_build_report.json`. Ep2 has `audio\jobs\ep02_build_report.json` (keys `en`, `pl`, `pl_replacements`; verified), Ep3 has only `text\mkjobs-report.json`, so Ep3 preflight prints "jobs not generated yet" even though jobs exist.

## 6. Job files `audio\jobs\epNN_{pl,en}2.json`

Writer of the file skeleton: `LAB\mk_jobs_ep.py EP [--force]`. Everything after that is mutated in place by the voice scripts. One file per language. Top level: `{"name": "ep02_pl2", "items": [ ... ]}`.

Real item (Ep2 PL, trimmed):
```json
{"id": "e02pl000",
 "text": "piętnastego grudnia tysiąc dziewięćset trzydziestego dziewiątego roku. Chorąży Czapiński złapał pierwszą wszę. ...",
 "lang": "pl", "seed": 108037,
 "out": "D:\\Claude\\Projects\\Diary\\Episodes\\02-Winter-Quarters\\audio\\ep02_pl2\\e02pl000.wav",
 "exp": ["piętnastego"], "par": 0, "lead": null, "_lead0": "Tak.", "why": [],
 "heard": "Tak, 15 grudnia 1939 roku. Chorąży Czapiński złapał pierwszą wszę. Zapisuje się do kółka",
 "heard_full": "15 grudnia 1939 roku. Chorąży Czapiński ... Walczak skądś zdobywa butelkę pysznego wina.",
 "status": "ok", "_vok": "3b3b7920490191d6da4ec886b32ab17d108037", "_trim": 108037}
```

| Field | Type | Meaning | Set by |
|---|---|---|---|
| `id` | str | `e{NN}{lang}{nnn}`, e.g. `e02pl000`. Ids are stable keys for notes, flow rows, overrides. Never renumbered; merged chunks are deleted and the gap stays (Ep2 EN has no `e02en021`) | `mk_jobs_ep.py`; `apply_batch_ep2.py` (adds `e02pl104..106`, `e02en128..131`, drops merged ids) |
| `text` | str | exactly what the voice is given (after lead-in is prepended at TTS time). Digits must not remain (`check_episode.py` gate; `mk_jobs_ep` report `digits_left`) | `mk_jobs_ep.py`; edited by `apply_batch*`, `wd_patch.py` |
| `lang` | `"pl"`/`"en"` | selects Whisper language and reference voice logic | mk_jobs_ep |
| `seed` | int | torch seed. Initial PL `8000+100000*(EP-1)+n`, EN `7000+100000*(EP-1)+n`. Bumped: +101 per failed round (`drive2.py`, `verify_loop.py`), +31/+37 per batch redo (`apply_batch*`) | mk_jobs_ep, drive2, verify_loop, apply_batch* |
| `out` | str | absolute wav path. Normal naming from `mk_jobs_ep.py`: `...\audio\ep02_pl2\e02pl000.wav` | mk_jobs_ep. NOTE: Ep2 EN items still point at `...\ep02_en2\000.wav` (old numeric naming; ids and file names diverge after the merges), whereas Ep3 uses `e03en000.wav`. Cause UNVERIFIED (inferred: Ep2 EN predates the generic builder; `apply_batch_ep2.py` still writes `{n:03d}.wav` for new EN tail chunks) |
| `exp` | list[str] | one expected first token (`ftok(text)`) used by the first-word gate in `check_jobs2.py`. Recomputed whenever text is edited | mk_jobs_ep, apply_batch* |
| `par` | int | paragraph index in the source script. Used by `concat_paced.py` (3-unit pause on paragraph change) and `mk_flow_text_ep.py` | mk_jobs_ep |
| `lead` | str or null | lead-in word to prepend. Starts as `"Tak."` (PL) / `"Yes."` (EN). `check_jobs2.py` sets it to `null` after it has cut the lead from the wav. A non-null `lead` means "the wav on disk (if any) still contains the lead" | mk_jobs_ep, check_jobs2 (clears), `drive2.py` (re-arms from `_lead0`), `leadfix_patch.py` (re-arms) |
| `_lead0` | str | permanent copy of the lead word. The guard `lead = it.get("lead") or it.get("_lead0")` in `tts_jobs2.py:13` and `check_jobs2.py:26` means a lead is ALWAYS generated and always cut | mk_jobs_ep |
| `status` | `"ok"`/`"fail"`/absent/`"todo"` | `ok` = accepted, skipped by TTS and check. `fail` = last check failed. Absent = needs (re)generation. `wd_patch.py` writes the literal `"todo"` (anything not `ok` behaves the same) | check_jobs2, drive2 (pops), verify_loop (pops), fixok_* (forces ok), apply_batch* (pops) |
| `why` | list[str] or str | gate failures from `check_jobs2.py`: `lead word not found`, `no speech`, `late start 0.9s`, `first word X`, `tail 2.1s`, `omitted: ...`. Empty list = clean. `fixok_*` writes a plain STRING `"manual-accept after retries: LISTEN"` (or `... after 10 rounds ...`) | check_jobs2, fixok* |
| `heard` | str | first 90 characters of the Whisper transcript of the PRE-cut take, so it may begin with `Yes.`/`Tak,` | check_jobs2 |
| `heard_full` | str | full transcript. From `check_jobs2` it is the pre-cut take (includes the lead). From `verify_loop.py` strict check it is the transcript of the accepted (cut) wav. Present for only some items (Ep2 PL: 67 of 107) | check_jobs2, verify_loop |
| `_vok` | str | `md5(text)+str(seed)` of the take that passed the strict check. Strict check is skipped when it still matches | verify_loop |
| `_trim` | int | the `seed` for which `trim_edges.py` already examined the wav. A seed change re-arms trimming | trim_edges |
| `_I` | str (EN, Ep2 only: 19 items) | note that the pronoun I was respelled `eye` | one-off Ep2 edit |
| `note` / `_note` | str | free-text provenance, e.g. `hand-accepted 2026-12-03: place-respelling ASR false positive`, `take en_f33 (...)` | one-off scripts |
| `composed` | bool | UNVERIFIED producer (`patch_composed.py` only edits `concat_paced.py`; `compose_caps.py` builds spliced clips for Ep1). `concat_paced.py` skips splice and pacing inserts for items with `composed` truthy; `apply_batch_ep2.py` strips it from new tail items | Ep1-era tooling |
| `_redo`, `_new` | bool | transient flags inside `apply_batch*.py`; removed before the file is saved | apply_batch* |

Lifecycle: `mk_jobs_ep.py` (no status) -> TTS wav -> `check_jobs2.py` (`ok`/`fail`, lead cut and cleared) -> `drive2.py`/`verify_loop.py` retry failed ones with `seed+101` (wav deleted, `status` popped, `lead` re-armed from `_lead0`) -> `fixok_ep.py`/`fixok_any.py` accept leftovers -> `trim_edges.py` (sets `_trim`) -> `concat_paced.py` uses items with `status == "ok"` only.

Real status distribution (verified): Ep2 PL 107 ok; Ep2 EN 128 ok (16 have a non-empty `why`: 10 are list-type gate reasons that were hand-accepted as ASR false positives, e.g. `["omitted: kway kee dahn"]`; 6 are the STRING form written by `fixok_*`: 5 `manual-accept after retries: LISTEN`, 1 `manual-accept after 10 rounds: LISTEN`); Ep3 EN 117 ok; Ep3 PL 116 ok + 1 pending (`e03pl024`, being regenerated); Ep4-9 jobs exist with no audio (only `id,text,lang,seed,out,exp,par,lead,_lead0`).

Backups next to the job: `epNN_xx2.json.pre-*.bak`, `.2026-12-0X-*.bak` (made by the batch scripts and ps1 chains before writing). Chunk wav backups: `audio\_pre-leadfix-epNN_xx\`, `audio\epNN_xx2\_omission-2026-12-03\`, `*.wav.pretrim` (trim_edges), `*.wav.preyes` (cut_yes).

Build report (`mk_jobs_ep.py` stdout JSON; saved by hand as `jobs\epNN_build_report.json` for Ep2):
```json
{"en": {"src": "script-EN.txt", "dropped_fragment": null, "captions": [], "pagenums": [], "dates_prepended": 24, "items": 127,
        "digits_left": [], "longest": 225, "first": "...", "last": "...", "written": true},
 "pl": {"src": "script-PL-tts-reflowed.txt", "no_entry": 1, "items": 104, "digits_left": ["e02pl023"], "written": true},
 "pl_replacements": {"applied": 88, "unmatched": ["2-14: 28 I 40 Niedziela"]}}
```
Gotcha: `"written": false` + `"note": "exists; use --force"` means the existing job was NOT overwritten. `--force` overwrites the whole job, destroying statuses and seeds (no backup is made by the script).

## 7. Audio outputs

### 7.1 Take wavs
`audio\epNN_{pl,en}2\<id>.wav`: mono float32 written by `soundfile` -> 16-bit PCM, 48000 Hz (verified with ffprobe on `e02pl000.wav`: `sample_rate=48000 channels=1`). Model sample rate is read from `model.tts_model.sample_rate` in `tts_jobs2.py`. After `check_jobs2` the lead-in has been cut off the file; `trim_edges.py` may also cut stray edge sounds (original kept as `<wav>.pretrim`).

### 7.2 Manifest `audio\epNN_{pl,en}_vN_manifest.json` and `_48k.wav`
Writer: `LAB\concat_paced.py JOB NAME [U]` where `NAME` is e.g. `ep02_pl_v11` (also names the output). The version token (`v11`, `v1`, `v8t`, ...) is free-form; the compositor reads the one named in `Episode-NN_config.json` `version`.
```json
[{"id": "e02pl000", "start": 0, "end": 18.61, "text": "piętnastego grudnia ... Walczak skądś zdobywa butelkę pysznego wina."},
 {"id": "e02pl001", "start": 19.71, "end": 39.22, "text": "szesnastego grudnia. Przybywa transport z Belgii ..."}]
```
List, in job order, only items with `status == "ok"`. `start`/`end` are seconds in the paced `_48k.wav` (rounded to 0.01), including the silences inserted inside chunks. Gap before a chunk = `max(0.1, u*U - 0.1)` seconds (see 04a). `text` is the job text at concat time. The `_48k.wav` is 48 kHz mono PCM16; `mp3\NAME.mp3` is a 96 kbit/s copy. Sibling `NAME_manifest.json` and `NAME_48k.wav` are always written together. `check_episode.py` gates: manifest monotonic, wav duration within 1 s of the last `end`, chunk 0.5-40 s, job count equals manifest count.

Gotchas
- A manifest is a snapshot: the number and ids of chunks in the config `anchors`, `events`, `pages_pl.json` and the flow files are only valid for the manifest they were built from. After any merge/split/add, remap (`remap_config_ep2.py`, `remap_pages_*.py`).
- `config_v10_ep2.py` simply copies `ep02_en_v9_manifest.json` to `ep02_en_v10_manifest.json` so the compositor finds the EN manifest under the new version token. Version tokens in `audio\` therefore do not always mean a new render.
- Old versions are kept (Ep2 has v1..v11 plus `v8t`); each `_48k.wav` is about 120-135 MB.
- `lab\out\wcache\<id>_<mtime>_<len>.json` caches word timestamps used by `concat_paced.py`; keyed by id, integer mtime of the wav and the trimmed length.

### 7.3 `audio\epNN_{pl,en}_asr.json` (per-chunk ASR)
Writer: `tools\asr_chunks_ep.py EP` (both languages in one run). Shape: object `{chunk id: full Whisper-medium transcript of the accepted wav}`, e.g. `{"e02pl000": "15 grudnia 1939 roku. Chorąży Czapiński złapał pierwszą wszę. ..."}` (107 entries for Ep2 PL). Digits and lowercase names come straight from Whisper. Consumers: `mk_flow_ep.py` (QA column, preferred over `heard_full`), `_home\stray_scan.py`. Chunks without a wav raise an error in `asr_chunks_ep.py` (no existence check).

### 7.4 `audio\epNN_{pl,en}_fullasr.json` (Ep2 only)
List of `{"id","recall","missing_runs","inserted_runs","text","heard"}` from `LAB\verify_full_asr.py JOBJSON OUT.json` (a run of 4 or more spoken words missing or inserted is listed). Produced by `LAB\run_fullasr_ep02.ps1` into `lab\out\`; UNVERIFIED how it got into `audio\` (probably moved by the 2026-12-05 restructure). No pipeline script reads it.

## 8. Chunk metadata `Episode-NN_{PL,EN}_chunks.json`

Writer: `tools\mk_flow_ep.py` (needs finished audio). Readers: `build_episode.py` (only when config `scroll == "chars"`: uses `chunks[i].original` or `spoken` lengths), human review. Top level: `{"episode","lang","version","generated","total_seconds","opener","speech_starts","credits_start","alignment_ratio_original","chunks":[...]}`. Real header (Ep2 PL): version `v11`, generated 2026-12-08, total 1339.19, opener 43.0, speech_starts 45.0, credits_start 1324.19, alignment_ratio_original 0.838.

Chunk item:
```json
{"id": "e02pl001", "index": 1, "lang": "pl", "paragraph": 1, "audio_start": 19.71, "audio_end": 39.22,
 "master_start": 64.71, "master_end": 84.22, "original": "16.XII. Przybywa transport ...", "source_pl_approx": "",
 "spoken": "szesnastego grudnia. ...", "respellings": ["16 XII -> szesnastego grudnia", "150 -> stu pięćdziesięciu", "p -> pana"],
 "heard": "16 grudnia przybywa transport ...", "gate_status": "ok", "gate_why": [], "seed": 109149,
 "on_screen": [{"t": 64.71, "state": "avatar + journal 13R"}]}
```
`audio_*` = seconds in the language audio manifest; `master_*` = seconds in the finished video (`O + audio`, with pauses added); `original` = aligned slice of `script-XX.txt`; `source_pl_approx` (EN only) = matching Polish passage found through config `anchors`; `on_screen` = compositor state timeline. The compositor index/length check: if the number of rows differs from the PL manifest it falls back to time-based scrolling and prints `SCROLL: chunks.json rows N != manifest M` (`build_episode.py`).

## 9. Flow files `Episode-NN_{PL,EN}_flow.md` (the review surface)

### 9.1 Layout (verified on Ep2/3 and all later episodes)
Title line, `Generated DATE from the **vN** build ...`, a `## How to flag a row` section, then the table. Exact header and separator written to every flow file (after `add_source_col.py` has run):
```
| ID | Start | Clip | Original | Spoken | Respellings | On screen | QA | Source | JIM | CLAUDE |
|---|---|---|---|---|---|---|---|---|---|---|
```
Generators write a 10-column header (no Source); `add_source_col.py` then inserts `Source` three positions from the right (before JIM). Cells by position after `re.split(r"(?<!\\)\|", line)` (leading/trailing empty parts): `[1]` ID, `[2]` Start, `[3]` Clip, `[4]` Original, `[5]` Spoken, `[6]` Respellings, `[7]` On screen, `[8]` QA, `[9]` Source, `[10]` JIM, `[11]` CLAUDE. In code written from the right: JIM = `c[-3]`, CLAUDE = `c[-2]`. Every tool (`seed_flags_ep`, `mk_prereqs`, `clear_flow_notes`, `flag_*`) relies on Original = `[4]`, Spoken = `[5]`, JIM/CLAUDE = last two cells. A literal `|` inside a cell is escaped `\|` (`esc()` in `mk_flow_ep.py`); newlines inside a cell become `<br>` or a space.

Row kinds (verified by counting rows: only Ep2 and Ep3 flow files contain the 4 fixed rows; Ep4-19 have chunk rows only, consistent with having been produced by `mk_flow_text_ep.py`, which never writes fixed rows):
| ID | Cells | Notes |
|---|---|---|
| `` `OPEN` `` `` `BLACK` `` `` `HOLD` `` `` `CREDITS` `` | 9 cells (11 split parts) | fixed intro/outro rows from `mk_flow_ep.py hdr()`. Defect: they are two cells short of the 11-column header (verified by counting: chunk rows split into 13 parts, these rows into 11), and the arguments of `hdr()` are mis-mapped, so the timeline text lands in the "On screen" column and any carried note lands in the QA/Source positions. They do not get a Source link |
| `` `e02pl000` `` ... | 11 cells (13 split parts) | one row per voice chunk, id = job id |

Cell content (chunk rows, from `mk_flow_ep.py` main loop):
- Start: `m:ss` in the finished video (`mmss(O + chunk start)`); blank in text-only drafts.
- Clip: `[▶ play](audio/ep02_pl2/e02pl000.wav)` relative to the episode folder (`os.path.relpath(out, epdir)`), so it points at the take, not at the paced master.
- Original: the slice of `script-XX.txt` aligned to the chunk by `difflib` on folded tokens (`align`, `slice_txt`); paragraph breaks inside the slice show as ` ¶ `. EN rows add `<br>PL source (approx.): ...` (full audio flow) or `<br>PL source (paragraph): ...` on the first chunk of a paragraph (text-only draft).
- Spoken: `text` of the chunk.
- Respellings: `original -> spoken` substitutions from a token diff (first 8, `;`-separated), informational only.
- On screen: text from the compositor timeline: `avatar + journal 13R`, `journal 15L dimmed + PHOTO CARD ph1 (s015_R_i1.jpg), avatar out`, transitions as `... -> [0:47] avatar + journal 13R`. `journal 13R` = notebook sheet position 13, right half.
- QA: blank when the transcript matches. Otherwise `said “x” for “y”` (up to 3, max 220 chars) from `qa_diff` (numbers, hyphen respellings, `yes/tak` lead and one-word near-matches ignored; similarity >= 0.75 ignored), plus ` (gate: ...)` when the job `why` is non-empty. DEFECT (verified): `'; '.join(it['why'])` is applied to the STRING `why` written by `fixok_*`, so 6 rows in the Ep2 EN flow show `(gate: m; a; n; u; a; l; ...)` (16 EN rows carry a `(gate: ...` tag in total).
- Source: scan links, see 9.4.
- JIM: free text typed by the reviewer (the reviewer owns this cell; no script ever writes it except `clear_flow_notes.py` and the carry-over).
- CLAUDE: answers and seeded questions.

### 9.2 Flag codes and Q:/C: conventions
JIM cell starts with a code (text in the file header): `A:` audio, `V:` visual, `T:` text, `S:` sync, `?` other, `!!` prefix for urgent; "do not type `|`, use `/`". Real examples in snapshots: `A: stray "kropka" as the first word.`, `OK`.
The CLAUDE cell holds Claude's reply (fixed / question / won't fix) and system seeds:
- `Q:` question that BLOCKS voice generation until the JIM cell of that row has any text (`A: yes`, `A: ok`, anything). Counted by `mk_prereqs.py` item `flags`.
- `C:` confirmation; default YES unless the reviewer writes in JIM. Reported as `open_confirmations`, never blocks.
- Seeded text ends with `[auto]` (`seed_flags_ep.py`). Re-running replaces only the `Q:`/`C:` text that ends with `[auto]` (regex `(?:Q|C): .*?\[auto\](?:<br>)?`); JIM cells and Claude's own answers are untouched. Several seeds in one cell are joined with `<br>`.
- Markers added by hand/script: `✎ v10 WORDING edit: "x" -> "y"`, `✎ v10 punctuation/pause edit only (same words)`, `✎ v10 re-rendered or re-trimmed (text unchanged)` (`_home\ep2_markup.py`; it removes an earlier `✎ v10` prefix first, so it is idempotent).
- Real seed examples (Ep3): `C: (episode-level, chunk not located) Stray page numbers, not decided: 2-37 "19", 2-50 "25". - [scan 2-37](../../Images/2-37.jpg) [auto]`; `Q: weekday “Saturday” does not match February 4, 1940 (a Sunday); typo in the diary or the transcription? check the scan [auto]`.

### 9.3 Seeding sources (`seed_flags_ep.py EP`)
(1) bullets (`- `) under `## Episode N:` in `Episodes\_series\prep-PL-flags-ep2-4.md` (the master); a bullet already containing `A:` is skipped; classification: contains "stray page number" -> `C`; `OK?` with a single `?` -> `C`; any other `?`/"not decided"/"how to narrate" -> `Q`; else `C`. Placement: the first quoted snippet (3-45 chars) found in a PL row's Original; not found -> placed on the first PL row as "(episode-level, chunk not located)". (2) lint of PL rows (`Brak wpisu` ending, date not read as date, superscript times, `..`/`…`, long numbers, unexpanded abbreviations, Saint names, digits left) and of EN rows (digits left, `No entry`), plus a date lint (weekday vs date, out-of-sequence). Defect: nothing prevents the seeded text from landing in a cell when a row has fewer than 10 split parts (it skips them via `len(c) > 9`).

### 9.4 Source column (`add_source_col.py [EP ...]`, default Ep2-19)
Links to scan images: `[2-3](../../Images/2-3.jpg)` (relative to the episode folder; labels from `Images\S-N.jpg`). PL rows: exact page assignment when `Archival-Images\nb1\nb1-page-map.csv` covers the episode (code comment says currently Ep2-Ep5): the first 3 (then 2) non-date words of each half-page `first_words` are searched forward in the PL Original column; a row with a page break inside lists two pages; missed pages are interpolated by text share. EN rows reuse the PL page boundaries by share of text and are prefixed `≈ `. Episodes not covered by the page map: every row is an estimate `≈` (even spread of text over the episode's pages, expect +/- 1 page). Idempotent: if the header already has `Source`, cells are recomputed in place (`cs[len(cs)-4]`). It is called automatically at the end of `mk_flow_ep.py` and `mk_flow_text_ep.py` (via `subprocess`, `sys.executable`).

### 9.5 Notes are carried by chunk id
`mk_flow_ep.py` and `mk_flow_text_ep.py` read the old file first (`carry_notes`), keep the last two cells of every row whose id matches `^`?(eNNplNNN|OPEN|BLACK|HOLD|CREDITS)`?$` (the text-only variant: chunk ids only) and write them into the regenerated file, after copying the old file to `<file>.bak` (overwriting any previous `.bak`). A chunk whose id disappeared loses its note. A hard-coded `SEED` dict in `mk_flow_ep.py` injects a note for `e02pl017` when no carried note exists (Ep2-only hack).

### 9.6 `clear_flow_notes.py FILE.md [FILE2.md ...]`
Blanks JIM and CLAUDE (`c[-3]`, `c[-2]`) of every row whose first cell matches `^\| (`|\*\*)?(e02|e03|OPEN|BLACK|HOLD|CREDITS)`, only if the row has at least 11 split parts. Before editing it copies the file to `<name>.with-notes-<today>.md` unless that backup already exists. Gotchas: (a) the id filter is hard-coded to `e02` and `e03`, so for Ep4-19 it clears nothing; (b) it edits in place: run it only AFTER a successful `mk_flow_ep.py` (a failed regeneration followed by clear once wiped notes; restored from a snapshot - `Lessons-Learned.md`); (c) it also blanks seeded `Q:`/`C:` text in CLAUDE.

### 9.7 The annotated snapshot convention
Before any regeneration the flow files with Jim's notes are copied to `Episode-NN_{PL,EN}_flow.annotated-YYYY-MM-DD[-label].md` (e.g. `Episode-02_PL_flow.annotated-2026-12-08-v10review.md`, 44 rows with notes in that PL snapshot). The snapshot is the only durable record of a review round, because regenerated flow files have empty JIM cells. Other manual copies: `*.with-notes-DATE.md` (made by `clear_flow_notes.py`), `*.with-old-notes-DATE.md`, `*.md.bak` (made by `mk_flow_*`, overwritten each run), `*.pre-triage.bak`, `*.preclip.bak`. No script reads the snapshots. Rules recorded in `Lessons-Learned.md`: snapshot first; clear only after a successful regeneration.

### 9.8 Text-only drafts
`tools\mk_flow_text_ep.py EP` writes the same table from the job text only (Start, On screen, QA blank). The heading says `- TEXT-ONLY DRAFT`; the flag-code list is shorter. Used for Ep3-19 before any voice exists. When voice exists, `mk_flow_ep.py` replaces the file and re-attaches notes by id.

## 10. `Episode-NN_config.json` (compositor config)

Writer: `tools\mk_config_ep.py` (defaults; backs up an existing file as `.bak`), then hand/`remap_config_ep2.py`/`config_v10_ep2.py` edits. Reader: `LAB\video\ep1\build_episode.py` (via `epaths.config`), `check_episode.py`, `mk_flow_ep.py` (through build_episode), Ditto plan/run scripts. Real key list (Ep2, v11): `ep, version, O, outdir, opener, opener_audio, opener_en, opener_pl, opener_len, pages, notebook, zoom, anchors, pauses, images, events, closeups, title_lines, title_box, credit_lines, music, scroll, note`. Ep1 additionally has `tears` and `last`.

| Key | Type / example | Meaning (reader) |
|---|---|---|
| `ep` | 2 | episode number |
| `version` | `"v11"` | token selecting `audio\epNN_{pl,en}_<version>_manifest.json`/`_48k.wav` and `work\video\epNN_{lang}_<version>_ditto_C.mp4`. Bump it when audio is re-concatenated under a new name |
| `O` | 45.0 | master time (s) at which speech starts = opener length + 1 s black + 1 s portrait hold. `mk_config_ep.py` sets `O = Ep1_config.O + 2.0` |
| `opener_len` | 43.0 | opener duration; if `O > opener_len` the compositor inserts `lead_black` (default 1.0) black then holds the portrait until `O` (`build_episode.py` lines 14-16) |
| `opener`, `opener_audio`, `opener_en`, `opener_pl` | path under project (`Episodes/02-.../clips/ep02_opener_en.mp4`) | `opener_<lang>` wins over `opener` (`C.get('opener_'+L, C['opener'])`) |
| `outdir` | `Episodes/02-Winter-Quarters/work/compose` | compositor output folder (overridable by env `OUTD_OVERRIDE`) |
| `pages` | path to `pages_pl.json` | half-page flip schedule, see section 11 |
| `notebook` | `Archival-Images/nb1` | folder with `nb1-photos.csv` and `_work\sNNN.jpg` page images |
| `zoom` | `{"cameo": 1.4, "tight": 1.9}` | avatar zoom levels |
| `anchors` | `[[0,0],[2,1],[7,4],...]` | list of `[en_chunk_index, pl_chunk_index]` pairs that are the same moment in both languages. Indices are positions in the manifest (not ids). First pair `[0,0]`; the compositor appends `[len(EN), len(PL)]`. EN time <-> PL time interpolation, page flips for EN, and text-position scroll all use them (`lidx`, `td_for_seg`). `mk_config_ep.py` builds them by matching the first date sentence of each entry by (month, day) |
| `pauses` | `[]` or `[{"en":31,"pl":23,"len":4.0,"kind":"beat"},{...,"kind":"chapter","split":{"en":2.6,"pl":1.8}}]` | extra silent holds inserted after chunk `<lang>`; `len` seconds; `kind` `beat` or `chapter`; optional `split` = seconds into the chunk where the hold goes (else chunk end + 0.2 s). Empty in Ep2/Ep3 |
| `images` | `{"ph1": {"file": "Episodes/.../images/notebook/s015_R_i1.jpg", "crop": null, "en": "Photograph pasted into Stefan's notebook", "pl": "Fotografia wklejona do zeszytu Stefana", "rotate": 0}}` | photo cards: file (project-relative), optional crop box, bilingual caption, rotation |
| `events` | `[{"key":"ph4","en":[14,14],"pl":[10,10]}, ...]` | when a card is shown: inclusive chunk index range per language; optional `pause` (index into `pauses`) ends the card with that pause. Card shown from start of first chunk to end of last chunk + 0.2 s |
| `closeups` | `[{"en":[39,41],"pl":[31,32]}]` | closeup zoom ranges; empty in Ep2/3 |
| `title_lines` | `{"en":[["Stefan's Diary",30,[240,228,200]],...],"pl":[...]}` | lower-third lines: text, font size, RGB |
| `title_box` | `[660,590,1250,700]` | lower-third box |
| `credit_lines` | list of `[text, size, [r,g,b]]` | credits |
| `music` | `{"xf":3.0,"tracks":{"f55":"music/beds/...mp3",...},"cues":[{"en":[0,128],"tracks":["f55","g37","e9","n552","n482"],"fade_in":4.0,"fade_out":4.0}]}` | bed tracks (paths relative to assets root) and cues over EN chunk ranges; `xf` default crossfade |
| `scroll` | `"chars"` | text-position page scroll: scroll follows how much of the page text (PL original characters from `Episode-NN_PL_chunks.json`) has been spoken, not elapsed time. Absent = time scroll (Ep1, Ep3) |
| `last` | `{"en":107,"pl":86}` (Ep1) | index of the last chunk (cut point); default last manifest entry |
| `tears` | `{"pause":1,"key":"iwm","closeup":0}` (Ep1 only) | special IWM card during a pause |
| `note` | str | change log, appended by hand/scripts |

Real values: Ep1 v8 O 71.12; Ep2 v11 O 45.0 opener_len 43.0 40 anchors scroll chars; Ep3 v1 O 73.12 opener_len 71.12 47 anchors, no events/pauses/closeups yet (verified).
Gotchas
- Encoding issue when reading: PowerShell 5.1 `Get-Content` without `-Encoding UTF8` shows `Å‚`/`Â·` for Polish text and `·` (verified); the file itself is fine UTF-8.
- `anchors`, `events`, `pauses`, `closeups` index CHUNK POSITIONS, so every merge/split/add shifts them. `remap_config_ep2.py` shows the pattern (a function `f(e)` that drops merged positions).
- Keep `title_lines` dates in step with the partition (`remap_config_ep2.py` rewrote 27 -> 29 Jan).
- Backups: `Episode-02_config.pre-v10.json`, `.pre-v11.json`, `.pre-batch-2026-12-06.json`, `work\config-backups\`.
- `mk_config_ep.py` docstring still says "writes episodes/NN.json" and "episodes/NN.photos.json": CONFLICT; the code writes `epaths.config(EP)` and reads `epaths.photos(EP)`. Its usage line is `mk_config_ep.py EP EN_VER PL_VER [daterange "en|pl"]`.

## 11. `work\compose\pages_pl.json` (journal half-page schedule)

Writer: `tools\mk_pages_ep.py EP PLVER FIRST LAST [--ink-end X]` (draft, backs up the old file as `.bak`); then `remap_pages_ep2.py` (v7->v9) and `_home\remap_pages_v10.py`, `remap_pages_v11.py`. Reader: `build_episode.py`. JSON array, one object per half page, in order:
```json
[{"pos": 13, "half": "R", "a": 64, "b": 78, "t": 0.0},
 {"pos": 14, "half": "L", "a": 78, "b": 92, "t": 121.23},
 {"pos": 20, "half": "L", "a": 228, "b": 240, "t": 1264.2, "ink_end": 0.36}]
```
| Field | Meaning |
|---|---|
| `pos` | notebook sheet position (matches `nb1-page-map.csv` `position`) |
| `half` | `L` or `R` |
| `t` | START TIME in SECONDS OF THE PL AUDIO (manifest time, not video time) at which this half page appears. First page `t` is ignored (`ptimes[0]=O`; the loop uses `SEGS[1:]`) |
| `a`, `b` | per `mk_pages_ep.py`: first chunk index of this page and of the next (`b` = next `a`, last `b = len(manifest)`). The compositor does NOT read `a`/`b` (grep of `build_episode.py` shows only `pos`, `half`, `t`, `ink_end` used; other consumers UNVERIFIED). In Ep2 they are stale (first page `a=64` although it starts at chunk 0; last `b=240` while the PL job has 107 chunks). Ep3 values are consistent (0..117) |
| `ink_end` | optional, last page only: fraction (0-1) of the page where narrated text ends; frame content is scaled by it (`fr*=SEGS[i].get("ink_end",1.0)`) |

EN flips are derived from the PL times: for English `td_for_seg(t_pl)` (`build_episode.py`) converts a PL time to a position in cumulative PL character count, maps it through the config `anchors` (PL chunk boundary -> EN chunk boundary, cumulative EN characters) and finds the EN audio time at that character position; then `tm()` adds `O` and any pauses. So only the PL file exists; any change to EN audio changes the flips automatically, any change to PL audio requires a remap.

How `mk_pages_ep.py` matches: the page map rows between FIRST and LAST (e.g. `19R 24R`) are walked in order; a page starts at the first chunk (search only forward) whose text contains the first 3 non-date words of that page's `first_words`; fall back to the whole phrase, then to 2 words; otherwise an `INTERPOLATED` page is placed by character share and reported for checking. `FIRST` and `LAST` are `<position><L|R>` like `19R`.

Remap pattern (`remap_pages_v10.py`/`v11.py`): old and new manifests must have identical chunk ids (assert in v10/v11; v9 script tolerates missing ids); each `t` is converted to the new manifest by locating the old chunk and re-applying the offset inside it, then two hand rules are re-forced (18L at start of `e02pl071`, 20L at the middle of `e02pl105`). Both are Ep2-specific.

## 12. `Episode-NN_photos.json` (photo cue list)

Only Ep2 has one (verified by listing). Writer: by hand (moved by `restructure_2026-12-05.py` from `episodes\NN.photos.json`). Reader: `mk_config_ep.py` (builds `images` and `events`), `mk_prereqs.py` (flips item `photos` to done). Array of `{"id","crop","en":[a,b],"pl":[a,b]}`:
```json
{"id":"ph4","crop":"Archival-Images/nb1/crops/s018_L_i1.jpg","en":[93,93],"pl":[74,74]}
```
`crop` is a project-relative path; `en`/`pl` are chunk index ranges. Caution: it is an INPUT TO THE INITIAL CONFIG only. In Ep2 it is stale compared with the real cues (photos.json `ph4` en `[93,93]`; `Episode-02_config.json` `events` has `ph4` at en `[87,89]`, `[14,14]`, `[19,19]`). The config is authoritative.

## 13. `Rights-Register.md` (project root)

Free-form Markdown ledger of items used without a cleared licence (heading `# Rights register - items used without a cleared licence`, `## Open items`, `### Ep2 intro (added 2026-12-03)` with Audio/Image/Local files/Decision bullets, then `## Other candidates ...`). Written by hand. No script reads it (grep of `tools\` found no reference; `check_episode.py` package stage checks `Archival-Images\credits.csv` and `music\licenses.csv` instead). The `rights` prereq item is manual. Purpose stated in the file: if a rights holder contacts the channel, comply (remove/replace, re-render). Rule: add an entry for every intro/outro clip, image or clipping used without a cleared licence, with source URL, what was used, and Jim's decision with date.

## 14. Other generated files you will meet
- `Episode-NN_media-cues.json` (Ep2, Ep3): list of `{chunk_id, also_chunks, cue, type, have, candidate_url, licence, risk, priority}`; written by the media-research step, not by the tools documented here. UNVERIFIED writer.
- `Episode-NN_retro.md`: retrospective, seeded by hand.
- `prep-PL-flags.md` (per episode) is a split-out copy of the master `Episodes\_series\prep-PL-flags-ep2-4.md` (flags start with `- `, answers on a new line starting `A:`; `seed_flags_ep.py` and `preflight_episode.py` read the MASTER).
- ID files for the voice scripts (`D:\Claude\_home\ids_*.json`, `leadfix_ids_*.json`, `lead_targets.json`): JSON array of chunk ids (or a dict for `lead_targets.json`, keys like `"2pl"`). `ids_none.json` is `[]` and means "no strict-check ids" (relaxed gate only).
