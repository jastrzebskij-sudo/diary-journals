# Emit hooks to add later (not done: pipeline scripts were left untouched)

Call `emit.py "msg" --level info|warn|error --source NAME` (Python: `sys.path.insert(0,'D:/Claude/Projects/Diary/tools/status'); from emit import emit; emit("msg","info","ditto")`).
PowerShell: `& D:\Claude\Projects\Diary\tools\status\emit.ps1 "msg" -Level info -Source compose`. Both never throw.
Any non-collector event also counts as "activity" for the stalled check, so emit at least once per chunk/segment/round.

| Script | Where | Message / level |
|---|---|---|
| lab\video\ep1\run_ep_video.ps1 | start | `ep$N $LANG compose start (v$VER)` info |
| | after each chunk | `ep$N $LANG chunk $i/$total done` info |
| | on a failed chunk (it exits) | `ep$N $LANG chunk $i FAILED` error |
| | after mux | `ep$N $LANG MUX DONE (candidate built)` info |
| lab\drive2.py | start | `TTS ep$N $LANG start: $ok/$total ok` info |
| | end of every round | `TTS ep$N $LANG round $r: ok $ok fail $fail` info (warn if fail>0) |
| | all done | `TTS ep$N $LANG done: $ok/$total` info |
| lab\ditto_run2.py | start | `ditto ep$N $LANG v$VER seg(s) $ks start` info |
| | each segment finished | `ditto ep$N $LANG seg$k done in $sec s` info |
| | at exit (ALLDONE) | `ditto ep$N $LANG v$VER ALLDONE` info; error on exception |
| lab\concat_paced.py | when the master wav is written | `master ep$N $LANG v$VER built ($dur s)` info |
| lab\check_jobs2.py | end | `QA ep$N $LANG: $ok ok, $fail fail` info/warn |
| lab\check_episode.py | end | `check_episode ep$N: $passed/$total` info, error if any FAIL |
| lab\video\ep1\build_episode.py | end of mux | `build_episode ep$N $LANG done` info |

Collector already derives job start/finish, stage completion and health changes from files and processes; hooks add the human-readable detail.
