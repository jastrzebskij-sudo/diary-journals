# Making Of: outline for the supplement episode (living document)

Started 2026-11-17. Source: Jim's brief plus the project record (NOTES, STATUS-A/B/C, RUNLOG-A/B/C, LAB-LOG, PIPELINE-SPEC, Vision, Credits, sources-directory, prompts/, storyboards).
Status: **outline v0.** Built to be extended as production proceeds. Not part of the numbered episodes; off the Christmas critical path (Vision.md).

> **Legend.** ⚠ = my inference or a gap in the record, for Jim to confirm. 🎬 = suggested on-screen material (capture while it exists). 📁 = where the evidence lives.
> **Open framing questions (Vision.md, still undecided):** language(s); audience (family only vs public); release timing; length; narrator (Jim, the grandfather voice, or both).

---

## 0. Proposed shape of the episode

| Act | Chapter | Rough share |
|---|---|---|
| I. The idea | 1 Idea, 2 Starting materials, 3 Vision | ~20% |
| II. First build | 4 Structure, 5 First tools and pipeline, 6 First lessons | ~20% |
| III. The pivot | 7 Model switch, 8 Pronunciation toolchain, 9 New pipeline and the 4080 | ~25% |
| IV. The craft | 10 Research agents, 11 Rights, 12 Backup and docs, 13 Notebook 2 and OCR | ~15% |
| V. Working with Claude | 14 Collaboration, 15 Cost, 16 QA loops, 17 Mistakes | ~15% |
| Coda | 18 Results, what is left, what it was for | ~5% |

⚠ Proportions are a guess. The most visual, demonstrable material is chapters 6-9 and 16 (before/after audio and faces), so that is where the runtime would naturally go.

---

## 1. The fundamental idea
- Turn grandfather Stefan Pisulewski's WWII diary into a narrated, bilingual (Polish and English) YouTube series, as a **Christmas 2026 gift for the family**. Documentary tone, but sentimental (Vision.md).
- His voice is "read" by synthetic narration; his animated face appears sparingly; archival imagery carries the story.
- Hard constraints from day one: strictly **personal, educational, non-commercial**; soft deadline 2026-12-15, hard 2026-12-24.
- Why it is a Claude story: one person, two home machines, a few weeks, and an AI agent doing the building under supervision.
- 🎬 Family photo of Stefan; the first page of a notebook; a title card.

## 2. The starting materials, and how they were transformed
**What existed**
- Two handwritten notebooks (blue ink, yellowed grid paper, dated entries, some glued-in photos and clippings), scanned: `Images\Notebooks\1` and `\2`.
- A typed Polish transcription of **notebook 1 only**, made by Jim's uncle ("Spisane z dwóch zeszytów"), 195 pages, Sept 1939 - Jan 1942. 📁 `Diary-PL*.txt`, `Text\PL`, `Text\EN`.
- Notebook 2 (87 scans, Feb - Dec 1942) was **never transcribed**: discovered during Vision planning on 2026-11-07, and it reshaped the release plan.
- Page numbers in the typed text do not match the notebook pages; **dates are the cross-reference**.
- ⚠ The English translation exists page by page (`Text\EN`, `Diary-EN*.txt`); the record I read does not say how or when it was produced. Fill in. EN runs ~28% longer than PL.

**Transformations**
1. Typed text → page files, PL and EN, plus "orig / flowed / final" text variants. 📁 `Diary-PL-orig.txt`, `-flowed.txt`, `Diary-PL.txt`.
2. Text → **19 episodes** (first 16, re-scoped on 2026-11-30 to ~20 min each) split at dated entries (so PL and EN cover identical entries), with page counts, runtime estimates and "notable page" tables. 📁 `Storyboards\00-Series-Overview.md`.
3. Episode scripts reflowed for TTS (`script-PL-tts-reflowed.txt`); first numbers/abbreviation spell-out trial on Ep1. The prep report counted **1,895 digit tokens and 571 abbreviations** across the series. 📁 `TTS-Prep-Report.md`.
4. The typed text became the *spoken* source; the handwritten scans became the *on-screen* journal (decided: it need not be readable, since the text is spoken).
5. Later: three text forms per chunk: **source** (verbatim, never edited), **caption** (orthography corrected), **spoken** (what the voice reads). 📁 PIPELINE-SPEC D1.

## 3. Initial vision for the finished product
📁 `Vision.md` (living). Capture the evolution, not just the final form.
- Greyscale/sepia, grain and flicker; matching period treatment on the voice.
- Episode shape: face fades in → journal page → lip-synced speech over the page as it pans → **landmarks** (image or clip fades in) → **major events** take the full frame with archival audio/music as a breath between voice segments → fade, return.
- Moving division, not a fixed 50/50. Archival imagery predominates; the face is sparing.
- Early idea of "dual imagery": page plus period photo together, not a cutaway (Series Overview).
- Release plan: Eps 1-4 at Christmas (ends on the Fall of France as a cliffhanger), Eps 5-16 weekly from January, notebook 2 afterwards, finale last (anthem, Chopin nocturne, family slideshow moving from sepia to colour).
- Evolution worth telling: Ep1 became **event-first** (newsreel of the invasion, then the face opening), decided 2026-11-13; layout moved from a face panel beside the page to a **feathered oval portrait** over imagery (2026-11-13/15).

## 4. The initial structured approach (episodes, scenes, annotations)
- **Level 1, storyboard** per episode: page table (words per page, first line) and "notable pages" with approximate timestamps and suggested imagery. 📁 `Storyboards\Episode-NN-storyboard.md`.
- A useful catch: the Ep2 storyboard said "no landmarks"; reading the script found 12 datable events. The keyword/length filter had been missing most of Book 1 and 2, so the notable-page pass was redone by reading, not scanning.
- **Level 2, enriched scene plan** (Eps 1-4): a table per scene with *scene id, pages, starts-at words, purpose, staging (face on/off), landmark/asset ids, fallback, transition out, audio notes*, plus a pronunciation watchlist, asset gaps and max five questions for Jim. Produced by a **sub-agent prompt** (`prompts\storyboard-enrich.md`, run on the cheaper model, minimal context, "do not view images"). 📁 `Storyboards\enriched\`, `Archival-Images\epNN\landmarks.md` (ids like E1-L4).
- **Level 3, machine spec** (designed, `episode.yaml`): scenes typed narration/landmark/interlude/outro, chunk ranges with exact cover, face and journal settings, overlay, transition, assets with fallbacks. 📁 PIPELINE-SPEC §4.2. ⚠ Check how much of this was actually built beyond the design.
- Rules that survived: scenes cover the text exactly once; **no hard cuts** (dissolve 1.0 s default, fade through black for major events); missing imagery never blocks a build (every landmark has a fallback).
- **Voice cues:** the early plan included per-scene emotion/tone cues. Tested 2026-11-16: little audible difference, more artifacts, one cue read aloud, another shifted the accent. **Parked**; default is a faithful voice plus period FX. Good "what didn't work" segment.
- 🎬 One storyboard table → its enriched scene table → the finished scene.

## 5. Initial tools, models and pipeline design
**Models and tools first tried**
- Narration: **XTTS-v2** (Coqui, non-commercial licence) on brokkr (2× GTX 1080 Ti); narrator as a blend of built-in/cloned voices (Kumar 65 / Ilkin 35). Before that, Edge-TTS (Polish Marek voice) as a placeholder; the plan had also flagged "check Edge voices before paying for ElevenLabs."
- Face: **SadTalker** (shortlist: SadTalker primary, LivePortrait fallback, from earlier HomeLab research). Needed a compatibility shim and a one-line patch of third-party code, approved by Jim.
- QA: **Whisper** (medium) transcribing every rendered take.
- Assembly: `c_assemble.py` (ffmpeg): sepia, grain, flicker, moving division, title crossfade, `--jx` to keep the face off the handwriting.
- Voice-design experiments: lower-pitch candidates (Jim wanted a deeper baritone), measured F0, blends, post-filtered variants, all chosen **by Jim's ear**. Final recipe 2026-11-12: blend 80/20 with Damien Black, deepen −1.0 semitone, bass +2 dB, PL tempo ×1.05.

**Initial pipeline design (aimed at repeatability)**
- Requirements R1-R16 from Jim: conserve tokens (scripts and local compute by default), keep every intermediate, resilient to outages and power loss, monitorable without interrupting work, CI/CD-style "one run builds an episode", validate on a small sample first, no hard cuts.
- Stages S0-S12: intake/freeze → staging → preflight lint → audio render and pick → audio gate → face segments → asset resolve → scene clips → compose → captions → package → review → publish.
- Design features: content-keyed artifacts (same inputs = same file, only changed pieces rebuild), append-only ledger, locks, STOP files, resumable runs, a single episode.yaml, frozen "recipes", orchestrator on brokkr (`pipeline\orch.py`).
- ⚠ The 2026-11-16 note marks this spec **superseded** by the new stack (see ch. 9). Tell it as: the *architecture ideas* (frozen texts, ledger, content keys, resume, lint) survived; the *components* changed.
- 📁 `PIPELINE-SPEC.md`, `README-C-pipeline.md`, `pipeline\README-v0.md`.

## 6. First lessons: numbers, dates, abbreviations, names
**Polish**
- Digits, abbreviations and dates in a diary are dense (see counts in ch. 2). Spell-out must respect **case agreement** in Polish: ordinals, "1 luty" vs "pierwszego lutego", times ("22³⁰"), unit numbers, "pod dow." → "pod dowództwem", "baon" → "batalion", roman numerals, slash dates ending in "roku".
- A per-episode **flag list** for Jim (e.g., stray page numbers, "kpł." = kapitan or kapłan?, how to narrate gaps and photo captions). 📁 `Episodes\prep-PL-flags-ep2-4.md`.
- XTTS limits: 224 (PL) / 250 (EN) characters per chunk; whole paragraphs truncate or drift in pace, so **sentence-level chunks** were kept (Jim rejected unchunked).
- XTTS quirk: **trailing gibberish** on chunk ends (the "Otwock" problem: an extra "com-tee" after a rare-name-final sentence), so: multiple takes with seeds, Whisper check, reject extra trailing words, merge a rare-name sentence with the next.

**English voice and Polish names**
- The English voice read Polish surnames like an English speaker seeing them in print; French towns got worse ("Orange" read as the colour).
- Early fix: guessed respellings file (`c_tts_names_en.txt`), explicitly "Jim's ear decides."
- 🎬 Side-by-side clips: plain vs respelled name.

**Measured facts (usable on screen)**
- EN narration of the same page ran 67 s vs PL 85 s (EN ~20% faster); EN text is ~28% longer, so lengths differ by language.
- Early throughput: XTTS ~1.9 s and Whisper pick ~8 s per audio second at 8 takes (Whisper ≈ 80% of compute); a naive Ep1-4 projection was ~15 h PL / ~13 h EN.

## 7. The switch of AI models for better output
📁 `LAB-LOG.md` (started 2026-11-14). Goal: audio without XTTS artifacts and an avatar that moves more than the mouth.
- Screen of candidates (language support and licence checked first): XTTS (baseline), Chatterbox Multilingual, Fish Audio S2, Voxtral, Qwen3-TTS, MOSS-TTS, **VoxCPM2**, others.
- Same 11 PL and 9 EN sentences, fixed seed, Whisper scoring:
  - Chatterbox: fine in English, **poor in Polish** (mangled ł/ą/ę words). Ruled out for PL.
  - MOSS: workable but the most fragile install (~2 h of dependency fiddling).
  - **VoxCPM2** (Apache-2.0): zero inserted words and zero trailing gibberish on the test set.
- Stress test, 60 Polish sentences: XTTS inserted extra words in **9/60**, VoxCPM2 in **1/60** (and XTTS showed trailing junk on 19/60). The "clean" counts were similar only because Whisper formats numbers differently. The *artifact metric* was the difference. Whisper cannot hear clicks or tone, so **Jim's listening stayed the arbiter**.
- Cost: VoxCPM2 is slower per take, but needs ~1-3 takes instead of 8 + ASR pick + tail trim.
- Talking head: mouth-only animation and SadTalker replaced by **Ditto** (Apache-2.0). Jim's pick: 100 sampling steps (variant C), best lip sync with head movement. Older portrait rejected (gaze off-axis); **younger portrait** (WA0003) only; oval soft mask preferred over a square crop; full-time face on screen feasible (~2.7× real time).
- Voice decision: use VoxCPM2 "ultimate cloning" (reference clip + its transcript) for **both languages**. Jim liked English read through the Polish-voice reference (a Polish-accented English that sounds like the grandfather). Different models per language had been explicitly allowed.
- 🎬 The same sentence from XTTS (with the trailing artifact) and from VoxCPM2; the Ditto variants A/B/C; old lip-animation vs Ditto.

## 8. Decisions and tooling built to beat the pronunciation problems
- **Polish normalizer**: `pl_text.py` + `pl_num.py` (abbreviations, numbers, dates with case agreement), validated with **Morfeusz2** (92.7% agreement; eight case fixes found by it). `en_text.py` for English. Source text is never edited; changes flow through a frozen-job `retext.py` comparison.
- **Lexicon**: 388 inventoried names (258 surnames incl. variants, 43 given names, 19 Polish towns, 68 foreign places) with **708 audition clips** (diacritics form vs phonetic respelling), reviewed on listening pages; Jim's picks became `lexicon_names.json`. Per-name results differ (sometimes diacritics, sometimes phonetic; for French towns, respelling always won). Applies to TTS input only, never displayed text. Orange needs a context mark.
- **The "kh" artifact**: an audible click at chunk starts, worst before awkward consonant clusters. Detectors (Whisper timestamps, energy) failed. The fix was behavioural: give every chunk a **lead-in word ("Tak.")** and cut it at the gap midpoint. Jim: "sounds perfect." Great anecdote of method over model.
- **Date-only lines**: a chunk containing only a date made the model keep producing non-speech afterwards (3.7 s of suspense-like tone). Fix: fold date-only lines into the next entry; automatic tail check flags >1 s after the last word.
- **Tone consistency**: pitch/rate statistics said one thing, Jim's ear another. Lesson: **metrics don't capture perceived tone.** Ultimate cloning won by ear.
- **Failed chunks leave audible cut-offs** if silently dropped; Whisper first-word mismatches on respelled names are usually false alarms, so excluded chunks are listed for ear decisions.
- Other resolved cases: Chelm → "Helm", Otwock → "Otfotsk", PZL → "Pe Zet El", "Ste Cecile" → "Sainte/Saint Cecile", hymn titles and parentheticals garbling a chunk (fixed with a lexicon entry), empty-day date lists kept (Jim likes the idle time).
- **Period FX** presets (`period_fx.py`): L (barracks/safety), M (travel/outdoors), H reserved; also taming the baritone's bassiness.
- ⚠ Photo-caption rule: show the photo while it's spoken; omit the caption if the photo is missing.
- 🎬 Before/after: raw VoxCPM2 → normalizer → lexicon → lead-in → period FX.

## 9. New pipeline and the move to the 4080
- Primary compute is now **loki (RTX 4080 SUPER 16 GB)**. Stack: VoxCPM2 (TTS) + Ditto C (face) + Whisper medium (QA) + period FX + Polish/English normalizers; envs under `D:\AI\envs`, models cache `D:\AI\hf`.
- **brokkr** (2× GTX 1080 Ti, Pascal) stays a usable TTS lane: VoxCPM2 ran at 1.77 s per audio second vs ~1.5 on loki, and held its quality scores.
- Speeds to quote: Ditto ~2.1-2.8× real time depending on setting; VoxCPM2 ~1.5×; a 13-min episode's TTS ≈ 20 min (est. in the lab log).
- Setup friction (honest section): CPU-only torch pulled by default, a missing watermarker dependency, Python 3.12 link issues, a broken audio backend, no MSVC for a Cython blend (patched with numpy, then Build Tools installed), no ffmpeg on loki (winget). Roughly "25 min for one model, 2 h for the worst."
- Status at the time of writing (2026-11-16): **Ep1 Polish audio v3 locked**, 113 chunks, 21.6 min, pending Jim's full listen on 2026-11-17. English rebuild waits on Jim's picks (hymn, G-RZ names). Ep1 composition (shot list, maps, newsreel opener) started.
- ⚠ Date the switch actually became "primary" is inferred from the lab log (2026-11-14); verify.
- 🎬 Hardware photo/diagram of loki and brokkr; a timing bar chart XTTS vs VoxCPM2.

## 10. Background research agents (archival images, maps, video, terminology)
**Workstream B (Notebook 1 only)**
- Tools: contact-sheet builders to find glued-in clippings without opening every scan; Commons category/search scripts; manifests; per-episode `landmarks.md`; `b_fetch.py` (stdlib-only, descriptive User-Agent, 20-30 s pacing, daily cap of 40, STOP file, pause on 429/503).
- Obstacles: Wikimedia **429 throttling**, proxy blocks, thumbnails served from an unallowlisted host (6 of 18 failed; fixed), IWM robots.txt (collections search disallowed; AI crawlers blocked), NARA/LoC API limits, WebFetch blocked on some sites. Method that worked: manual item pages in a browser at human pace.
- Result by 2026-11-12: ~65 external images on disk, 38/38 queued downloads succeeded; still no candidates for several landmarks (e.g., sandbagged Paris, Romanian crossing, Chełm/Łuck raids).
- Sources directory in three tiers (open / permission needed / restricted-commercial). 📁 `Archival-Images\sources-directory.md`, `review-notes.md`.
- A process flag worth telling: tracker said images "sourced = TRUE" while coverage was 3/9, 1/2, 1/4. Jim's response was a new **coverage column** instead of overwriting flags.

**Research-B2 (Ep1 composition research, Assets\Diary\research-B2)**
- Maps catalog (38 rows, ~25 for Ep1), events-by-date (32 Ep1 events), media key M1-M21, three newsreel clips on disk (Universal 803, 807; USHMM War Dept bulletin), sources ledger. 📁 `research-B2\`.
- Research lessons: **Google AI Overviews are leads only** (invented abbreviations and a capitalization rule); real sources are glossaries and rank lists; some databases (e.g., the Krzystka list) the agent couldn't open, so Jim looked up names by hand.
- ⚠ I did not open research-B2 itself; this chapter should be checked against it.

## 11. Citation, permission and licence considerations
**Archival material**
- Rule: every image carries its original credit and licence; credits go in the videos **and** descriptions. 📁 `Credits.md` (copy-ready description block), `Archival-Images\credits.csv`, `tools\b_credits.py`. At 2026-11-12, 50 images listed, 17 still "verify".
- Licence notes: Bundesarchiv on Commons is CC BY-SA 3.0 de (credit + share-alike; matters if ever monetized); **IWM** Non-Commercial Licence (low-res only, exact attribution text, "share and reuse" items only, keep videos non-monetized); NAC (Polish National Digital Archive) rights vary by fonds; ECPAD needs a licence for commercial use; paid agencies used only to *identify* images.
- Permission requests: `Outreach-template.md` (EN + PL draft; French needed for ECPAD), **not sent**; Jim reviews and sends; only after free-source search and in one batched round.
- Open: West Point atlas map licence (USMA), Jim's policy on Commons "public domain" labels, hand-checking IWM items.
- Operating rule: Claude never contacted institutions or scraped restricted sites without Jim's go.

**AI models**
- XTTS-v2: Coqui CPML (non-commercial). VoxCPM2: Apache-2.0. Ditto: Apache-2.0. Fish S2: research non-commercial. SadTalker: ⚠ licence not recorded in the files I read.
- Decision: no monetization, which made non-commercial licences and restricted images acceptable; it also forces a clean line if the project ever changes.
- Voice of a real person: ⚠ the narrator is a synthetic blend, not a clone of a family member's recording (confirm before saying so), and the grandfather's face is animated from a family photo. Consider a short on-screen note on AI use for the public cut.
- Edge-TTS placeholder sent one paragraph of text to Microsoft's service, at Jim's request, for exercising the pipeline only.

## 12. Backup, notes and documentation regimen
- **Git** from day one (local, no push until later), `.gitignore` keeps text/scripts/manifests, excludes media and keys; `snapshot` and later **`backup.ps1`**: commit → NAS mirror → brokkr copy → git push, write-only copies, logged. A milestone backup stalled because ~52 GB of re-downloadable models and venvs joined the tree, so they were pruned and excluded.
- **Doc regimen:** lettered workstreams each keep `STATUS-<X>.md` (rewritten at every stop) and `RUNLOG-<X>.md` (append-only), with shared `NOTES.md` (one dated decision per line, tagged by workstream), `LAB-LOG.md` (tests, results, listening notes), `PIPELINE-SPEC.md`, `Vision.md` and a Friday review by an oversight project reading the STATUS files.
- **Prompt convention:** one prompt = one todo; sub-tasks in `*-tasks.md`; cheapest capable model; minimal context; every run logged "for reconstruction, retrospective, and the making-of."
- **`JIM-TODO.html`:** generated checklist for Jim's own tasks, a small, effective hand-off device.
- Earlier coordination layer: the "Hive" (cross-project state/needs/messages), which replaced `_hub/_state`. ⚠ Whether the Hive is still active for Diary isn't clear from the project notes; confirm before featuring it.
- 🎬 Screen capture of the file tree, a STATUS file, a RUNLOG excerpt, the backup log.

## 13. Notebook 2 and the OCR / model comparison
- Scope: 87 scans (1 Feb 1942 camp at km 98 on the Bou Arfa line → Casablanca → Scotland, Dec 1942); first-draft **Polish** transcript plus names/places glossary (91 entries), for Jim's January proofreading. **No translation until proofread.**
- Method: image copies at 1568/1200/900 px, plain and contrast; page-by-page, each page viewed once; **diplomatic transcription** (writer's spelling kept, crossed-out words marked, `[?]` and `[a|b?]` for doubt); rules v1 → v2 after the pilot exposed ambiguities (margins, maps, hyphens). Viewer HTML highlights words where model readings differ.
- Pilot, 6 pages (incl. a torn page and a French newspaper clipping): three models read independently-ish. Self-marked uncertainty on undamaged pages: Fable 1.5%, Opus 1.7%, Sonnet 1.3%. Pairwise word differences 2-6%. The **real accuracy needs Jim's proofreading** (suggested pages 01, 17, 55).
- Honesty point: the Opus pass was blind to Fable; the Sonnet pass was **contaminated** (prior transcripts in context); a later "blind Sonnet" was run in a fresh chat, with its own partial-contamination flag.
- Bulk: Fable "calibration" pass over all 87 pages (6,181 words on pages 50-84b, ~113 uncertain tokens), then a **blind second read** of pages 1-40 for comparison. Gemini raw transcripts are also on disk (`Notebook2\gemini-raw*`); ⚠ the record doesn't say how they were used, so ask Jim.
- Cost control built in: "stop after the first 20 pages and report cost" rule; calibrate before bulk.
- Honest gotchas: reading images with the file tool returned base64 text (≈50k tokens wasted); subagents hit expired sign-in and folder-permission problems; page order for three extra scans is provisional.
- Parked: notebook 2 local-model comparison; proofreading in January.

## 14. Lessons about working with Claude
**Structure that worked**
- Lettered workstreams with a defined scope, allowed folders, forbidden actions, **explicit stop conditions** ("two-failures rule"), and a final report format. Autonomous for hours; Jim reviews at checkpoints.
- Jim as **ear and eye**: Claude proposes candidates, Jim picks (narrator, deepen, tempo, respellings, portrait, layout). Recorded as `DECISION (Jim)` in NOTES.
- Approval tiers: let proceed (fetches, lab runs, ordinary scripts) vs ask first (Docker, ssh keys, deleting, museum emails, third-party code patches, new downloads outside the list).
- Frozen recipes: after approval, no mid-production tweaks.
- Mixed AI roles: Sonnet for routine production, Opus/Fable for judgment and handwriting, sub-agents with minimal context for bounded tasks.
- Brainstorm vs closure: Jim states which a session is, so ideation gets converged.
**Habits that paid off**
- Flag assumptions and extrapolations in the text (⚠ convention is in the spec and logs).
- Pilot on a sample (hard-case set: names, dates, long sentences), then mass production.
- Everything repeatable becomes a script; AI only where judgment is needed.
- Keep long jobs resumable and pollable under tool time limits (~80 s per call).

## 15. Managing cost and token usage
- Jim is on a Claude Pro plan; usage ran tight (about half the weekly allowance gone by Thursday; the weekly allocation was at 78% on 2026-11-16). Response: conservative usage on other projects, short single-purpose chats, heavy compute on unattended scripts, batched feedback.
- Design requirement R1: tokens only for judgment. Whisper QA, normalizers, lint and orchestration run with **zero tokens**; GPU jobs are cheap in tokens.
- Cheap-model-for-bulk, expensive-model-for-judgment; sub-agent prompts with minimal context; "do not view image files" in prompts; calibrate cost before bulk runs; stop thresholds.
- Recorded spend lines in STATUS files (e.g., ~430k tokens for the first pilot, wall-clock noted).
- ⚠ Exact token totals are not in the record; add from usage data if Jim wants a cost slide. 🎬 A simple "where did tokens go" chart is feasible.

## 16. The iterative QA and refinement loops
- **Audio loop:** render takes → Whisper transcript → automatic checks (word errors, inserted/trailing words, pace, tail > 1 s) → ear check on **listening pages** (Web Audio, because the viewer blocked `<audio>` data URLs) → lexicon/normalizer fix → `retext` → re-render only affected chunks.
- Jim logs timestamps ("4:14, 4:29, 5:01 …" "kh"), Claude maps them to chunks, fixes cause, re-renders; **v2b → v3** removed the artifact on 64 chunks.
- **Face loop:** variants A/B/C compared; Jim picked C; long-run test for drift and seams.
- **Pronunciation loop:** per-name three-way audition (plain / diacritics / phonetic).
- **Planned:** per-episode shot list from Whisper timestamps → compose → Jim reviews finished episodes only once, patching by scene.
- Principle: fix the glitched part and reassemble (R2), no repeated whole-episode iterations (R7).

## 17. Mistakes and near-misses (the honest chapter)
- Two background loops ran at once (duplicate runs); an overnight run died on an app update; a loop bug meant no faces overnight; a Whisper false alarm silently dropped a chunk and left an audible cut-off.
- Wrong claim that staging tools were unavailable; a "blind" pass that wasn't blind; reading scans as base64.
- Mixed-up status flags (images "sourced" vs coverage); "Claude Sonnet 5.5" co-author trailer hard-coded in the snapshot script, attributing commits made under other models. (Workstream A flagged it.)
- Metric that misled: pitch/rate stats vs the ear.
- What the fixes had in common: logs, locks, STOP files, frozen jobs, explicit stop rules.

## 18. Results, what's left, why
- Delivered so far: Ep1 PL audio locked (pending Jim's full listen), Ep1 EN waiting on picks, face and period-FX recipes chosen, normalizers and lexicon built, ~65 archival images plus maps/newsreel catalog, notebook 2 draft transcript, backup and doc regimen.
- Still to come at time of writing: Ep1 composition and review, Eps 2-4, English builds, captions/credits on screen, music and archival audio, thumbnails, upload (Jim publishes), January proofreading of notebook 2, finale.
- Ending thought: the series is for family; the Making Of is the explanation of how a few weeks of human decisions plus agent labour produced it. ⚠ Tone and ending to be set by Jim.

---

## Appendix A. Timeline (from the record)
| Date | Event |
|---|---|
| 2026-10-30 | Polish TTS prep: reflowed scripts, Ep1 trial text |
| 2026-11-06/07 | Christmas deadline set; Vision captured; notebook 2 discovered; release plan; "Making of" added |
| 2026-11-11 | Workstreams A (notebook 2 OCR), B (archival), C (pipeline) start; git; SadTalker patched; narrator search |
| 2026-11-12 | Voice recipes locked; unchunked TTS rejected; Whisper QA; B fetch runs and licence research; first full Ep1 overnight run |
| 2026-11-13 | Audit: orchestrator v0, spec v0.3; Ep1 event-first; layout prototypes; scene plans v2 |
| 2026-11-14 | Lab: model bake-off, Ditto, tone and date-chunk artifact |
| 2026-11-15 | Names inventory and lexicon; backup prune; oval layout; English voice decision |
| 2026-11-16 | "kh" fix (lead-in), Polish normalizer + Morfeusz, period FX, Ep1 PL v3 locked pending listen, composition started |
| 2026-11-17 | Jim's full listen planned; this outline started |

## Appendix B. Evidence to capture while it exists (🎬 list)
- Screen recordings: a handwritten page next to its viewer transcript; the notebook 2 viewer with blue disagreement marks; a listening page; a STATUS file and RUNLOG; the file tree; the backup log.
- Audio: Edge-TTS placeholder → early XTTS → trailing-gibberish example → VoxCPM2 → lead-in fix → period FX; English plain vs respelled names; Polish-accented English; emotion-cue failures.
- Video: SadTalker vs Ditto A/B/C; mouth-only animation vs Ditto; oval layout; newsreel opener.
- Stills: storyboard → enriched scene table → frame; credits block.
- Numbers: XTTS 9/60 vs VoxCPM2 1/60; 1,895 numbers and 571 abbreviations; 388 names/708 clips; Morfeusz 92.7%; speed table.

## Appendix C. Open questions for Jim
1. Language(s), audience (family or public), length, and release timing.
2. Who narrates the Making Of: Jim, the grandfather voice, or both?
3. How was the English translation produced (for the "starting materials" chapter)?
4. How were the Gemini transcripts used in notebook 2?
5. Is the Hive still in use for Diary, and should it appear?
6. Include the mistakes chapter in a public cut, or family only?
7. Show tooling on screen at what level (terminal and file names vs high-level graphics)?
8. A short AI-use disclosure for the public cut (voice and face)?

## Appendix D. Working log for this document
- 2026-11-17: v0 outline written from project files. Nothing in `research-B2`, `Episodes\*\audio`, or notebook scans was opened; sections marked ⚠ need checking.
