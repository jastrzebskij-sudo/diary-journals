# PRODUCTION-GUIDE: how Episode 1 was made, and how to make the next one

Written 2026-11-30 after Jim declared Ep1 (EN + PL, build v8) complete. This is the single place for voice, pronunciation, names, numbers, music, visuals, transitions, subtitles and packaging decisions. Where a script and this file disagree, trust the script and fix this file. Deeper TTS plumbing is in `PIPELINE-TTS.md`; decision history is in `NOTES.md`, `LAB-LOG.md`, `MAKING-OF.md`.

Paths: Project = `D:\Claude\Projects\Diary`. Lab = `D:\Claude\Assets\Diary\lab`. Compositor and Ep1 build files = `lab\video\ep1\`. Finished Ep1 = `Final\Episode-01\`. Pre-v8 snapshot = `D:\Claude\Assets\Diary\_backup_2026-11-26`.

> **Scope note (2026-11-30):** Episode 1 was cut to end after the summary's sign-off and the first two captioned photographs (EN sentence 107 / PL 86); the daily entries from 15 December 1939 now open Episode 2, and the whole series was re-scoped to 19 episodes of about Ep1's length (`episodes\partition.json`). Descriptions below of the tears beat, the Christmas Eve reflection, the carol beat and the Chopin Op. 62 outro refer to the uncut v8 episode (`Final\_superseded\Episode-01_v8-full-2026-11-30`); the rules still apply wherever those situations recur.

## 0. Pipeline in one screen
1. Clean EN and PL scripts (`Episodes\NN-...\script-EN.txt`, `script-PL.txt`) from the diary text.
2. Spoken-form normalization (numbers, dates, abbreviations, names) into job files `lab\jobs\epNN_{en,pl}2.json`.
3. VoxCPM2 TTS plus Whisper QA per chunk (`drive2.py`), then paced concat (`concat_paced.py`) giving `out\epNN_{lang}_vN_48k.wav` and `..._manifest.json` (sentence start/end times).
4. Ditto lipsync of the avatar from that wav (`lab\video\epNN_{lang}_vN_ditto_C.mp4`).
5. Compositor `lab\video\ep1\build_episode.py NN LANG MODE` (config `episodes\NN.json`) (journal background, avatar, images, music, titles, credits) renders in 100 s chunks, concatenated and muxed with loudnorm.
6. Subtitles (`gen_subs.py`), description, chapters, packaging into `Final\Episode-NN\`.
The compositor is config-driven; pipeline, artifacts and pass/fail gates are in `PRODUCTION-SPEC.md` (authoritative).

## 1. Voice (locked, Jim)
- TTS: VoxCPM2 "ultimate cloning" with `refs\ref_pl.wav` and its transcript, both languages. English is read through the Polish-voice reference, so it has a deliberate Polish accent. Do not "fix" it.
- Pacing unit U = 0.4 s. Comma, semicolon, colon = 1 unit; full stop, question or exclamation = 2; paragraph change, or a chunk starting with a date = 3. Gap between chunks = max(0.1, units x U - 0.1). Extra 0.25 s between surname and given name.
- English "I" stays as the Polish-accent "Ee". Silent pauses after "I" were tried and rejected (pops). `I_GAP` stays 0.
- Chunking: sentence level only. Long paragraphs drift, so keep chunks short. A word that causes a trailing artefact at a chunk end (e.g. "Otwock") is merged with the following sentence.
- QA: every chunk is re-transcribed with Whisper; failures are re-seeded (+101) and retried with a lead-in word ("Yes." / "Tak."), which is trimmed afterwards. The checker only tests the first word and a text diff, and it passes odd words ("MiGodmother"), so Jim listens to spots after every build. If a chunk keeps failing on its first word, add `"lead":"Yes."` by hand (this fixed the "December nineteenth" line).
- Always listen to new or regenerated lines before declaring done. Whisper cannot hear clicks, glitches or tone.

## 2. Names, titles, places
- Polish names in English audio are written as English respellings (`lab\lexicon_names.json`, 388 entries, field `tts`; `how` = T2 / custom / splice_pl). Jim's ear decides each respelling; add new names there, not in the text.
- Some names are spliced in from the Polish voice reading instead (`splice_pl`: Pisulewski, Kurnik, Szpak, Matyjasik, Winogrodzki, Baranowski, Gołębiowski, Zarychta, Walczak, Dominik, Leon, Józef). Clips live in `out\names\` and `out\names_compose\`. If Whisper garbles a name, the splice can fail: recompose that chunk (`compose_caps.py`) instead of looping.
- Ranks: abbreviations are expanded (Lt = Lieutenant, Cpl = Corporal, Sgt = Sergeant, Capt, Maj, Gen; Polish kpr, por, ppor, plut, chor, sierż, st. etc. are declined by case in `pl_text.py`). Check each Polish rank form against its grammatical case.
- Battalion: write "BN" in English (not "Bee-En"). Building "C-1" is written "C won". The hymn "Boże, coś Polskę" keeps its Polish title in English text, respelled "Bozheh, tsosh Polskeh".
- Foreign places are respelled when the TTS garbles them. Current open weakness: Subotica. The respelling "Soo-boh-tee-tsah" in parentheses made the voice stumble; the fix was plain "in Subotica" with commas instead of parentheses. Prefer commas to parentheses in spoken text.
- The signature line is spoken as rank and name, then a pause, then the heading restarts ("Chronicle of Stefan Pisulewski, continued") as a new chapter (see section 6).

## 3. Numbers, dates, abbreviations (spoken form)
- Numbers, ordinals, years, clock times are spelled out by `en_text.py` (`numwords`) and `pl_num.py`/`pl_text.py`. English dates: "December fifteenth, nineteen thirty-nine"; years like "nineteen thirty-nine"; times "three thirty P M". Polish dates use genitive ordinals ("dwudziestego trzeciego grudnia tysiąc dziewięćset trzydziestego dziewiątego roku").
- Every journal date heading is spoken, even when the entry is empty or the date is only a heading (Jim, 2026-11-26). The pipeline originally dropped bare headings (17, 18, 19 and 24 Dec in Ep1); they are now prefixed onto the next chunk ("December seventeenth, Sunday. I got up…"). Check this for every dated heading in the next episodes. Weekday names are spoken as written in the diary.
- Barracks and building codes: say the letter and each number ("area H: eighty-one, seventy-nine, seventy-seven"), then a paragraph-length pause (give the next chunk a new `par`). Reading "H.81" as an abbreviation is wrong. Polish "ha osiemdziesiąt jeden…" was left as is.
- A known quirk kept in Ep1: "about ten hundred men" for 1000. Say "a thousand" in future episodes.
- Typos in the original diary are corrected in voice and subtitles but shown as written on screen (`ON-SCREEN-TYPOS.md`, e.g. "Kolacej").
- Open spoken-form questions for Ep2 to Ep4 are in `Episodes\prep-PL-flags-ep2-4.md`. Jim answers them before TTS.

## 4. Photographs and captions in the journal
- Photos and clippings from the notebook are narrated with their journal captions. Where the diary has no caption words, the plan is an "In this photo…" lead-in so viewers know the image is from the journal. This lead-in was NOT done for Ep1 (the photos show an on-screen label "Photograph pasted into Stefan's notebook"). Do it for Ep2 onwards, needing new TTS.
- Full-frame archival cards use a caption strip with source and licence. Rotate sideways clippings (Paris-soir was rotated 90 degrees clockwise).
- Image selection is Jim's call: Ep1 uses journal-only scenes where no original imagery exists; no stand-ins.

## 5. Avatar (Ditto) and its motion rules
- Ditto variant C, 100 sampling steps, younger portrait `lab\src\bust_C.png`, 1024x1024, 25 fps, feathered oval mask. Render in ~5 min segments cut at pauses (`ditto_ep_plan.py`, `ditto_ep_run.py`), about 2.8 x real time on loki.
- The filename overlay seen in VLC is a player artefact; check in Chrome.
- Whole-image sway was rejected (looks like a ship rolling). Approved instead: avatar returns full-bust, slow push-in to the face over 9 s with 1 to 2 breaths (shoulder-lift warp, about 12 px), hold, slow zoom out before archival images, leaves for the image, returns at 1.0x.
- Zoom rule (Jim): cameo = 1.4x max (neck and shoulders visible). Tight closeup 1.9x ONLY for deep personal passages with no juxtaposed imagery (Ep1: end of summary/signature, tears, Christmas Eve reflection, outro).
- The first appearance is full frame with a 4 s still before he moves, as a "reveal"; avatar fades in slowly (1.5 s) after opener and chapter breaks.

## 6. Compositor and visual transitions (1280x720, 25 fps)
- Opener (approved): USHMM War Department Film Bulletin No. 48, first 62.3 s, audio cut at 62.3 s (EN narration kept for both languages, loudnormed to voice level), 3 s more silent video with a slow fade to black, 0.3 s black, avatar fade-in, still, then speech at O = 71.12 s master time (v5 had 73.12; Jim asked for 2 s less).
- Journal background: Jim's ORIGINAL handwritten scans (`Archival-Images\nb1\_work`, one half-page at a time, 640 px wide at x0 = 610), dimmed (0.72) and sepia-toned, dimmed further when an image card is shown. Page order from `nb1-page-order.csv`, alignment of text to time by `align_pages.py` into `pages_pl.json`.
- Scroll sync (Jim: it must read what we hear): scroll follows cumulative ink of each page (photo regions masked from `nb1-photos.csv`) with a reading line at 45% of frame height, 1.5 s page crossfades. EN time is mapped to the PL alignment via char-weighted anchors (`ANCH_RAW` pairs). Re-run `align_pages.py` whenever the PL manifest changes. Perfect sync is not required; within a couple of seconds is acceptable.
- Image cards: archival full-frame with caption strip, fade 1.8 s, slow 3.5% drift; avatar slides off and back, returns at 1.0x. Title lower third at O+6 to O+16. Credits card (13 s) after the last sentence, then 2 s fade to black.
- Music-only beats (about 4 s, journal and avatar held): Kalinka/Soviet beat, tears beat (IWM image, dimmed backdrop), carol beat.
- Chapter breaks (6.4 s, Jim): everything fades to black over 1.2 s; about 2 s of black with music only; journal fades in (1.5 s); avatar fades in (1.5 s); voice resumes. Used at the signature (cut inside the TTS sentence at the silence after the name) and after the people photos (before the 15 Dec entry). Jim asked for the second one only in PL; applied to both.
- Render in 100 s chunks, one `runchunk.sh K` per tool call (EN and PL in parallel, about 106 s). Running chunks in parallel in one call, or in the background, loses them.

## 7. Music and mix
- Continuous quiet bed under the voice, motif crossfades (3 s). Bed level = voice RMS x 0.22, never above 50% of the voice (Jim). Chopin Op.55 no.1 is the reference: "legible but not distracting"; every other track must sit at that perceived level.
- Non-Chopin tracks (78 rpm, brighter and more dynamic) are high-passed at 120 Hz, low-passed at 3.8 kHz, levelled with a slow compressor, then lowered: Romanian x0.5, French x0.65, carol x0.55. Kalinka unchanged (fades out over 5 s as the avatar slides back in).
- No swell at beats. Music peaks are caught by a tanh soft limiter (0.3) to hide 78 rpm pops. Final mux: `loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 192k.
- Cue map for Ep1 (EN sentence idx): 0-30 Chopin 55/1; 30-33 Kalinka (Janpolski 1910); 33-39 Chopin 37/2; 39-43 Chopin 9/2; 43-79 Romanian chain; 79-83 French "J'te veux" (started 4 s early); 83-122 calm Chopin 55/2 then 48/2 (the Polish band piece and the dynamic Op.15/1 were removed); 122-134 Rydel carol; 134-139 Chopin 62/2. Jim: the end of the summary and the carol must stay quiet.
- Only PD or CC0 recordings. Chopin = Musopen (CC0); 78s = LOC National Jukebox / Internet Archive. `music\licenses.csv` is the register; log every new track there.

## 8. Subtitles, description, packaging
- Subtitles are built from the clean script text (correct name spelling) and timed to the manifest word by word (`lab\video\ep1\gen_subs.py LANG`). Check that the script tail is complete (Ep1's scripts stopped mid-sentence; the tail was patched in code). Cross-language subtitles are timed by script mapping and can drift 1 to 2 s.
- Each video ships with same-language and other-language SRT, plain-text transcripts, EN and PL descriptions (title, summary, chapters, AI-generation disclosure, rights line, credits).
- Description rules: state that voice and portrait are AI-generated; state that all rights to the journal materials and accompanying photographs are reserved and belong to Stefan's descendants (third-party material excepted, credited); include every credit from `Credits.md` / `credits.csv`. Select YouTube's altered/synthetic content disclosure on upload. Non-monetized, non-commercial.
- Chapters come from sentence start times via the compositor's `tm()` mapping; the first chapter must be 0:00.

## 9. Making Ep2 and later
Scope, order and gates are in `PRODUCTION-SPEC.md`; episode scope is in `episodes\partition.json` (19 episodes, ~Ep1 length each) and `Storyboards\Episode-NN.md`. Steps for a new episode:
1. Jim answers the open flags (`Episodes\prep-PL-flags-ep2-4.md` for Ep2-5; page scans and script lines are linked).
2. Job files: `python lab\mk_jobs_ep.py NN` on Windows (`D:\AI\envs\score\python.exe`; applies the reviewed `prep-PL-replacements.tsv`, speaks every dated heading, skips captions unless `--captions speak`, writes `lab\jobs\epNN_{en,pl}2.json`), then `check_episode.py NN text`.
3. `drive2.py` for EN and PL, listen, `concat_paced.py` for the final wav and manifest. Ditto in segments; check the joins.
4. `align_pages.py`, write `episodes\NN.json` (copy `01.json`), compositor chunks (`runchunk_ep.sh`), `audio`, `concat`, `mux`; listen and watch at each music cue, image and chapter break.
5. Subtitles (`gen_subs.py`, generalize the Ep1 script), description, `Final\Episode-NN\`, then `tools\fill_storyboard_times.py NN` to put page start times into the storyboard.

Fixing lines after the fact without redoing Ditto (the v8 method): edit the job text, rename the old wav to `.vK`, rerun `drive2.py` (EN and PL separately), rerun `concat_paced.py` with a new name, then `v8_fix_plan.py` (finds changed sentences, cuts audio at mid-gap points), `ditto_v8_run.py` (Ditto only for those pieces), `assemble_v8.py` (splices the pieces into the old Ditto video and re-attaches the new audio). Sentence indices must not change, so merge new text into existing chunks.

## 10. Environment notes
- Device tool calls time out (device_bash 180 s; PowerShell 600 s). Run long jobs as detached `Start-Process powershell -File x.ps1`, writing a log, then poll. A pipeline into `Add-Content` holds the log locked until it ends.
- Never delete files; Jim removes strays. Notebook scans under `Images\` are read-only originals. Work only in the project and lab folders. No museum outreach without Jim's go-ahead.
- Whisper QA, Ditto and VoxCPM each have their own env under `D:\AI\envs` and `lab\env-*`.

## 11. Open items carried forward (Ep1)
See `Final\Episode-01\README.md`: rights checks (IWM caption guessed, ruins and BA-10 provenance, NYPL, Paris-soir clipping, Bundesarchiv licence link, USHMM terms, music Content ID risk, Polish caption translations). Also still open: the "In this photo…" lead-ins, the Polish H.81 pause, cross-language subtitle timing review, splice-join visual check.
