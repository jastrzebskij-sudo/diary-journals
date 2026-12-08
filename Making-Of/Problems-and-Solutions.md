# Problems and solutions

Each entry: symptom; found by; root cause; fix; time lost; lesson; recurred?; solved by (Human insight / AI diagnosis / Tool). Time lost is only given where the record has a figure; otherwise "not recorded". AI mistakes are included on equal footing with successes. Sources are paths relative to D:\Claude\Projects\Diary or chat titles.

## A. Audio and voice

### A1. Trailing gibberish after chunk ends (XTTS) - 2026-11-12
- Symptom: extra word ("com-tee") after the sentence that ends with Otwock. Found by: Jim heard it; Claude confirmed with Whisper on all takes (every one of 14 tested takes had an extra word).
- Root cause: model artefact, worst when a rare name ends the chunk.
- Fix: render the sentence merged with the next one; pick takes by ASR score; later replaced the model (see A2).
- Time lost: not recorded. Lesson: measure systematically before choosing a workaround. Recurred: yes as a model trait (4/11 PL sentences in the single-take baseline).
- Solved by: AI diagnosis (Whisper) after Jim's ear. Source: RUNLOG-C.md; LAB-LOG.md.

### A2. Choosing a better TTS model - 2026-11-14
- Symptom: XTTS needed 8 takes + ASR pick + tail trim per sentence. Found by: Jim set the goal; Claude ran the bake-off.
- Result: Chatterbox poor at Polish (2/11 clean, WER 0.49); VoxCPM2 zero inserted words on the test set; stress test 9/60 vs 1/60 inserted words. Whisper cannot hear clicks or tone, so Jim's listening remained the arbiter.
- Setup cost: about 25 minutes (Chatterbox) to about 2 h (MOSS) of dependency fiddling; VoxCPM2 was smooth.
- Solved by: AI (experiments) + Tool (Whisper score) + Jim (listening verdict). Source: LAB-LOG.md.

### A3. Tone swings and a non-speech tail - 2026-11-14
- Symptom: mood changes between entries; 3.7 s of suspense-like sound after a date-only line. Found by: Jim, by ear.
- Root cause (artefact): date-only chunk generated alone; model kept producing non-speech. Tone: style prompts reduced pitch statistics but not audible variance.
- Fix: fold date-only lines into the next entry; flag tails over 1 s; use ultimate cloning (reference clip plus transcript).
- Lesson: pitch and rate statistics did not match perceived tone. AI-metric error corrected by Jim's ear (Jim correction 2026-11-14 23:58). Recurred: related date handling reappeared as "Brak wpisu" bug (C4).
- Solved by: Human insight; AI fix for the merge. Source: LAB-LOG.md.

### A4. Start-of-chunk "kh" click - 2026-11-16
- Symptom: audible click at 14 timestamps in Ep1 PL v2b. Found by: Jim (listening log).
- Root cause: chunks without a lead-in word; detectors based on Whisper timestamps and energy had failed to isolate it.
- Fix: prepend a lead-in word ("Tak." PL / "Yes." EN), cut it at the gap midpoint using word timestamps; 64 chunks re-rendered; Jim: sounds perfect.
- Time lost: about one working day (11-15 to 11-16, estimate from log dates). Lesson: behavioural fix beat a detector. Recurred: YES, see A5.
- Solved by: AI diagnosis, Jim's ears to find and verify. Source: LAB-LOG.md; MAKING-OF-LOG.md.

### A5. Stray "kropka" returns (lead-in dropped on retries) - 2026-12-07/08
- Symptom: many regenerated chunks started with a short stray sound. Found by: Jim (heard it in most reworked chunks).
- AI error: Claude first reported 5 chunks. Whole-population count: 44 PL + 31 EN chunks (+3 in Ep3) regenerated without lead-in. The playbook elsewhere says "78 per language"; the two statements are not reconciled (UNVERIFIED which).
- Root cause: the lead-in was never re-armed on verify-loop retries or lead=None regenerations; Whisper normalises short glitches so ASR under-counts.
- Fix: lead-in guard in tts_jobs2.py and check_jobs2.py (lead or _lead0); regeneration chain overnight; stray_scan.py plus listening; cut_yes.py for hand-accepted chunks. One chunk (e03pl024 "Sik") strayed even with a lead-in and was re-seeded.
- Lesson: count the whole population before reporting; ASR is not a glitch detector. Recurred: yes (A4). Solved by: Human insight (Jim's ear) + AI diagnosis + Tool. Source: Episodes\_series\Lessons-Learned.md; Process\07-Debugging-Playbook.md.

### A6. Names mispronounced (Polish names in English; French towns) - 2026-11-14/15
- Symptom: English voice reads Polish surnames like an English reader; "Orange" read as a colour. Found by: Jim.
- Fix: inventory of 388 names, 708 audition clips (diacritics vs respelling), Jim chose per name by ear in seven review pages; lexicon applied to TTS input only. Later (12-03/06) Jim changed to plain names for people and respellings for places. Surname "Pisulewski" in English stayed wrong, solved with a splice from the Polish voice.
- Lesson: no rule fits all names; human choice per name. Solved by: Human insight + AI tooling. Source: LAB-LOG.md; Decision-Log.md.

### A7. Pronoun "I" read as Polish "ee" - 2026-12-02
- Found by Jim on Ep2 EN. Fix: respell as phonetic "eye" in voice text only; subtitles keep script text; 42 chunks regenerated. Silent pauses after "I" had been tried earlier and rejected as pops (PIPELINE-TTS.md). Solved by: Human insight + AI fix. Source: NOTES.md.

### A8. Number lists, times and mumbled numbers - 2026-12-04
- Symptoms: barracks list read as full stops; EN chunk 51 mumbled numbers passed all gates. Found by: Jim (lists); Claude by reading transcript numbers (chunk 51).
- Root cause: commas between numbers add 0.5-0.9 s; chunk boundary reads as stop; the omission gate ignores number words.
- Fix: write lists without commas in one chunk; numbers read-back proposed as a gate (status: proposed). Recurred: number-word alignment limits remain. Source: NOTES.md; Episode-02_retro.md.

### A9. QA false alarms dropped chunks silently - 2026-11-16
- Symptom: audible cut-offs (a sentence ending mid-word). Found by: Jim, by ear. Root cause: a first-word check failed on respelled names and the chunk was dropped without notice (2 chunks in Ep1 PL v2).
- Lesson: list excluded chunks and decide by ear. AI-pipeline design flaw. Source: LAB-LOG.md.

### A10. Polish abbreviation in the wrong case ("plut.") - 2026-12-04
- Jim's ear; expansion table made case-aware (nominative default after a date line); proposed unit test. Source: Episode-02_retro.md.

## B. Video, build and timing

### B1. Overnight run produced no faces - 2026-11-13
- Symptom: audio fine, zero face videos; six pages over TTS character limits. Found by: Jim and Claude on reconnection; terminal Claude Code diagnosed.
- Root cause: loop script passed two portrait paths as an array through -File (silent failure); six over-limit sentences; the desktop app auto-updated at about 1:20 AM and closed.
- AI error: Claude's first diagnosis (sleep, disabled service, app restart) was wrong.
- Fix: hand-split the sentences; relaunch via a detached process; policy: desktop default, terminal Claude Code as fallback.
- Lesson: confirm results by file timestamps, not absence of errors. Solved by: AI diagnosis (terminal session) + Tool. Source: chat: C: Workstream C TTS pipeline; chat: Diary project coordination.

### B2. Background jobs die when the tool call ends - 2026-11-25 to 2026-12-03
- Ep1 rendered in 100 s chunks; later moved the compositor to Windows detached scripts with done-flags and send_later check-ins (2026-12-03). Solved by: AI design. Source: NOTES.md.

### B3. Photo cues off by one chunk (EN) - 2026-12-04
- AI error: config defaults assumed the same chunk index in both languages. Found by Jim. Fix: validate cues against caption text per language (proposed check, status proposed). Source: Episode-02_retro.md.

### B4. Page flips shifted after audio changes - 2026-12-08
- Flip map is in PL audio seconds and was not updated when audio changed; shifts up to 18 s between v10 and v11. Fix: remap by chunk id between manifests. Source: Lessons-Learned.md.

### B5. Re-sync after a single chunk edit forced full lipsync redo - 2026-12-04
- Fix: frame-quantized ANCHORS keep later audio on its frame grid; only affected Ditto segments are rerun (Claude). Source: NOTES.md.

### B6. Compose chunks silently reused across versions - 2026-12-06
- New versions showed old segments. Rule: archive compose chunks (_vNN) before every build. Source: NOTES.md; Process\07-Debugging-Playbook.md.

### B7. Segment count bug joined 1 of 5 Ditto segments - 2026-12-03
- PowerShell array count bug in the chain script; fixed with @(...).Count and exit on failed chunk. Two-pass loudnorm needed for EN (single pass gave -20 LUFS). Source: NOTES.md.

### B8. Two GPU jobs at once - 2026-12-08
- Symptom: Ditto at 37-58 s per step (normal about 4.5); a one-chunk TTS fix produced nothing for 30 min. Cause: VRAM 15.8 of 16 GB filled by both jobs; not a hang. Found by Claude.
- Fix and rule: one GPU job at a time; watcher script waits for a done line. Lost: about 30 min on the TTS side plus slow Ditto (not otherwise recorded). AI error element: Claude started a second GPU job while a render ran. Source: Lessons-Learned.md.

## C. Data, config and tooling errors by AI

### C1. Config or JSON written with a BOM - 2026-12-04 and 2026-12-08
- PowerShell 5.1 Set-Content -Encoding utf8 adds a BOM; json.load fails; once the whole chain died silently after "flow files regenerated". Rule: no-BOM writer. Recurred: yes (two dates). Source: Episode-02_retro.md; Lessons-Learned.md.

### C2. Gate ran in the wrong Python environment and failed silently - 2026-12-04
- Fix: drive2 prints checker stderr; run in the score environment. Source: Episode-02_retro.md.

### C3. Failed regeneration plus clear wiped Jim's notes - date within 12-06 to 12-08 (exact day not recorded)
- clear_flow_notes.py edits in place and was run after a failed mk_flow_ep run. Restored from a snapshot made beforehand. Rule: snapshot first; run clear only after success. Lesson: the snapshot habit saved Jim's work. Source: Lessons-Learned.md.

### C4. Short dated entries read as empty ("Brak wpisu") - 2026-12-06
- DATE_PL regex flaw; fixed in mk_jobs_ep.py. Found by Jim's review; AI code error. Source: Episode-02_retro.md.

### C5. Status page said "stalled" or "idle" while jobs ran - 2026-12-08
- Stall judged from file mtimes only; Ditto segments take 15-40 min with no new file; chain scripts log to _home; PowerShell logs are UTF-16. Fix: evidence-based verdict (files, logs, CPU/IO, GPU), more job classes. Earlier (12-05) the retro noted Claude's own status statements went stale, which motivated the dashboard. Source: Lessons-Learned.md; Episode-02_retro.md.

### C6. Tracker flags disagreed with reality - 2026-11-12
- "images sourced = TRUE" vs coverage 3/9; 1/2; 1/4. Claude reported and did not overwrite; Jim added a coverage column. Source: RUNLOG-B.md.

### C7. Wrong claims by Claude (correct, then continue)
- 2026-11-07 assumed handwritten scans (checked and corrected); 2026-11-08 wrong Python version (Jim corrected); 2026-11-11 claimed staging tools unavailable (they were present); 2026-11-11 base64 image reads wasted about 50k tokens; 2026-11-11 Sonnet pass not blind. Time lost: tokens only. Sources: chats named in Timeline.csv; RUNLOG-A.md.

## D. Sourcing, rights and access

### D1. Wikimedia 429 throttling - 2026-11-11 to 2026-11-20
- Stopped on the two-failures rule; built a polite fetcher (20-30 s pacing, daily cap 40, STOP file); 38/38 downloads succeeded after allowlisting a thumbnail host. Commons still blocked music downloads later; archive.org worked. Solved by: Tool + AI. Source: RUNLOG-B.md; chat: Ep1 music retrieval.

### D2. Rights of Ep2 intro audio and Guardian clipping - 2026-12-03
- No licence found. Jim decided to proceed and to comply with any retraction; logged in Rights-Register.md. Human judgement; not a defect.

### D3. SSH and permissions friction - 2026-11-11
- ssh refused three times; subagent sign-in expired twice; folder access had to be requested more than once. Claude stopped each time instead of working around permissions. Source: RUNLOG-C.md; RUNLOG-A.md.

## E. Infrastructure

### E1. Backup stalled on 52 GB of re-downloadable models - 2026-11-15
- NAS robocopy ran over 35 min. Fix: pruned and excluded lab\hf, env-* and checkpoints; Jim's decision. Source: LAB-LOG.md.

### E2. Viewer refuses audio data URLs - 2026-11-11/15
- Fixed with external mp3 sheets and Web Audio decode. Source: RUNLOG-C.md; LAB-LOG.md.

### E3. Folder restructure risk - 2026-12-05
- Done only after a verified 53.7 GB backup; every patched script kept a .bak; gates 61/61 re-run for Ep1 and Ep2 after. Source: NOTES.md.

## Patterns

- Of 17 rows tagged ai-error in Timeline.csv, most are verification or counting failures, not hallucinated content: assuming without checking (6), process and tooling mistakes (6), miscount or unconsidered population (2), others (3). This classification is the author's reading of the rows.
- Where the record shows catching: Claude self-reported 4 of its errors (non-blind pass; PL Ditto before EN review; base64 waste; scope notes); Jim caught most audible defects; scripts caught few. Series-Retro-Log: Ep2 7 Jim-caught, 0 gate-caught.
