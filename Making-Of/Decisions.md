# Decisions (curated)

Only decisions that Jim committed to (or that were set by a documented gate) are listed as decisions. Suggestions by Claude that Jim did not commit to are in the last section. Sources are relative to D:\Claude\Projects\Diary. Full dated list with reasons: Episodes\_series\Decision-Log.md (from 2026-12-05).

| Date | Decision | Decided by | Alternatives | Reason | What it changed | Source |
|---|---|---|---|---|---|---|
| 2026-10-30 | One audio file per entry/page; assemble with ffmpeg | Jim (on Claude's advice) | One long voiceover synced by hand | Automatic sync; re-render only changed pieces | Chunk-based pipeline | chat: Synchronizing Polish diary voiceover with slideshow |
| 2026-11-07 | Christmas gift; soft 15 Dec; hard 24 Dec; personal and non-commercial | Jim | Public release | Family gift | Licence tolerance (non-commercial models and images) | Vision.md |
| 2026-11-07 | Release in two waves; notebook 2 later | Jim | Wait for all | Notebook 2 untranscribed | Scope split | chat: Diary project state documentation |
| 2026-11-11 | Lettered workstreams A/B/C with append-only logs and a two-failures stop rule | Jim | One long chat | Parallelism; reviewable logs | All later process | NOTES.md |
| 2026-11-11 | Narrator: Kumar65/Ilkin35 80% + Damien Black 20%, deepened 1.0 semitone | Jim | Built-in baritones; deeper variants | Jim's ear | PL voice recipe | NOTES.md; RUNLOG-C.md |
| 2026-11-12 | Keep sentence-level chunks | Jim | Unchunked paragraphs | Drift and truncation tested | Chunk pipeline | RUNLOG-C.md |
| 2026-11-12 | EN: same latent without deepen; PL deepened plus tempo 1.05 | Jim | One recipe for both | EN sounded synthetic when deepened | Two recipes | NOTES.md |
| 2026-11-12 | Strictly non-commercial; credit every image; no outreach without Jim | Jim | Contact archives for permission | Low risk; control | Credits.md; Outreach-template (unsent) | NOTES.md |
| 2026-11-13 | Ep1 opens with newsreel (event-first) | Jim | Journal-first opening | Stronger start | Opener work | Vision.md |
| 2026-11-14 | Different models per language allowed; lab to find better TTS and avatar | Jim | Stay with XTTS and SadTalker | Artifacts | VoxCPM2, Ditto adopted | LAB-LOG.md |
| 2026-11-14 | Ditto variant C (100 steps) | Jim | A (neutral); B (sad) | Best lip sync with head motion | Avatar recipe | LAB-LOG.md |
| 2026-11-15 | VoxCPM2 ultimate cloning for both languages; English via Polish reference | Jim | Style prompts; separate EN voice | Consistent tone; liked the accent | Voice recipe | LAB-LOG.md |
| 2026-11-15 | Feathered oval portrait; Ditto replaces mouth-only lip animation | Jim | Square panel | Head mobility | Layout | LAB-LOG.md |
| 2026-11-15 | Per-name pronunciation lexicon chosen by ear | Jim | One global rule | Mixed results per name | lexicon_names.json | LAB-LOG.md |
| 2026-11-16 | Emotion cues parked | Jim | Per-scene tone cues | Little audible gain; artifacts | Faithful voice plus period FX | LAB-LOG.md |
| 2026-11-16 | Younger portrait only | Jim | Older portrait | Gaze and eye movement | Avatar source | LAB-LOG.md |
| 2026-11-19 | Pause model: unit 0.4 s; comma 1; period 2; paragraph 3 | Jim | Fixed gaps | Jim's listening | concat_paced.py; episodes longer | LAB-LOG.md; JIM-TODO-2026-11-19.md |
| 2026-11-19 | Splice Polish voice's reading of Pisulewski into English | Jim | More respellings | Respelling failed | Name clips | JIM-TODO-2026-11-19.md |
| 2026-11-20 | Restored portrait C as avatar source | Jim | Original; GFPGAN 0.5 | Sharper; matches uniform | Avatar | LAB-LOG.md |
| 2026-11-25 | Public-domain Kalinka 1910; music bed ducked; music-only beats | Jim | Alexandrov recording (no rights statement) | Rights clarity | Music pipeline | NOTES.md |
| 2026-11-25 | Journal-only scenes where no original imagery exists | Jim | Stand-in images | Honesty | Asset policy | NOTES.md |
| 2026-11-30 | Ep1 re-cut after summary sign-off | Jim | Keep uncut | Episode length | Ep1 final EN 21:34 PL 19:27 | NOTES.md |
| 2026-11-30 | 19 episodes of about Ep1 length | Jim | 16 longer episodes | Viewing length | partition.json | NOTES.md |
| 2026-12-01 | Captions narrated; every date spoken; empty dates "No entry" | Jim | Skip captions and empty dates | Complete faithful reading | Generator defaults | NOTES.md |
| 2026-12-01 | Page-aligned episode boundaries | Jim | Mid-entry cuts | Cleaner continuity | Repartition 12-02 | NOTES.md |
| 2026-12-03 | Ep2 intro uses uncleared radio and clipping; comply on request | Jim | Find cleared media | Non-monetized gift; low risk | Rights-Register.md | Rights-Register.md |
| 2026-12-05 | Ep2 "a thousand men" in EN to match PL | Jim | Ten hundred | Match PL | v10 | NOTES.md |
| 2026-12-06 | EN spells out numbers and dates; times as written | Jim | Digits | TTS misreads digits | EN text rules | Decision-Log.md |
| 2026-12-06 | Plain Polish personal names in EN; respell places | Jim | Respell all | Names read better unmodified | EN lexicon use | Decision-Log.md |
| 2026-12-07 | Three review gates (text, audio, video) | Jim + Claude | Review by watching video | Most corrections were audio | Process | Decision-Log.md |
| 2026-12-07 | Weekday labels kept as written, even if wrong | Jim | Correct to calendar | Be true to the grandfather | Ep3 text | NOTES.md |
| 2026-12-07 | All production stays on loki for now | Jim | Offload to brokkr | Revisit after first batch | Compute plan | NOTES.md |
| 2026-12-08 | One GPU job at a time | Claude rule, accepted | Parallel jobs | VRAM thrash | Chain scripts | Lessons-Learned.md |
| 2026-12-08 | Honest making-of record maintained after each session | Jim | None | Showcase honesty | This folder | NOTES.md |

## Suggestions by Claude that were not committed (or outcome unknown)

- Plan XTTS to ElevenLabs trade-off (2026-10-30): Jim went local; reason not recorded.
- Pitch and rate stats favouring style prompts (2026-11-14): overridden by Jim's ear.
- Exclude models and envs from backup (2026-11-15): accepted.
- Reading older text pages with scripts only (2026-11-07 cost plan): adopted in practice.
- Outreach emails to archives: drafted 2026-11-12, never sent without Jim's go.

## Reversals worth telling

- Ep1: uncut v8 declared complete then shortened the same day (2026-11-30).
- Premiere scope Ep1-4 became Ep1-5 (2026-12-01).
- EN names: respell all (11-15) became plain names with respelled places (12-06).
- Cloned-voice design: "deepened" vs undeepened differs by language (11-12).
