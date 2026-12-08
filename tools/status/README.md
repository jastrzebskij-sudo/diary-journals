# Diary status dashboard (local, no Claude/tokens)

Open: http://localhost:8765/  (bound to 127.0.0.1 only).

Parts
- `collect_status.py` - loop every 20 s, writes `status\status.json` atomically. Reads files/processes only (read-only on Episodes\ and Assets).
- `status\index.html` - static page, re-reads status.json every 5 s, works offline. `status\open-items.md` is shown in "Open items" (lines starting `- `).
- `serve.py` - http.server on 127.0.0.1:8765 serving `status\` with `Cache-Control: no-store`. Exits silently if the port is taken.
- `start.ps1` / `stop.ps1 [-Restart]` - idempotent helpers (stop touches only serve.py and the collector pid file).
- Scheduled tasks (per user, at logon, hidden): `DiaryStatusServer`, `DiaryStatusCollector`.
- `emit.py` / `emit.ps1` - append an event; `INTEGRATION.md` lists where pipeline scripts should call them.
- Logs/state: `collector.log`, `collector.pid`, `collector_state.json`.

Stop / restart: `powershell -File D:\Claude\Projects\Diary\tools\status\stop.ps1` ; restart with `stop.ps1 -Restart` or `start.ps1`.
Open to the LAN (not enabled): run `serve.py --lan` (binds 0.0.0.0) and allow TCP 8765 in the firewall. There is no authentication.

Health
- ok: a pipeline job process is alive and some watched file/log (job json, logs, compose chunks, lipsync segs, FINAL, or a non-collector event) changed within 15 min.
- stalled: job alive but nothing changed for >= 15 min (the jobs are listed).
- idle: no pipeline job (TTS, QA, concat, lipsync, compose, ffmpeg) running.
- error (marked "possible"): Traceback/Error/ERROR/FAILED in the tail of a log written within 30 min, or a job exited without its completion marker (checked for tts/lipsync/compose when its log changed during the run). Clears after 30 min.
- Page shows "data age" in red and a banner when status.json is older than 90 s (collector dead).

Stage states per episode and language: done, running, stale (partial work, nothing running, or FINAL older/different from candidate), todo. A released episode (FINAL present) shows earlier stages as done (dashed chip = implied). Master version = highest plain number (letter suffixes such as v8t are treated as test builds).

Add events: `D:\AI\envs\ditto\Scripts\python.exe D:\Claude\Projects\Diary\tools\status\emit.py "text" --level warn --source mytool`
