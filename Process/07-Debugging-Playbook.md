# 07 - Debugging playbook

Last verified: 2026-12-08. Every entry below was observed in this project; the "Where" column points to the detailed section. Add new entries at the end of the relevant table; keep symptom wording close to what you actually see.

## Audio / voice

| Symptom | Cause | Check | Fix |
|---|---|---|---|
| Chunk starts with a short stray sound (heard as "kropka", "Crop", "K", "Sik") | The TTS model emits a start-up sound before the first word; the lead-in word ("Tak." PL / "Yes." EN, field `lead`) absorbs it and is cut afterwards by Whisper word timestamps. A chunk generated with `lead=None` exposes it. | `_home\stray_scan.py` (first heard word vs first spoken word) - but Whisper normalises short glitches away, so it UNDER-counts: listen. Check the job item for `lead`/`_lead0`. | Re-arm the lead-in (the guard in `tts_jobs2.py`/`check_jobs2.py` uses `lead or _lead0`), delete the chunk wav, rerun verify/TTS for that id. If it still strays, change `seed` and regenerate. |
| Audible "Yes." / "Tak." at start of an accepted chunk | Chunk failed the strict check, was accepted by the relaxed pass (`fixok`), so the lead was never cut | `why` field says manual-accept; listen to start | `_home\cut_yes.py` cuts a leftover lead by word timestamps (backs up `.preyes`); then re-concat |
| First word missing ("We returned" heard as "returned") | Over-trim, or word clipped by the cut | Compare per-chunk ASR first word with spoken text | Regenerate with new seed; check `trim_edges.py` log |
| Word split in ASR ("Z rana" for "Zrana", "Na Bożeństwo") | Whisper segmentation, not a stray | Listen once | Usually ignore |
| ASR hears a name differently from the Spoken text ("Eye" for "I") | Respelling in the Spoken column (EN) | Respellings column in the flow file | Not a defect |
| Digits transcribed instead of words at chunk start (dates) | Whisper writes numbers as digits | `trim_edges.py` cannot match first words then | Manual check by ear |
| Chunk fails strict verification after 5 rounds | Hard word/name for the model | `why` and `heard` fields in the job item | Add/adjust a respelling in the Spoken text; new seed; or accept leftover and flag `LISTEN` |
| Edited a chunk but the final audio is unchanged | Master not re-concatenated, or the manifest/version not bumped | `audio\epNN_{pl,en}_vN_manifest.json` timestamp vs wavs | Re-run `concat_paced.py` with the new version tag, then `asr_chunks_ep.py` |

## Flow files and data

| Symptom | Cause | Fix |
|---|---|---|
| Jim's notes disappeared from a flow file | `mk_flow_ep.py` regenerates and `clear_flow_notes.py` edits in place; a failed regeneration followed by clear wiped notes | Restore from the snapshot `Episode-NN_*_flow.annotated-DATE-*.md`. Always snapshot first; run clear only after a successful regeneration. |
| `json.JSONDecodeError: Unexpected UTF-8 BOM` loading a config/job | PowerShell 5.1 `Set-Content -Encoding utf8` writes a BOM | Rewrite without BOM (`[IO.File]::WriteAllText(path, text, (New-Object Text.UTF8Encoding($false)))`). Python reading with `utf-8-sig` tolerates it, `json.load(open(..., encoding='utf-8'))` does not. |
| Python-written file has CRLF and a text patch does not match | Windows newline translation | Patch with Python that normalises `\r\n` first |
| Flow file question `Q:` seems to refer to text that is not in the row | Flag was seeded onto a neighbouring row | `_home\flag_audit.py` lists flags whose quoted text is not in the row; `flag_move.py` relocates |
| Source column wrong or shifted | Page-map match failed for that episode | Source is exact for Ep2-5 (first-words match) and an estimate from text share for Ep6-19 (marked with an approximate sign); see 04a |

## Video

| Symptom | Cause | Fix |
|---|---|---|
| Page flips are early/late after an audio change (shifts of up to ~18 s seen v10 to v11) | `pages_pl.json` times are PL audio seconds and are not updated by audio changes | Remap by chunk id between old and new manifests (`_home\remap_pages_v11.py` is the template); EN flips derive from PL times |
| New version still shows old video segments | Compose chunks `work\compose\seg_{L}_NN.mp4` are reused across versions | Archive them (`work\compose\_vNN`) before building a new version |
| Mouth out of sync after audio change | Ditto segments were generated from the old audio | Rerun `ditto_plan2.py` and `ditto_run2.py` for BOTH languages for the new version |
| Compositor fails with font `OSError: cannot open resource` | `DJV_FONT` env var missing | Set `DJV_FONT=D:\Claude\Assets\Diary\lab\fonts\DejaVuSerif.ttf` |
| Whole chain dies immediately after "flow files regenerated" | Config unreadable (BOM) | See BOM entry; the chain script logs to `_home\*.log` |
| Ditto is very slow (37-58 s/step vs normal ~4.5 s/step) and the other GPU job makes no progress | VRAM exhaustion: Ditto + TTS/Whisper together filled the 16 GB RTX 4080 SUPER (15.8 GB used) and thrash. Seen 2026-12-08 (Ep2 v11 Ditto + Ep3 TTS verify). | Check `nvidia-smi --query-gpu=memory.used,memory.total`. NEVER run TTS/Whisper while Ditto renders. Kill the smaller job, run it when Ditto is idle (e.g. during compose). Ditto alone ~115 steps/segment, ~15 min per 5-min segment. |
| A long job seems to stop when the reply ends | Background processes started from a tool call are stopped a few minutes after the reply | Launch via `Start-Process powershell -File run_*.ps1` (detached) and poll; see 06 |
| `gen_subs_ep.py` not found under `tools\` | It lives in `lab\video\ep1\` | Run it from there |

## Status page

| Symptom | Cause | Fix |
|---|---|---|
| Page says "stalled" while a render runs | (Before 2026-12-08) stall judged only from file mtimes under episode folders | Fixed; see 05. If it still happens, read the reason string: it names what was quiet |
| Page says "idle" while a script runs | Script type not in the collector's CLASSES | Add the script name regex to CLASSES (05) |
| Error banner for a failure that was already fixed | Append-only logs keep old errors | Collector clears a log's earlier errors after a later "MUX DONE/ALL DONE/voice finished" line |
| "Collector is not updating" banner | Collector process not running | `tools\status\start.ps1 -Only collector` (see 05) |

## General method

1. Count the whole population before reporting a number (initial "5 chunks" claim was really 78 per language).
2. Do not trust ASR alone for audio glitches; trust ears.
3. Prefer re-running one stage idempotently over patching its output by hand; if you must hand-edit, record it in the Decision-Log or Lessons-Learned.
4. Every unattended run gets a done-flag file and a log in `D:\Claude\_home`; poll those, not the console.