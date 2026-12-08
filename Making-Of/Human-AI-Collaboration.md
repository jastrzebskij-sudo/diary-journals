# Human-AI collaboration: the showcase analysis

Purpose: to support a making-of video that is honest about what Claude (an AI agent), Jim (the human) and ordinary tooling each did. Every claim cites a row in Timeline.csv or a source file. Claims about "who" follow the provenance rule: Claude's suggestions are not decisions unless Jim committed.

## 1. Division of labour

### Jim (human)
- Family knowledge and purpose: the grandfather, the gift, the audience (mother, aunt, cousins, Ron Sr. for English per chat "Project plan review"). Discovered that notebook 2 had never been transcribed (2026-11-07).
- Taste and ear: chose the narrator voice, Ditto variant C, portrait, music levels (five successive cuts), pause model, every name pronunciation (388 entries), the lead-in "kh" click and stray sounds by listening.
- Reading handwriting and scans: located page and photo positions, supplied corrections to typed text; wrote that handwritten page numbers do not match typed numbering (dates are the key). Proofreading of notebook 2 is still ahead (January).
- Rights judgement: non-commercial rule; no outreach to museums without his go; accepted risk on Ep2 intro; chose public-domain music.
- Process rules and deadlines: two-failures-stop rule, scoped folders, three review gates, page-aligned boundaries, "transcribe as written, errors included", premiere scope, soft 15 Dec and hard 24 Dec.
- Fidelity calls: kept the grandfather's wrong weekdays and the doubled "panna panna".

### Claude (AI)
- Orchestration: ran three workstreams, chains of unattended jobs, status checks and watchdog messages.
- Code: about 45,000 lines of scripts (see section 3), normalizers, concat and pacing engine, compositor, dashboard, flow-file generators.
- Research: model screens (licences, language support), archival and music sourcing with licence evidence, media plans via six agents, terminology research (with AI summaries treated as leads).
- Verification loops: Whisper checks on every chunk; whole-chunk omission gate; transcript number read-back; stray scan; check_episode gates (61); byte-identical reproduction tests.
- Documentation: append-only logs, STATUS files, retro tables, Lessons-Learned, Process\ docs.
- Model roles: Fable, Opus and Sonnet were each used on pilot transcription; Sonnet for routine production (Jim's cost plan).

### Tools (no judgement)
- XTTS-v2 then VoxCPM2 (voice), Ditto (lip-sync with head motion), Whisper medium (ASR checks), Morfeusz2 (Polish morphology validation), ffmpeg (assembly and loudness), GFPGAN (portrait restoration), git and robocopy (backup), Windows scheduled/detached processes.
- Tools also failed: Chatterbox garbled Polish; SadTalker failed four times; Wikimedia throttled fetches; the status collector reported "stalled" wrongly.

## 2. Where the AI was strong (with evidence)

- It stopped when told to. Two-failures-stop rule honoured: ssh refused three times, SadTalker four failures, Wikimedia 429s, subagent sign-in (Timeline 2026-11-11). It asked before patching third-party code.
- It reported its own contamination. The Sonnet transcription pass was not blind; Claude flagged it in three files (Timeline 2026-11-11).
- Systematic measurement over opinion. 60-sentence stress test, 9/60 vs 1/60 inserted words; throughput per audio second (2026-11-12/14).
- Reproducible results. Byte-identical audio from the one-command pipeline (2026-11-12); Ep1 finals reproduced byte-for-byte from a config (2026-11-30); v7 audio identical to v6 (2026-11-20).
- Honest status. The code-complete checklist says no video or audio content was reviewed except three scans (2026-11-25).
- Pattern finding in problems. Lead-in word explained the "kh" artifact (2026-11-16); lists and strays later became rules.
- Cheap iteration design. Re-render only the changed chunks (8 of 113 in minutes), anchors to avoid full lipsync redo.

## 3. Metrics (how computed; all read-only)

| Metric | Value | How obtained |
|---|---|---|
| Episodes released as FINAL | 2 of 19 (Ep1 and Ep2); Ep2 v11 is a candidate | Episodes\*\FINAL folders |
| Audio duration of released episodes | Ep1 EN 21:34 + PL 19:27 (41 min); Ep2 v7 EN 23:47 + PL 20:52 (45 min) ; about 1.4 h total | NOTES.md figures (not re-measured) |
| Chunks (Ep1) | EN 139 (+14 caption chunks); PL 113 | LAB-LOG.md; HANDOFF files |
| Chunks (Ep2) | EN 127; PL 104 | NOTES.md 2026-12-02 |
| Iterations per episode | Ep1: candidate videos v1 to v8 in 6 days (11-25 to 11-30) after audio v1 to v7; Ep2: audio versions v1 to v11 over 7 days; 4 review rounds after first build | NOTES.md; audio manifest timestamps; Episode-02_retro.md |
| Review rounds | Ep2: 4; Jim-caught issues 7; gate-caught 0 | Series-Retro-Log.md |
| Scripts and tooling code | about 45,000 lines: tools\ 5,467 (80 files), lab\ 38,727 (346 files), pipeline\ 919 (older v0) | read-only line count by PowerShell, excluding envs/ditto-talkinghead/hf/pycache/.bak. NOT audited for vendored or generated code; treat as an upper bound |
| Git history | 34 commits 2026-11-11 to 2026-11-16; none after (later work is in NAS and brokkr backups) | git log |
| Pronunciation lexicon | 388 entries; 708 clips | LAB-LOG.md |
| Notebook 2 draft | 87 pages; about 18,300 words (computed from RUNLOG-A batch sums) | RUNLOG-A.md |
| Chat sessions found | 18 claude.ai chats between 2026-10-07 and 2026-11-20 (one, Amazon Polly, of low relevance); Claude Code sessions after 11-20 are not searchable | recent_chats |
| Compute per audio second (Ep1 era) | XTTS 1.86 s; Whisper pick 8.35 s; Ditto 2.4 to 3.3 s; VoxCPM2 about 1.5 s | RUNLOG-C.md; LAB-LOG.md |
| Token use | weekly allocation 78 percent (11-16), 85 percent (11-18), 93-94 percent (11-19); no exact token totals recorded | MAKING-OF-LOG.md; JIM-TODO-2026-11-19.md |
| Human listening effort | not recorded as hours (gap) | |

## 4. Counter-evidence to common misconceptions

| Misconception | What the record shows | Evidence |
|---|---|---|
| "AI just generates things." | The generation step was the cheapest part. Most effort went into checking, measuring, logging and reproducing; ASR scoring on every chunk, gates, byte-identity tests. | RUNLOG-C 2026-11-12; PRODUCTION-SPEC.md; Timeline rows tagged tooling |
| "AI cannot verify its own work." | It can verify what a script can measure (words, tails, durations, hashes) and it did, but it cannot hear: Whisper normalises glitches and missed strays; Jim's ear found them. So verification needs the right instrument, and for audio that instrument was a human. | Lessons-Learned.md 2026-12-08; LAB-LOG.md |
| "AI replaces the human." | Every taste decision, every name pronunciation, all rights calls and the family knowledge were Jim's; 52 of 166 timeline rows are decisions and 68 are Jim's. The AI could not hear the defects it needed to fix. | Timeline.csv; Decisions.md |
| "AI work is not reproducible." | Pipeline reproduced audio byte-identically; Ep1 finals rebuilt byte-for-byte from config; spec states a reproducibility contract. Counterpoint: model sampling is seeded, not guaranteed across hardware. | RUNLOG-C.md; NOTES.md 2026-11-30 |
| "AI hides its mistakes." | Claude logged its own: base64 waste, contaminated pass, wrong tool claim, wrong count. It also made them: the 5-vs-78 miscount shows it can under-measure until the whole population is counted. | Timeline.csv ai-error rows |
| "You just prompt and it is done." | 4 review rounds for Ep2; 8 candidate versions for Ep1 audio-video; 11 audio versions for Ep2. | Timeline; Episode-02_retro.md |
| "AI knows the facts." | AI summaries of Polish military abbreviations were invented; Claude treated them as leads and used real glossaries; Jim looked up names by hand where databases blocked the agent. | LAB-LOG.md 2026-11-16; MAKING-OF.md ch.10 |

## 5. Where the AI was weak (honest section)

- It assumed instead of checking (typed vs handwritten text; Python version; tool availability) and was corrected by Jim or its own later check.
- It under-counted: "5 chunks" versus 44 PL + 31 EN (+3 Ep3); and it fixed the stray sound twice (11-16 and 12-08) because a rule was lost on one code path.
- It could not hear: tone, clicks, pops, strays. Its metrics (pitch SD) pointed the wrong way once.
- Tool-chain slips: BOM in JSON twice, wrong Python environment, a failed regeneration followed by an in-place clear that wiped Jim's notes (saved by a snapshot), two GPU jobs at once, background processes dying.
- Process stress: its status reports went stale, hence a dashboard; the dashboard itself was wrong at first ("stalled" while Ditto ran).
- Misreads of intent: Ep1 uncut declared complete then cut; the series scope (19 episodes cover notebook 1 only) needed an explicit correction.

## 6. Limits and cautions for the video

- Provenance: the log files are mostly written by Claude about its own work. They are self-reports. Where a number matters (counts, hours), confirm against raw logs or files before showing it.
- Selection: documents mention failures more than uneventful successes; the timeline may overstate the proportion of problems.
- Missing evidence: Jim's listening time, token totals, the English translation origin, the early August to October period, Claude Code session transcripts after 2026-11-20, and 2026-11-21 to 11-24.
- Attribution: "Claude" spans several models (Fable, Opus, Sonnet 5.5 by configured ids) and sessions; the record often does not say which model did a given task.
- Consent: the grandfather's likeness is animated and his voice is synthetic (a blend, not a recording of him). The making-of should disclose this. The Ep2 intro uses uncleared media accepted by Jim (Rights-Register.md).
- Do not present as proven: the quality ratings; they rest on Jim's ear and are not blind-tested.
- Metrics: lines of code are an upper bound; audio durations are from notes, not re-measured.
