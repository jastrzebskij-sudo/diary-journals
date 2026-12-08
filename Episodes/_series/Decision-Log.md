# Decision Log

Newest first. Add a row whenever a decision is made or reversed; keep the reason, so later changes know what drove it. Retrospective lessons feed `Prereq-Template.json` (item `lesson` field) and appear here as decisions.

| Date | Decision | Reason | Affects | Status |
|---|---|---|---|---|
| 2026-12-08 | Consolidated pipeline documentation lives in Process\ (index 00-README); making-of record lives in Making-Of\ and is appended after each work session, including AI errors; metadata is audited against Process\10-Metadata-Register-and-Audit.md | Jim: more material than 19 episodes will follow; a making-of video showcasing the AI/human collaboration is planned; honest record is the point | Series, all future work | active |
| 2026-12-07 | Ep3 'dodatek P.A.T.' is spoken as the word 'PAT' (Polska Agencja Telegraficzna), not letter by letter. Ep3 'do 2131 km' kept as the literal number; 'godz. 2430' spoken as 'dwudziestej czwartej trzydzieści' | Jim's answers on the Ep3 PL flow (e03pl057, e03pl024, e03pl071) | Ep3 PL | active |
| 2026-12-07 | Flow files carry a `Source` column linking the scan page(s) of each row's original text (exact for Ep2-5 via nb1-page-map first-words matching; ≈ estimate from text share for Ep6-19) | Jim wants to inspect the source image easily; no per-page text map exists beyond Ep5 | All flow files | active |
| 2026-12-07 | Two review gates before video: Gate 1 text flow, Gate 2 audio flow (clips as links); video only after both | Most corrections in Ep2 were audio (pronunciation, pauses, numbers); iterating single chunks is far cheaper than re-rendering video. Video-only corrections were image choice and journal/audio alignment (Gate 3). | All episodes | active |
| 2026-12-07 | Per-episode prerequisites JSON is the single source for storyboard checklist, series overview and dashboard blockers; flags live on flow-file rows (Q: needs an answer, C: default yes) | Fewer iterations per episode: Jim sees at a glance what blocks an episode and says 'produce Episode X' when none remain. | Ep2-19 | active |
| 2026-12-07 | Series storyboard (00-Series-Overview.md) is generated from partition.json, not hand-edited | The hand-edited overview went stale (Ep2 to 27 Jan, Ep3 from 28 Jan) after the page-aligned repartition. | Series | active |
| 2026-12-07 | Full text-only flow files for Ep3-19 are built before any voice generation | Lets Jim review spoken text, dates and flags up front instead of discovering them after TTS. | Ep3-19 | active |
| 2026-12-07 | A full stop follows every entry date in spoken text | Jim's rule from Ep2 review: a clean pause after the date. | All | active |
| 2026-12-07 | Polish dates spoken in genitive day + genitive month + year (1939-1942); superscript times spoken as hour + minutes | Generic Ep4-19 text read dates wrongly without it; matches Ep2 hand-made rows. | Ep3-19 PL | active |
| 2026-12-07 | Flow-file Clip column links to the actual audio clip, named by chunk id | Jim wants to listen to clips standalone during review. | All | active |
| 2026-12-07 | Partition corrected: Ep2 15 Dec-29 Jan, Ep3 30 Jan-23 Mar, Ep4 24 Mar-27 May; Ep18 ends 23 Dec, Ep19 ends 31 Jan 1942 | Scripts and diary headings disagreed with the old partition; checked by the auto script_cut item. | Ep2-4, 18-19 | active |
| 2026-12-06 | EN voice uses plain Polish names (Shikorski override); places get phonetic respellings | Names read better unmodified; place names mispronounced without respelling. | All EN | active |
| 2026-12-06 | Numbers and dates are spelled out in English; written times spoken as written (two-thirty) | TTS misreads digits; 'half of three' is wrong for this text. | All EN | active |
| 2026-12-06 | Whole-chunk ASR omission gate runs before Ditto | Catches dropped words that the per-chunk check missed. | All | active |
| 2026-12-06 | Ep2 intro audio and Guardian clipping: proceed and comply with any retraction (tracked in Rights-Register.md) | Non-monetized family gift; low risk, tracked. | Ep2 | active |
| 2026-12-05 | Captions are narrated; every written date is spoken; dates with nothing under them say 'Brak wpisu' / 'No entry' | Complete, faithful reading of the notebook. | All | active |
