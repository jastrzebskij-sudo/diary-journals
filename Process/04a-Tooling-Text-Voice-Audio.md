# 04a - Tooling reference: text, voice, audio, ASR, flow files

Scope: every script from scan/transcript through text preparation, job generation, TTS, verification, trimming, concatenation, ASR and flow-file generation. Video (Ditto, compositor) is out of scope except where a script touches it. All statements were taken from the source (read in full unless a line says otherwise) and, where possible, from real output files. Nothing was run (Ep2 Ditto and Ep3 TTS were using the GPU when this was written). Data layouts are in `03-Data-Formats.md`.

"UNVERIFIED:" = could not confirm, with what I checked. "CONFLICT" = an older doc or a script's own docstring disagrees with the code; code wins.

## 0. Environment, interpreters, env vars

| Item | Value | Used by |
|---|---|---|
| General Python ("ditto") | `D:\AI\envs\ditto\Scripts\python.exe` | `mk_jobs_ep`, `mk_prereqs`, `mk_flow_*`, `add_source_col`, `seed_flags_ep`, `clear_flow_notes`, `mk_config_ep`, `mk_pages_ep`, `fixok_*`, `*_patch.py`, `apply_batch*`, `remap_*` |
| Whisper/concat/verify Python ("score") | `D:\AI\envs\score\Scripts\python.exe` (torch, torchaudio, whisper, soundfile) | `check_jobs2` (through `drive2`), `verify_loop`, `trim_edges`, `concat_paced`, `asr_chunks_ep`, `verify_full_asr`, `cut_yes` |
| TTS Python ("voxcpm") | `D:\AI\envs\voxcpm\Scripts\python.exe` | `tts_jobs2` only (model `openbmb/VoxCPM2`) |
| `PYTHONUTF8=1` | set in every ps1 chain | required so Python prints/reads Polish text on Windows consoles and redirected logs |
| `HOME=D:\Claude\_home` | set in every ps1 chain | REQUIRED by scripts that build paths as `HOME + "/mnt/Projects--Diary"`: `mk_flow_ep`, `mk_flow_text_ep`, `mk_config_ep`, `preflight_episode`, `mk_storyboards`, `check_episode`, `build_episode` (`_home\mnt\*` are directory junctions to `D:\Claude\Projects\Diary` and `D:\Claude\Assets\Diary`). NOT needed by scripts that use `epaths` on Windows (`D:/Claude/...` hard-coded branch): `mk_prereqs`, `add_source_col`, `seed_flags_ep`, `asr_chunks_ep`, `concat_paced`, `mk_jobs_ep` (has its own `os.name=="nt"` branch) |
| `DJV_FONT=D:\Claude\Assets\Diary\lab\fonts\DejaVuSerif.ttf` | set in every chain | needed only because `mk_flow_ep.py` execs the compositor `build_episode.py` (font load). Not needed by text/voice scripts |
| `ANCHORS="id=startSeconds;id=startSeconds"` | optional | `concat_paced.py`: pin a chunk to an old start time so later (already lip-synced) audio does not move. Every chain does `Remove-Item Env:\ANCHORS` before concat to make sure a stale value is not inherited |
| `I_GAP=<seconds>` | optional, default 0 | `concat_paced.py`: extra pause after the English pronoun "I" (off by default) |
| `EN_PLAIN_SURNAMES` | default `1` | `lab\en_text.py`: people names keep real Polish spelling in EN text, places keep lexicon respelling. `0` respells everyone |
| `JOB=<jobfile>` | required | `drive2.py` only |
| `P11` | default `..` | `apply_batch_ep2.py` (Ep2-only pause marker) |
| `LANGS="en pl"` | optional | `check_episode.py` composite stage |
| `OUTD_OVERRIDE` | optional | `build_episode.py` |

Standard ps1 preamble (copied from `_home\run_ep3_voice.ps1`):
```powershell
$env:PYTHONUTF8='1'; $env:HOME='D:\Claude\_home'; $env:DJV_FONT='D:\Claude\Assets\Diary\lab\fonts\DejaVuSerif.ttf'
$s='D:\AI\envs\score\Scripts\python.exe'; $dp='D:\AI\envs\ditto\Scripts\python.exe'; $v='D:\AI\envs\voxcpm\Scripts\python.exe'
$lab='D:\Claude\Assets\Diary\lab'; $tools='D:\Claude\Projects\Diary\tools'; $H='D:\Claude\_home'
```
Log pattern: `& $python -u script args *> "$H\name.log"` (UTF-16LE output, see section 5) and a `function lg($m){ "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append "$H\x.log" }` progress line.

GPU rule: Whisper medium (about 5 GB) and VoxCPM2 both need the GPU; `run_ep3_voice.ps1` waits for `en10.log` to contain `voice finished` before starting because "GPU is full". Do not start any script in sections 2-3 while Ditto is rendering.

## 1. Text preparation (scan transcript to spoken-text job)

### 1.1 Upstream (scan, transcript, partition) - summary only
- Scan labels `S-N` (`Images\S-N.jpg`), page text `Text\EN\S-N.txt` / `Text\PL\S-N.txt`, whole-diary scripts `Diary-EN.txt`, `Diary-PL.txt`, `Diary-PL-flowed.txt` in the project root. Tools `a_*.py` (manifest, prep images, transcribe prompt, viewer, compare, glossary seed) and `b_*.py` (archival image search/fetch/credits) belong to the transcription and archival workstreams; not documented here. UNVERIFIED: I did not read `a_*.py`/`b_*.py`.
- Episode scope: `Episodes\_series\partition.json` (03 doc section 2).

### 1.2 Historical one-shot scripts (do NOT re-run)
| Script | What it did | Why not to run it again |
|---|---|---|
| `tools\mk_partition.py` | first repartition (2026-11-30) | reads `/tmp/partition.json` with key `eps` and builds `HOME/mnt/...` paths: Linux-era; fails on Windows. Its docstring usage is `mk_partition.py [--apply]` |
| `tools\mk_partition2.py [--apply]` | 2026-12-02 page-aligned repartition. Reads old per-episode scripts from `Episodes\_backup-2026-11-30-pre-repartition`, `_series\partition-v2-proposal.json` (fields `_snip`, `_page`); cuts EN/PL/PL-reflowed scripts at dated entries; writes `/tmp/cuts.json` | `--apply` MOVES every `NN-*` episode folder except `01-*` into `_backup-2026-12-02-pre-page-aligned`, rewrites `script-*.txt`, `prep-PL-replacements.tsv`, copies archival assets and overwrites `partition.json`. Its own docstring says `mk_partition.py` (CONFLICT, name only). It would destroy current production folders |
| `tools\restructure_2026-12-05.py [--go]` | moved files to the `Episode-NN_*` layout (dry run unless `--go`; e.g. `episodes\NN.photos.json` -> `Episode-NN_photos.json`) | one-time; UNVERIFIED beyond its first lines |
| `tools\remap_config_ep2.py`, `config_v10_ep2.py`, `remap_pages_ep2.py`, `_home\remap_pages_v10.py`, `remap_pages_v11.py` | Ep2-specific remaps (section 4.4) | hard-coded ids/positions; use as templates only |

### 1.3 `lab\mk_jobs_ep.py EP [--force] [--captions skip]` - job builder
Purpose: from `EPDIR\text\script-EN.txt` and `script-PL-tts-reflowed.txt` (fallback `script-PL.txt`) produce the spoken-text job files `audio\jobs\epNN_{en,pl}2.json` and create the wav folders `audio\epNN_{en,pl}2\`. No TTS.
Run (Windows, ditto python; `lab\en_text.py` and `pl_text.py` hard-code `D:\` paths):
```powershell
$env:PYTHONUTF8='1'; D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Assets\Diary\lab\mk_jobs_ep.py 4 > D:\Claude\Projects\Diary\Episodes\04-The-Storm-Breaks\audio\jobs\ep04_build_report.json
```
(Redirecting stdout with `>` in PowerShell 5.1 writes UTF-16: use `| Out-File -Encoding utf8` or capture inside Python. The existing `ep02_build_report.json` is the printed JSON; UNVERIFIED how it was saved.)
Inputs: scripts above; `text\prep-PL-replacements.tsv` (PL only); `lab\lexicon_names.json` (388 entries: `tts` respelling, `how`, optional `kind: place`, `page`); env `EN_PLAIN_SURNAMES`.
Output: job files (written only if absent or `--force`), a JSON report on stdout (`written:false, note:"exists; use --force"` if skipped). `--force` overwrites without a backup and drops all statuses/seeds.
Processing rules (all in the file):
1. Paragraphs = blank-line separated; `/signed/` and `/podpis/` markers removed; digit-only paragraphs of at most 3 digits are page numbers and skipped (`pagenums` in the report).
2. A leading paragraph starting with a lower-case letter is the tail of the previous episode and is dropped (unless it looks like a date) (`dropped_fragment`).
3. Photo captions: CONFLICT: the docstring says captions are skipped unless `--captions speak`, but the code has `SPEAK_CAP = "skip" not in sys.argv` (comment "Jim 2026-12-02: captions are voiced + subtitled by default"). Use `--captions skip` to omit them.
4. Date-only lines are prepended to the next paragraph; a date with nothing under it becomes "<date>. No entry." / "<date>. Brak wpisu." (`no_entry` count). A date split across a page break can be misread as empty (the `e02pl017` case; Ep2 `seed_flags_ep` lint now flags "Brak wpisu").
5. PL: `prep-PL-replacements.tsv` first, then `pl_dates()` (`30 I 40 Wtorek` -> genitive date words with year ordinal), `pl_sup_times()` (superscript minutes, `7³⁰` -> "siódmej trzydzieści"; `godz.` + ordinal -> "godzinie"), then `pl_text.normalize()` (abbreviation expansion with case rules table) and `add_date_stop()` (full stop after a leading entry date).
6. EN: barrack labels `H65` -> "H sixty-five"; pronoun I -> `Eye`/`eye` (`_eye`, because the Polish reference voice reads English I as "ee"); `en_text.normalize(p, hymn="resp", paren=True, gloss=not seen)`; `add_date_stop`.
7. Chunking: EN at sentence boundaries up to 200 characters; PL up to 300, splitting only after a word of at least 4 letters followed by `.?!` and a capital (guards abbreviations).
8. Item fields: see 03 doc section 6. Seeds: PL `8000+100000*(EP-1)+n`, EN `7000+100000*(EP-1)+n`. `lead`/`_lead0` = `Yes.` (EN) / `Tak.` (PL). `exp = [first token]`.
Gotchas: any digit left in a chunk is listed in `digits_left` and must be fixed in the script or the tsv (`check_episode.py` fails on digits). Report `pl_replacements.unmatched` tells which tsv rows did not match (typically spacing differences).
Idempotency: deterministic for the same inputs; side-effect-free unless writing.

### 1.4 `tools\c_tts_prep_en.py SRC OUT [--from TXT] [--to TXT] [--names FILE] [--auto-names]`
Ep1-era (XTTS) English prep: join wrapped lines, abbreviations, dates/years/times/ordinals/cardinals in words, Polish names from `c_tts_names_en.txt`; writes `OUT`, `OUT.manifest.txt`, `OUT.names.txt`; exit code 2 if digits remain. Not part of the current Ep2+ pipeline: `mk_jobs_ep.py` does not call it (callers found by grep: `c_prep_ep_pages.py`, `c_brokkr_episode_render.py`, which are Ep1 brokkr-era scripts, not examined). Never modifies SRC. Python: any (stdlib only).

### 1.5 Batch edit appliers (Ep2 review rounds)
These are written per review round, with the edits hard-coded as dictionaries. They are templates for later episodes, not generic tools. All are dry-run by default; `--go` writes. Run with the ditto python.
| Script | Round | Edits | Side effects with `--go` |
|---|---|---|---|
| `tools\apply_batch_ep2.py [--go]` | 2026-12-06 | `PL_FULL` (replace whole chunk text), `PL_FIND` (assert-and-replace substrings), `PL_REDO_ONLY`, `EN_FIND`, `EN_MERGE` (merge chunk B into A and drop B), `EN_REDO_ONLY`, plus append the new tail chunks `e02pl104..106` and `e02en128..131` taken from a fresh `mk_jobs_ep` run in `_home\fresh_jobs` | for each redo item: delete wav, pop `status/why/heard/heard_full/note`, `seed += 31` (new tail chunks keep their seed); copies job to `*.pre-batch-2026-12-06.bak`; writes `text\spoken-overrides-batch-2026-12-06.json`. Does NOT pop `_vok`/`_trim` (harmless: both are keyed to text+seed) |
| `tools\apply_batch2_pl.py [--go]` | 2026-12-07 PL | regex `add_stops` (full stop after every leading entry date) + `EXPLICIT` texts + `REDO_ONLY` | redo: delete wav, pop `status/why/heard/heard_full/note/_vok`, `seed += 37`; backup `*.pre-batch2-2026-12-07.bak`; log `text\spoken-overrides-batch2-PL-2026-12-07.json`; writes id list `_home\ids_pl2.json` |
| `tools\apply_batch2_en.py [--go]` | 2026-12-07 EN | same for English (also drops the dash after dates and capitalises the next word) | also deletes `<wav>.pretrim`; pops `_trim` as well; log `...batch2-EN-...json`; `_home\ids_en2.json` |
Mechanics that matter: (1) `ids` are never renumbered. (2) `tts_jobs2.py` only generates an item when `status != "ok"` AND the wav does not exist, so editing a text without deleting the wav produces no new audio (and `check_jobs2` would re-check the old wav): the appliers delete the wav only under `--go`. (3) The produced `ids_*.json` is the list to feed to `verify_loop.py` and `trim_edges.py` as the "strict" id list. (4) `exp` is recomputed with the same `ftok()` as `mk_jobs_ep.py` (the appliers exec the top half of `mk_jobs_ep.py` up to `def build(L):`).
Single-fix patchers in `_home` (all hard-coded, edit job in place, write via `write_bytes`/`json.dump`): `wd_patch.py` (Ep3 weekday fix: replace one word, set `status="todo"`, delete wav), `pat_patch.py`, `fix024_patch.py`; chains `run_ep3_pat.ps1`, `run_ep3_wd.ps1`, `run_fix024.ps1`. Pattern: copy job to `.pre-X.bak` -> patch -> `tts_jobs2` -> `verify_loop` (relaxed) -> `fixok_ep` -> `concat_paced` -> `asr_chunks_ep`.

## 2. Flow-file, flag and prerequisite tools

All write Markdown/JSON in `EPDIR`. See 03 doc sections 3, 4, 9 for formats.

| Script | Invocation | Env | Reads | Writes / side effects | Idempotent / failure |
|---|---|---|---|---|---|
| `tools\mk_prereqs.py` | `python mk_prereqs.py [EP ...]` or `python mk_prereqs.py set EP ITEM done\|open\|na [note...]` | none | `Prereq-Template.json`, `partition.json`, `script-EN.txt`, flow files, `Newsreel-Candidates.md`, existing prereqs | `Episode-NN_prereqs.json`, the PREREQS block + Scope line in `Episode-NN_storyboard.md`, `_series\00-Series-Overview.md` (always rewritten, even for `set`). Prints one line per episode `Ep 3 blocked openQ= 2 C=11 blockers(voice)=flags,text_gate,respell` | idempotent. Overview rewrite needs the old overview file (reads `## Research files keyed...` tail) |
| `tools\preflight_episode.py N` | `python preflight_episode.py 3` | HOME | partition, `text\*` (blocker if `script-EN/PL/PL-tts-reflowed` missing; warn if tsv missing), master flags bullets lacking `A:` (BLOCKER each), `jobs\epNN_build_report.json` (digits_left = blocker; unmatched replacements = warn), config, storyboard, previous FINAL | prints `OK/WARN/BLOCKER` and `READY|NOT READY`; exit 1 on blockers. Read-only | CONFLICT: looks for `jobs\epNN_build_report.json` but Ep3 stores `text\mkjobs-report.json` -> false "jobs not generated yet" warning. Also warns "no flag review exists yet for Ep>=6". Messages still say `episodes/NN.json` |
| `tools\mk_flow_text_ep.py EP` | `python mk_flow_text_ep.py 4` | HOME, PYTHONUTF8 | `audio\jobs\epNN_{en,pl}2.json`, `text\script-*.txt` (via exec of the first half of `mk_flow_ep.py`) | `Episode-NN_{PL,EN}_flow.md` (text-only draft; `.bak` of old file; carries JIM/CLAUDE by id) then runs `add_source_col.py` | rerun-safe; Start/On screen/QA blank |
| `tools\mk_flow_ep.py EP` | `python mk_flow_ep.py 2` | HOME, PYTHONUTF8, DJV_FONT | per language: job, `ep02_{L}_<ver>_manifest.json` (ver = config `version`), `script-XX.txt`, optional `ep02_{L}_asr.json`; execs `build_episode.py EP L none` for the screen timeline | `Episode-NN_{PL,EN}_flow.md`, `Episode-NN_{PL,EN}_chunks.json`, `.bak` of the old flow, then `add_source_col.py`. Prints `pl rows 109 chunks 107 align ratio 0.838 -> path` | notes carried by id; chunks removed from the job lose their note. Fails (KeyError/FileNotFound) if the manifest for the configured version is missing. Needs cv2, PIL (ditto env has them) |
| `tools\add_source_col.py` | `python add_source_col.py [EP ...]` (default 2-19) | none | flow files, `partition.json`, `Images\*.jpg` names, `Archival-Images\nb1\nb1-page-map.csv` | rewrites flow files (adds/refreshes Source). Prints `Ep2 PL: 109 rows, page-map match (13 pages), pages 2-3..2-15` or `estimate` | idempotent; per-episode errors print `EpN: FAILED ...` and continue |
| `tools\add_clip_links.py EP LANG` | | | flow file, job `out` | inserts a Clip column after Start (legacy: `mk_flow_*` now write Clip). UNVERIFIED beyond docstring (not read in full) | idempotent per docstring |
| `tools\seed_flags_ep.py EP` | `python seed_flags_ep.py 4` | none | both flow files (must already have Source column, since it addresses cells from the right), `_series\prep-PL-flags-ep2-4.md` | rewrites both flow files: replaces `[auto]` texts in CLAUDE cells. Prints `Ep4: PL Q=7 C=5 | EN Q=.. C=.. | master flags unplaced=N` | idempotent for `[auto]` text; run after text flow generation and again after every text change |
| `tools\clear_flow_notes.py` | `python clear_flow_notes.py FILE.md [FILE2.md]` | none | flow file | backup `<name>.with-notes-<date>.md` (if absent) then blanks JIM+CLAUDE of `e02`/`e03`/fixed rows only | destructive; only after a successful regeneration; useless for Ep4+ (hard-coded ids) |
| `tools\fill_storyboard_times.py EP`, `mk_desc_ep.py 2` | | | subtitle files in `FINAL` | storyboard times / `description-*.txt`. Out of scope; headers say they target `Storyboards/Episode-NN.md` (old path) and "Episode 2 only for now". UNVERIFIED beyond headers |

Home-made helpers for flow files (`_home`): `ep2_markup.py` (marks rows changed since a given job backup with `✎ v10 ...` in the CLAUDE cell; idempotent via prefix regex; preserves CRLF if present), `flag_move.py`, `flag_audit.py` (prints every `C:`/`Q:` cell with column index and checks quoted strings exist in the row; Ep3 hard-coded), `show_jim.py`, `list_q.py` (not read). Pattern for any flow-file hand edit: read bytes, remember CRLF, split on `\n`, `re.split(r"(?<!\\)\|", line)`, modify, join, write back with the same newline.

### 2.1 Order of operations for a new episode (derived from the scripts and the Ep2/Ep3 chains)
1. `mk_jobs_ep.py N` -> check report (`digits_left`, `unmatched`, `no_entry`).
2. `mk_flow_text_ep.py N` -> `seed_flags_ep.py N` -> `mk_prereqs.py N` (opens Gate 1: Jim answers `Q:` in JIM cells).
3. Apply Jim's text answers (new tsv rows or an `apply_batch*`-style script), regenerate (`mk_jobs_ep.py N --force` only before any audio exists), re-run steps 2.
4. `mk_prereqs.py set N text_gate done "..."`, `... respell done`; `preflight_episode.py N`.
5. Voice (section 3) -> `concat_paced.py` -> `asr_chunks_ep.py N`.
6. `mk_flow_ep.py N` (needs `mk_config_ep.py` output for the version; see 4.1) -> Gate 2 audio review; snapshot before each regeneration.

## 3. Voice scripts (TTS, verification, trimming, concat, ASR)

### 3.1 `lab\tts_jobs2.py JOBFILE` (voxcpm python)
```powershell
& D:\AI\envs\voxcpm\Scripts\python.exe -u D:\Claude\Assets\Diary\lab\tts_jobs2.py D:\...\audio\jobs\ep03_pl2.json
```
Todo = items with `status != "ok"` AND `out` file missing. Prints `STEP todo N`, `PROGRESS k / N` every 10, `DONE gen N`; exits silently if nothing to do. Loads `VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False[, optimize=False])`. For each item: `torch.manual_seed(seed)` (CPU and CUDA), text = `lead + " " + text` where `lead = it.get("lead") or it.get("_lead0")` (guard at `tts_jobs2.py:13`; `_lead0=None/absent` means deliberately none), `model.generate(text, cfg_value=2.0, inference_timesteps=10, prompt_wav_path=ref, prompt_text=reft, reference_wav_path=ref)` with `ref = lab\refs\ref_pl.wav` and `reft = lab\refs\ref_pl_spelled.txt` for BOTH languages (code has no per-language reference), writes float32 wav at the model sample rate (output verified 48 kHz mono PCM16). Does not touch the job file. Re-running is safe (existing wavs are skipped). Failure modes: CUDA OOM when Ditto/Whisper share the GPU; model download needs network on first use.

### 3.2 `lab\check_jobs2.py JOBFILE` (score python) - the relaxed gate
For every item that is not `ok` and has a wav: Whisper `medium` on `cuda`, `language=it["lang"]`, `word_timestamps=True`, `condition_on_previous_text=False`; audio resampled to 16 kHz.
1. Lead-in: `lead = it.get("lead") or it.get("_lead0")` (`check_jobs2.py:26`). If at least 2 words were heard and the first word matches the lead on its first 3 folded letters, cut the wav at the midpoint between the end of word 0 and the start of word 1 (the wav is OVERWRITTEN IN PLACE, no backup), set `it["lead"] = None`, shift word times. Otherwise `why += "lead word not found"` and no further tests.
2. If no speech: `no speech`. Otherwise: `late start X.Xs` if the first word starts after 0.8 s; `first word <w>` if it does not match any `exp` token (match = same first 3 letters, prefix, or `g2` two-word concatenation prefix; digits accepted when the expected word is a number word; EN `eye` is matched as `i`); `tail X.Xs` if more than 1.5 s of silence follows the last word; `omitted: ...` if `omissions()` finds a run of 3 or more consecutive non-number words of the text missing from the transcript (number words are excluded because Whisper writes digits).
3. `status = "ok"` if `why` is empty else `"fail"`; stores `why` (list), `heard` (first 90 chars of the PRE-cut transcript), `heard_full`. The job file is rewritten after every item.
Prints `CHECK ok N fail M`. Failure mode: if a previous run cut the lead and then crashed before saving, a re-check finds no lead word and fails the item (inferred from the code, not observed).

### 3.3 `lab\drive2.py` (original loop; replaced for review batches by `verify_loop.py`)
Env `JOB=<jobfile>`; run with the score python (it uses `sys.executable` for `check_jobs2.py` and the hard-coded voxcpm python for TTS). Up to 5 rounds of: `tts_jobs2` -> `check_jobs2` -> for every non-ok item: delete wav, `seed += 101`, pop `status`, re-arm `lead` from `_lead0`. Round 5 (`rnd==4`) breaks before deleting, so the last failed take stays on disk with `status "fail"` and is listed `FAIL <id> <why>`; `fixok_*` then accepts it. Output: `ROUND k ok N fail M`, `FAIL ...`, `DONE`.

### 3.4 `tools\verify_loop.py JOBFILE LANG IDSFILE` (score python) - strict vs relaxed
```powershell
& $s -u "$tools\verify_loop.py" $jf pl "$H\ids_pl2.json"    *> "$H\vl_pl_strict.log"   # strict on listed ids
& $s -u "$tools\verify_loop.py" $jf pl "$H\ids_none.json"    *> "$H\vl_pl_relaxed.log"  # IDSFILE = [] -> relaxed only
```
`IDSFILE` is a JSON list of chunk ids (or a `spoken-overrides*.json` dict, whose keys are used). It does everything `drive2.py` does, in the same 5-round loop (subprocess TTS with the voxcpm python, subprocess `check_jobs2.py`), plus, for ids in IDSFILE only, a full-text STRICT comparison of the accepted wav:
- Round structure (`verify_loop.py:58`): each round runs TTS for missing wavs, then `check_jobs2`; every item with `status != ok` gets wav removed, `seed += 101`, `status` popped (`redo`). Items that pass the gate and are in IDSFILE and have no matching `_vok` are transcribed in full (Whisper medium, no word timestamps), compared with `check(text, heard)`.
- `check()`: drop digits, number words (`NUMPL`/`NUMEN` regexes, EN includes `am pm a p m`), hyphen respelling parts (e.g. `Kway-kee-dahn`); `eye` -> `i`; snap heard words with similarity >= 0.72 onto spoken words; `difflib` opcodes; error count `n` = sum over differing blocks of max(1, spoken run, heard run). FAIL if `n > 2` (`verify_loop.py:69`) or the first word is wrong (spoken starts with `Eye`: heard first word must be in `{i, eye, aye, ai, ay}`; otherwise first-word similarity < 0.6 and more than 3 words). On fail: record in `unresolved`, remove wav, `seed += 101`, pop status. On pass: `_vok = md5(text)+seed`, drop from `unresolved`, store `heard_full` (of the cut wav).
- Relaxed = IDSFILE empty (`ids_none.json`): only the `check_jobs2` gate (lead found, late start, first word, tail, omissions).
- After the 5th round, items still failing have their wav deleted; they are printed `UNRESOLVED <id> (round, n, first_bad, diffs, heard)`. CONFLICT: the docstring says "After 5 rounds the best effort is accepted"; the code actually leaves those chunks WITHOUT a wav (no status). The calling chain must run `tts_jobs2.py` once more (generates one last take with the bumped seed) and then `fixok_ep.py` (accepts it) - exactly what `run_leadfix.ps1` and `run_en_v10.ps1` do. Without that, `concat_paced.py` silently skips the chunk.
- Cannot catch: short glitches that Whisper normalises away (stray "kropka", pops) - needs a listen (docstring).
Runtime: one Whisper load per process; each round reloads nothing but spawns two subprocesses (model loads each time); allow minutes per round.

### 3.5 Accepting leftovers (`_home\fixok*.py`)
All set `status="ok"` and `why="manual-accept after retries: LISTEN"` (a STRING) for non-ok items that have a wav.
| Script | Invocation | Scope |
|---|---|---|
| `fixok_ep.py EP L` | `python fixok_ep.py 3 pl` | any episode; finds `Episodes\EP-*\audio\jobs\epNN_L2.json`; prints `accepted by hand: [...] | MISSING wav: [...] | ok N / M` |
| `fixok_any.py L` | `python fixok_any.py en` | Ep2 only, same logic |
| `fixok.py` | none | historical: hard-coded Ep2 ids (`e02pl078`; `e02en067/093/128`), why `manual-accept after 10 rounds: LISTEN` |
Danger: they accept EVERY non-ok item with a wav, including takes that were generated but never checked (their lead-in is still in the wav). Run only after `tts_jobs2` + a completed check pass. Hand-accepted chunks should be listened to: `_home\accept_scan.py` lists manual-accepted PL chunks of Ep2 with their `✎` marks. `_home\cut_yes.py ID...` (Ep2 EN only) re-transcribes with word timestamps and cuts a leading "Yes" from hand-accepted takes (original kept as `<wav>.preyes`; "no leading Yes found, left alone" otherwise).

### 3.6 `tools\trim_edges.py JOBFILE LANG IDSFILE` (score python)
Targets stray sounds at wav edges. Only for ids in IDSFILE, `status == "ok"`, wav present, and `_trim != seed`. Transcribes with word timestamps. Leading: if the first heard word matches the first spoken word (similarity >= 0.7 on folded text) and starts later than 0.45 s, cut to `start - 0.15 s` (max cut 1.5 s). Trailing: if the last heard word matches the last spoken word and more than 0.35 s of audio follows, cut to `end + 0.22 s` with a 60 ms fade (max 1.5 s). Saves `<wav>.pretrim`, writes the wav, sets `_trim = seed`, prints `TRIM <id> lead 0.62s tail 0.40s [first ... last]` and `DONE trimmed N`. Limitation: it can only cut when the first heard word is recognisably the first spoken word, so it cannot remove a stray when the first heard word is a digit-transcribed date word (recorded in `Lessons-Learned.md`; consistent with the folded-string comparison in the code).

### 3.7 `lab\concat_paced.py JOBFILE NAME [U=0.4]` (score python)
```powershell
Remove-Item Env:\ANCHORS -ErrorAction SilentlyContinue
& $s -u "$lab\concat_paced.py" "$ed\audio\jobs\ep03_pl2.json" 'ep03_pl_v1' 0.4 *> "$H\ep3_concat_pl.log"
```
Inputs: items with `status == "ok"` (others silently skipped), their wavs, Whisper word timestamps (cached in `lab\out\wcache`), name clips `lab\out\names\*.wav` (files whose stem does not start with a digit). Output folder = `epaths.audio(NAME)` (episode `audio\`, episode number parsed from `ep0N` in NAME); outputs `NAME_48k.wav`, `NAME_manifest.json`, `mp3\NAME.mp3` (ffmpeg from `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe`, 96 kb/s). Prints `DONE paced ep03_pl_v1 117 chunks 1180.2 s; inserted {'pun': .., 'given': .., 'i': ..}`. Overwrites an existing NAME without backup: use a new NAME for a new version, or copy first.
Per chunk: (1) `trim()` leading/trailing silence (threshold 1.2% of peak, keep 50 ms); (2) unless `composed`: optional name splice (replace a heard name by the recorded clip, loudness-matched, 8 ms fades; logs `SPLICE ok/fallback/MISS`); (3) `plan()` inserts silences INSIDE the chunk at punctuation where Whisper's natural gap is shorter than the target: units by token ending: `,,` = 1.6, `..` = 2.6, `...`/`…` = 2, `.?!` = 2, `, ; : — –` = 1; target = units * U; a gap is added when the measured gap is below target - 0.05; plus a 0.25 s gap between a capitalised non-name word and a following given name (`GIVEN` list); plus `I_GAP` after EN "I" (off by default).
Between chunks: silence `g = max(0.1, u*U - 0.1)` s where `u = 3` if `par` changes (`concat_paced.py:122`) or if a date-start follows a sentence end, or a caption is followed by a date; else `u = 2` if the previous text ends in `.?!…` else `1`. With `U=0.4` that is 1.1 s / 0.7 s / 0.3 s (verified: Ep2 PL `e02pl000` ends 18.61, `e02pl001` starts 19.71). `ANCHORS`: `id=start` makes the gap before that chunk whatever is needed to start at the old time; if that would be under 0.1 s it prints `ANCHOR TOO EARLY` and uses 0.1 s.
Manifest: list of `{id,start,end,text}` (03 doc 7.2). Failure modes: no Whisper cache and GPU busy; `epaths.audio(NAME)` raising for names without `epNN` (then falls back to `lab\out`); a chunk not `ok` is skipped without warning (compare chunk counts with `check_episode.py text`).
Idempotent for unchanged wavs (cached timestamps).

### 3.8 `tools\asr_chunks_ep.py EP` (score python)
```powershell
& $s -u "$tools\asr_chunks_ep.py" 3 *> "$H\ep3_asr.log"
```
For both languages: transcribes every job item's wav (all items, not only ok) with Whisper medium, no word timestamps, writes `audio\epNN_{en,pl}_asr.json` `{id: transcript}`; prints progress every 20 and `DONE en`/`DONE pl`. Fails with an exception if any wav is missing. Overwrites the previous asr file. Run after every concat so `mk_flow_ep.py` shows current QA.
Related: `lab\verify_full_asr.py JOBJSON OUT.json` (recall + missing/inserted runs of 4+ words), `_home\stray_scan.py` (prints, for Ep2/Ep3 PL/EN, the chunks whose first ASR word does not resemble the first spoken word and counts common stray starts: `kropka kara dot period stop kr ...`; reads asr files; hard-coded to Ep2/3).

### 3.9 `lab\check_episode.py EP [stage ...]` (HOME required; ffprobe/ffmpeg on PATH - UNVERIFIED that they are on PATH; the ffmpeg path used elsewhere is the WinGet one)
Stages `text audio ditto composite subs package` (default all); exit code 1 on any FAIL. `text`: jobs exist; job count equals manifest count and ids match (when a manifest for config `version` exists); ids unique and ascending; no empty text; no digits; no chunk over 400 characters. `audio`: manifest monotonic and non-overlapping; wav duration within 1 s of last `end`; chunk length 0.5-40 s. Other stages cover video, loudness (-16 LUFS +/-1, true peak <= -1.0), subtitles, description files. Reads `Episode-NN_config.json` `version`; config must exist.

### 3.10 Other lab scripts you will find (not required for Ep2+; names only)
`gen_*.py`, `build_audition.py`, `tone_*`, `name_*` (name splice demos; the clips used by `concat_paced.splice`), `lead_test.py`, `an_lead.py`, `mk_en2.py`/`mk_pl2.py` (Ep1-specific job builders replaced by `mk_jobs_ep.py`), `tts_jobs.py`/`check_jobs.py`/`drive.py` (older generations; superseded by the `*2.py` versions). UNVERIFIED: not read.

## 4. Config and page tools

### 4.1 `tools\mk_config_ep.py EP EN_VER PL_VER [daterange]`
```powershell
$env:HOME='D:\Claude\_home'; D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\mk_config_ep.py 4 v1 v1 "24 March 1940 - 27 May 1940|24 marca 1940 - 27 maja 1940"
```
Reads manifests `epNN_en_<EN_VER>_manifest.json` and `epNN_pl_<PL_VER>_manifest.json`, Ep1 config (template for `O`, `opener`, `zoom`, `title_box`, music tracks), `partition.json` (titles), optional `Episode-NN_photos.json`. Writes `Episode-NN_config.json` (existing file moved to `.bak`). Anchors = first sentence of every spoken date matched EN<->PL by (month, day) (misses leave gaps; review). `version` is set to `EN_VER` only: both languages must exist under that version token. Pauses, closeups and extra images are left empty. `daterange` is `EN text|PL text`, else `TODO date range` is written into the title line. Note: the argument is spelled `EN_VER PL_VER` but the config stores only one `version`; if they differ, the compositor (which uses a single `VER` for both languages) will not find one of the manifests. UNVERIFIED whether EN and PL versions have ever differed in a config (Ep2 used identical tokens).

### 4.2 `tools\mk_pages_ep.py EP PLVER FIRST LAST [--ink-end X]`
Needs `epNN_pl_<PLVER>_manifest.json` and the page map; writes `work\compose\pages_pl.json` (old moved to `.bak`); prints each page and an `INTERPOLATED ...` line for pages that could not be located by text. Review by hand; fix un-matched pages. See 03 doc section 11.

### 4.3 Version bump checklist (derived from `remap_*`, `config_v10_ep2.py`, `run_v11.ps1`)
After concatenating audio under a new version token: (1) if chunk ids/positions changed, remap config `anchors/events/pauses/closeups`; (2) set config `version`; (3) remap `pages_pl.json` (`t` values) from old to new PL manifest; (4) `asr_chunks_ep.py`; (5) snapshot flow files (`*.annotated-DATE-label.md`), `mk_flow_ep.py EP`, `clear_flow_notes.py` only for Ep2/3 (or blank cells another way); (6) video chain (`ditto_plan2.py EP VER L`, `ditto_run2.py`, `run_ep_video.ps1`; see `run_v11.ps1`). `run_v11.ps1` moves old `seg_*.mp4`, `concat_*.txt`, `ep02_*_candidate.mp4` into `work\compose\_v10\` before rebuilding.

### 4.4 Ep2-specific remaps (read for the pattern)
`remap_config_ep2.py [--go]`: `f(e)` maps old EN positions after four merges (21, 53, 85, 96); rewrites the closing anchors, rebuilds `events`, sets `scroll="chars"`, version `v9`, title dates 27 -> 29 Jan; backup `.pre-batch-2026-12-06.json`. `remap_pages_ep2.py`: converts each page `t` from the v7 PL manifest to v9 using chunk id correspondence, forces `18L` to the start of `e02pl071`, appends `20L`. `remap_pages_v10.py`, `remap_pages_v11.py`: same conversion v9->v10 / v10->v11 with `assert ids equal`; v11 has a dead line comparing `json.load(pf)` with `pf+".pre-v11.bak"` and does not create the `.bak` itself (the `.pre-v11.bak` exists, so it was made by hand: UNVERIFIED how).

## 5. The voice loop, end to end

Roles of the files: job JSON = state; wav folder = data; Whisper = the only automatic ear.

1. Generate. `tts_jobs2.py` makes a wav for every item that has no `status == ok` and no wav. Text sent = `lead + " " + text` (lead = "Tak." PL, "Yes." EN). The lead exists because VoxCPM emits a short start-up sound before the first word; the lead word absorbs it. The model uses the same Polish reference clip and transcript for both languages.
2. Check (relaxed gate). `check_jobs2.py` transcribes; finds the lead word by first 3 letters; cuts at the midpoint of the gap after it (overwrites wav), clears `lead` (but `_lead0` stays); then tests late start (> 0.8 s), first word vs `exp`, tail silence (> 1.5 s), omitted runs (>= 3 words). `status` becomes `ok` or `fail`.
3. Retry. `drive2.py` / `verify_loop.py` delete the wav of every non-ok chunk, add 101 to its seed, clear its status (and, in `drive2.py`, re-arm `lead` from `_lead0`; `verify_loop.py` relies on the `lead or _lead0` guard instead) and loop: up to 5 rounds. `seed + 101` is the retry rule; batch redos use `+31` / `+37`.
4. Strict check (optional, per id list). `verify_loop.py` additionally compares the full transcript of accepted takes in IDSFILE with the text; more than 2 differing words or a bad first word = new take with `seed + 101`. Accepted takes get `_vok = md5(text)+seed`.
5. Final fill and accept. After the loop the chain runs `tts_jobs2.py` once to regenerate chunks that `verify_loop` left without a wav, then `fixok_ep.py EP L` (or `fixok_any.py L`) to accept what is on disk (`why` = "manual-accept after retries: LISTEN"). These chunks must be listened to by a human.
6. Lead-in guard (2026-12-08 fix, `Lessons-Learned.md`): before the guard, retried or redone chunks were generated WITHOUT the lead (`lead=None`) so the start-up sound survived into the take as a stray "kropka"/"Crop"/"K". Guard = `lead = it.get("lead") or it.get("_lead0")` in `tts_jobs2.py:13` and `check_jobs2.py:26`; every path now carries the lead and always cuts it. Repair of the 78 affected chunks per episode/language: `_home\lead_targets.py` (lists wav files regenerated after a cutoff time into `lead_targets.json`) -> `_home\leadfix_patch.py` (hard-coded Ep2/Ep3: sets `lead=_lead0`, pops `status/_trim/_vok`, sets `why=[]`, copies the wav to `audio\_pre-leadfix-epNN_xx\` then deletes it, writes `leadfix_ids_<ep><lang>.json`, job backup `.pre-leadfix.bak`) -> `_home\run_leadfix.ps1` (per episode/language: `verify_loop` strict on the ids, `verify_loop` relaxed, `tts_jobs2`, `fixok_*`, `trim_edges` on the ids; then all four `concat_paced` calls and `asr_chunks_ep` for both episodes).
7. Trim. `trim_edges.py` on the ids that were regenerated (cuts stray edge sounds when the first/last heard word is the expected word).
8. Concat and pace. `concat_paced.py` builds the paced master `NAME_48k.wav` + manifest (rules in 3.7). Version tokens: Ep3 uses `ep03_pl_v1`/`ep03_en_v1`; Ep2 final run uses `v11`.
9. ASR. `asr_chunks_ep.py EP` -> `epNN_{pl,en}_asr.json` for the flow QA column.
10. Flow file. `mk_flow_ep.py EP` -> flow + chunks.json; Jim reviews (Gate 2), notes go in JIM cells; snapshot as `*.annotated-DATE-*.md`; batch appliers produce new redo ids; repeat from step 1 for the redo ids only.

Chain scripts as used (read, all in `D:\Claude\_home`): `run_ep3_voice.ps1` (first full Ep3 voice: per language `verify_loop` relaxed -> `tts_jobs2` -> `fixok_ep 3 L`; then concat PL and EN `v1`, then `asr_chunks_ep 3`; waits for `en10.log` "voice finished"), `run_en_v10.ps1` (Ep2 EN: strict verify on `ids_en2.json`, relaxed verify, `tts_jobs2`, `fixok_any en`, `trim_edges`, wait for PL compose, concat `ep02_en_v10`, ASR, flow regeneration with PL flow protected by copying it away and back, video), `run_leadfix.ps1`, `run_ep3_pat.ps1`, `run_ep3_wd.ps1`, `run_v11.ps1` (flow regeneration + video rebuild).

## 6. Known sharp edges (all verified unless marked)

- BOM. PowerShell `Set-Content`, `>` and `Out-File` can add a BOM or write UTF-16; Python `json.load(open(f, encoding="utf-8"))` (used by `tts_jobs2`, `check_jobs2`, `drive2`, `verify_loop`, `trim_edges`, `concat_paced`, `apply_batch*`, `fixok_*`) raises on a BOM. Write job files only from Python. Helpers that decode `utf-8-sig` (`leadfix_patch.py`, `wd_patch.py`, `stray_scan.py`, `accept_scan.py`) tolerate it.
- CRLF. Python text-mode `json.dump` on Windows writes CRLF; `write_bytes` writes LF; flow files are LF. Editing flow files: preserve the file's existing newline (see `ep2_markup.py`, `flag_move.py`). Searching with `Grep` for `^\|` etc. is unaffected; regexes anchored with `$` in PowerShell over a CRLF file need `\r?$`.
- UTF-16 logs. Every `*> file.log` and `| Out-File` in PowerShell 5.1 writes UTF-16LE with BOM (verified on `leadfix.log`, `ep3_tts_pl.log`, `leadfix_done.txt`). Python scripts and `Select-String` pipelines that assume UTF-8 see NUL-interleaved text; use `Get-Content` or `[IO.File]::ReadAllText(p, [Text.Encoding]::Unicode)`. `run_en_v10.ps1` polls `en10.log` with `Select-String`, which works because PowerShell reads its own UTF-16.
- .NET vs PowerShell cwd. `[IO.File]::ReadAllText('relative')` resolves against the process directory, not `Set-Location` (verified: relative paths failed after `cd`). Use absolute paths.
- PowerShell 5.1 default decoding. `Get-Content x.json` without `-Encoding UTF8` shows Polish text mangled (`PoÅ‚udnie`); the files are fine.
- Stray start-up sound. VoxCPM emits a short sound (heard as "kropka", "Crop", "K", "krau", "fft") before speech. Mitigation = lead-in (section 5.6) + `trim_edges.py` + `cut_yes.py`; not a complete cure (`e03pl024` "Sik" strayed even with a lead; regenerate with a new seed).
- ASR under-detection. Whisper normalises short glitches away: real counts of chunks regenerated without a lead-in were 44 PL + 31 EN (+3 Ep3), while the first ASR count was 5. `stray_scan.py` helps but a human must listen. Whisper also writes digits for number words and drops/rewrites names, so `omitted:` failures on respelled places (`Kway-kee-dahn`, `Kah-pah-nyak`) are false positives that end up hand-accepted (10 such Ep2 EN items carry the `why` list from check_jobs2).
- `tts_jobs2` skips items whose wav exists. Changing `text` without deleting the wav and clearing `status` does nothing.
- `fixok_*` accept unchecked takes (3.5). `concat_paced` skips non-ok items silently. A chunk with no wav and no status after `verify_loop` is silently missing from the manifest.
- `--force` on `mk_jobs_ep.py` wipes all job state; the batch appliers' `--go` deletes wavs; `mk_partition2.py --apply` moves episode folders. Dry-run first where one exists.
- `clear_flow_notes.py` is hard-coded to Ep2/Ep3 ids; `mk_flow_ep.py` writes four fixed rows with the wrong cell count; `(gate: m; a; n; ...)` garbling for string `why`. See 03 doc section 9.
- Files whose names say one thing: Ep2 EN wav files are `000.wav` not `e02en000.wav` and ids skip merged numbers; `config_v10_ep2.py` copies the v9 EN manifest to the v10 name.
- Concurrency: scripts rewrite the whole job JSON after each item. Never run two processes (for example `verify_loop.py` and a batch applier) on the same job file.
- UNVERIFIED items in this document: `a_*.py`/`b_*.py` internals; `add_clip_links.py`, `fill_storyboard_times.py`, `mk_desc_ep.py`, `restructure_2026-12-05.py` beyond their headers; how `ep02_build_report.json`, `mkjobs-report.json` and `.pre-v11.bak` were created; whether `ffmpeg/ffprobe` are on PATH for `check_episode.py`; whether EN and PL config versions ever differ.
