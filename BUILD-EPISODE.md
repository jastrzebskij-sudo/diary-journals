> **PATHS CHANGED 2026-12-05:** per-episode material now lives under `Episodes\NN-Title\` (config `Episode-NN_config.json`, `audio\`, `work\`, `FINAL\`, `text\`, `images\`, `clips\`). Wherever this document says `episodes\NN.json`, `lab\out`, `lab\jobs`, `lab\video\epN` or `Final\Episode-NN`, read the new location; see `Episodes\README.md` and `tools\epaths.py`.

# BUILD-EPISODE: "Let's build Episode N" (standard procedure, set 2026-12-02)

Goal: Jim says "Let's build Episode N"; Claude checks prerequisites with Jim until READY; Jim says go; Claude produces the whole episode unattended (overnight is fine), interrupting only for errors that need a decision.

## Phase 1: Preflight (interactive, iterate until READY)
1. Run `python tools\preflight_episode.py N` (exit 1 = BLOCKERs). It checks: scope in `episodes\partition.json`, the four script files, flags answered in `Episodes\prep-PL-flags-ep2-4.md` (one `A:` per flag for this episode), no digits left in spoken text (job report), replacements matched, config / storyboard / archival images / previous episode packaged.
2. Claude generates what is generatable (jobs: `lab\mk_jobs_ep.py N` on Windows Python; flags list for new episodes) and sends Jim the open questions in ONE message (page scans linked).
3. Repeat until no BLOCKER. Claude reports READY with: runtime estimate (words / 137 EN, / 119 PL wpm + ~100 s overhead), GPU hours (TTS ~0.5x real time of audio incl. retries, Ditto ~2.8x), working titles, assumptions made.
4. Jim says go. The go-ahead authorizes the full run including TTS, Ditto, video, subtitles and packaging into `Final\Episode-NN\`.

## Phase 2: Autonomous run (stages in order; each stage = one chained script, no manual gaps)
| # | Stage | Done when | On failure |
|--:|-------|-----------|------------|
| 1 | TTS EN + PL (`drive2.py`) and paced concat | all chunks ok, manifest | retry rounds; chunks failing only on first word are accepted by hand and listed in the report (they need Jim's ear); persistent failures: respell/lead-in variants, then escalate |
| 2 | Ditto lipsync (`run_ditto2.ps1 EP VER LANG`) | all segments written | resume (finished segments are skipped) |
| 3 | Page alignment, config `episodes\NN.json`, compositor chunks, audio, concat, mux | `check_episode.py N composite` passes | rebuild the failing chunk |
| 4 | Subtitles (from SCRIPT text, with real "I"), description, README, Final folder | `check_episode.py N subs package` passes | |
| 5 | Storyboard times (`tools\fill_storyboard_times.py N`), Tracker row, NOTES line | | |
Final report to Jim: what was built, accepted-by-hand items needing a listen, assumptions, open rights items.

## Phase 3: Keeping Claude in a turn (the reliability mechanism)
Claude does NOT wake up when a job finishes. So, whenever work is running unattended:
- Claude arms a time-based check-in (`send_later`, about every 20 min) BEFORE ending any turn, and says when the next one is. If no check-in is armed, Claude must not say work "will proceed".
- Each check-in: read the stage logs (`lab\epNN_run.log`, `ditto_epN_*.log`), post a one-line status, retry/fix a failed or stalled stage, start the next stage if the previous one finished, and re-arm. Stop only when the episode is packaged or a decision needs Jim.
- Stage scripts are chained so finishing one starts the next; the check-in is the safety net, not the engine. Logs are read with shared access ([IO.File]::ReadAllText) because the writers hold them open.
- If the computer sleeps or the desktop app closes, a check-in finds the job stopped and reports it.

Note: anything that must outlive a turn runs as a detached WINDOWS process (Start-Process powershell -File ...). Processes started from device_bash (Linux VM) die when that call ends. Compositor: `lab\video\ep1\run_ep_video.ps1 -EP N -VER vX -L en|pl` (python env `ditto`).

## Known automation gaps (to close while finishing Ep2; until then Phase 2 stages 3-4 need Claude's hands-on work)
- `episodes\NN.json` is still written per episode (image placement, music cues, closeups, pauses). Needed: a config generator with defaults (images at their dates, music cycle from the Ep1 cue map, closeups only where flagged), reviewed by Jim after the first overnight build.
- `gen_subs.py` is Ep1-specific; generalize with EP argument.
- Name clips for the EN voice (`out\names`) exist only for Ep1-2 names; new names need clips or respellings (preflight should list new proper names).
- Flag review (`prep-PL-flags`) exists for Ep2-5 only; later episodes need the same list generated before preflight.
