# Capture protocol for Claude (low cost, honest)

Goal: keep this folder current with minimal tokens. Do this at the end of every work session; it should take one or two tool calls.

## 1. Append to Timeline.csv (always, 1-6 rows)

Columns: date,phase,episode,actor,type,title,detail,numbers,source,confidence. No commas inside fields (use semicolons). One event per row; date format YYYY-MM-DD; sort by date. Append with `[IO.File]::AppendAllText(path, text, (New-Object Text.UTF8Encoding($false)))`; never rewrite the whole file with Set-Content (BOM) or with an empty variable (this folder lost its first draft that way once). Read the file's last line first.
- phase: use P8 Ep3-5 release; P9 Ep6-19 series run; P10 Notebook 2; P11 Making-of; or new names. Keep earlier P0-P7 unchanged.
- actor: Jim (decision, human catch), Claude, Tool, Jim+Claude.
- type: milestone / decision / problem / fix / discovery / failure / ai-error / human-insight / tooling.
- numbers: measured only (counts, durations, hours); otherwise leave blank. Never estimate silently; say "estimate".
- source: a path or chat title that a reader can open. confidence: high (log line exists), med (inferred from timestamps), low (memory or hearsay). Mark UNVERIFIED in detail if needed.

## 2. Log a problem (Problems-and-Solutions.md)

When something broke or Jim reported a defect, add: symptom; found by (Jim or Claude or script); root cause; fix; time lost (or "not recorded"); lesson; recurred?; solved by (Human insight / AI diagnosis / Tool). Also add the item to Episodes\_series\Lessons-Learned.md only if it creates a rule.

## 3. Log a decision (Decisions.md)

Only if Jim committed. Fields: date; decision; decided by; alternatives; reason; what it changed; source. Claude's suggestions go in "Suggestions not committed" until Jim says yes.

## 4. Tag AI errors honestly

Use type ai-error with title that states the mistake, not the excuse. Include: what Claude claimed or did; how it was found (Jim, Claude, gate); impact. Do not soften. Examples of qualifying errors: unverified assumption, miscount, wrong tool claim, config or encoding slip, deleting or overwriting data, running a second GPU job, claiming success without checking a file. Self-caught errors are tagged the same; the detail says who caught it.

## 5. Count before claiming

Before writing a number, measure the whole population from files (count chunks, rows, files). Record how it was measured.

## 6. Keep the narrative current

Every 3-4 sessions, update Timeline.md headline numbers and the current phase paragraph; update Human-AI-Collaboration.md metrics table (re-run the read-only line count, update episode counts, review rounds from Series-Retro-Log.md). Do not edit MAKING-OF.md (superseded).

## 7. Suggestions for the video (note in the row detail with the word CAPTURE)

- Screenshot or screen-record: a flow-file row with Jim's note and Claude's reply; a status dashboard stalled vs running; a listening page; the Ditto variants A/B/C side by side; before/after of a stray-start chunk (audio waveform with the lead-in); a git or backup log.
- Keep copies of the first and corrected versions of anything that was wrong (use the _vN archive habit).
- Record Jim's reaction clips (for example the first time he hears the English read through the Polish reference) only if he agrees.
- Save raw audio of: XTTS trailing gibberish; VoxCPM2 same sentence; stray "kropka"; lead-in fix.
- Write down actual hours Jim spent listening, if he is willing to log them.

## 8. Guard rails

- Do not alter existing docs outside Making-Of\ for this purpose.
- Do not include personal details beyond what the project needs; public cut needs a privacy review.
- If a source is a chat summary rather than a log, mark confidence med.
