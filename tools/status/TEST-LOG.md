# Test log (2026-12-05)

- collector --once: ran in ~1.4 s, status.json parsed (PowerShell ConvertFrom-Json), all keys present (generated_at, generated_epoch, health, jobs, episodes[19], gpu, disk, events, log_tail). GPU RTX 4080 SUPER read via nvidia-smi, D: free 748 GB.
- Episode states from files: Ep1 and Ep2 all stages done (FINAL present, both languages), Ep3-19 "not started" (cheap, no job files).
- Process detection: real ASR job (asr_chunks_ep.py 2, started by Claude) appeared as "ASR check ep2". Dummy `python -c sleep` with 'ditto_run2.py 9 v1 en 0' appeared as "Lipsync (Ditto) ep9 EN ver v1 seg 0" (runtime counted), start and finish events were appended, dummy killed by PID only. Venv launcher + child counted once. PID 10300 ignored.
- Health: idle with nothing running, ok with jobs and recent file/event activity. stalled and error paths implemented but not forced (would need touching pipeline files).
- emit.py and emit.ps1: both lines appended to events.jsonl, UTF-8 without BOM, shown in the event list.
- Server: 127.0.0.1:8765 only, Cache-Control: no-store, second start.ps1 run did not start duplicates (server and collector reported already running).
- Browser: page rendered with real data (badge, running card, pipeline chips, 19 grid, GPU/disk, open items, events, log tail).
- Collector stopped: after ~100 s the page showed "data age: 113 s" in red and the red STALE banner; restarted with start.ps1, age back to normal.
- Scheduled tasks DiaryStatusServer / DiaryStatusCollector: schtasks.exe /Create ... /SC ONLOGON was Access denied without admin; registered instead with Register-ScheduledTask (AtLogOn trigger, current user, Limited run level, state Ready). Not tested by actual logon.
- Fixes made during testing: removed noisy "master stale" rule, FINAL treated as current when candidate has same size, compose counters for finished episodes, ASR job class.
