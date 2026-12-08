# Episode 2: Winter Quarters (candidate, for Jim's preview)

15 December 1939 – 27 January 1940 (notebook 1 pages 2-3..2-14). Built 2026-12-03, unattended, with the standard episode pipeline (`BUILD-EPISODE.md`). Both videos are build "v6" (EN audio v6; PL audio v1 copied to v6 names). Working files: `D:\Claude\Assets\Diary\lab\video\ep2\` and `...\lab\out\`.

| File | What it is |
|---|---|
| `Episode-02_EN_Winter-Quarters.mp4` | English version, 24:19 |
| `Episode-02_PL_Zimowe-kwatery.mp4` | Polish version, 21:14 |
| `description-EN.txt`, `description-PL.txt` | Title, description, chapters and credits |
| `subtitles/Episode-02_EN-video.en.srt` / `.pl.srt` | English video: English / Polish subtitles |
| `subtitles/Episode-02_PL-video.pl.srt` / `.en.srt` | Polish video: Polish / English subtitles |
| `subtitles/transcript-EN.txt`, `transcript-PL.txt` | Plain subtitle text |

Acceptance check (`lab\check_episode.py 2`): all gates pass after the EN loudness fix (two-pass loudnorm, -16.1 LUFS).

## Notes
- Every written date is spoken; dates with nothing written say "No entry" / "Brak wpisu". Photo captions are voiced and subtitled. The English narration spells the pronoun I as "eye" in the voice text only; subtitles use the real "I".
- Subtitles come from the clean scripts, so dates show as written (e.g. "December 17") while the audio speaks them in full. The match log lists many low-match date headings; those cues are interpolated between matched words. Cross-language subtitles are timed by mapping the two scripts onto each other and can drift by a second or two.
- Chapter titles are auto-picked from date headings (1 Jan, 4 Jan photos, 7 Jan, 14 Jan, 16 Jan); retitle as you like.

## Open items for Jim's preview
- Four EN chunks were accepted by hand after the ASR check failed on a name, number or lead-in blend, with audio judged correct: e001, e011, e033, e067. Please listen to them.
- Music is the default Chopin cycle; no carol, no beats, no pauses or close-ups set (the config generator does not place these yet).
- Archival/stock images were re-assigned to the new episode scopes provisionally; the credits list and on-screen credits need a check.
- The Ep1 end-break and Ep2 opening break (equal EN/PL length, for splicing) are not implemented yet.
- The Ep2 opener is the EN proof opener for both languages. Check it in the Polish video.
- Description credits are minimal ("to be completed before publishing"); rights lines for the descendants are included. Select YouTube's altered/synthetic-content disclosure on upload.
- The EN video had to be re-run once: the runner joined only 1 of 5 Ditto segments (a PowerShell count bug, fixed). The bad outputs are in `lab\video\ep2\_bad-en-2026-12-03`.