# Wikipedia research for the Stefan Pisulewski diary (Notebook 1)

Date of work: 2026-12-05. Read-only research. No Wikipedia edits, no accounts, nothing downloaded, nothing outside this folder changed.

## Files

- `Wiki-Intersections.md`: 81 rows (E1-xx, E2-xx in depth; S3-01 to S19-01 sweep). Tags: CONFIRMS, ADDS-DETAIL, GAP, CONFLICT, CONTEXT-ONLY, with confidence and a suggested contribution.
- `Entity-Index.csv`: 90 entities (place 45, person 21, event 12, unit 11, ship 1). 10 persons/names are marked unidentified.
- `Image-Candidates.md`: image list with licence, author and attribution strings. Nothing downloaded.

## Method

- Pages found with the MediaWiki API (search, extracts, images, imageinfo/extmetadata) on pl.wikipedia, en.wikipedia and Commons, run by PowerShell on the Windows machine. The cloud WebFetch could not reach pl.wikipedia.
- Diary entries read from `Diary-PL.txt` and the Ep1/Ep2 scripts and storyboards. Quotes are kept under 15 words; Wikipedia content is paraphrased.
- Identifications only where the diary context plus Wikipedia clearly support them. Inferences are labelled as inferences in the tables.

## Coverage

| Episodes | Depth |
|---|---|
| Ep1, Ep2 | In depth (23 and 13 entity rows) |
| Ep3-Ep19 | Sweep: keyword search of the diary plus selective reading. Not read in full |

Counts by tag (all 81 rows): GAP 21, CONTEXT-ONLY 24, ADDS-DETAIL 20, CONFIRMS 10, CONFLICT 6.
CONFLICT rows: S4-01 (Narvik destroyer numbers), S6-02 (Mers-el-Kébir rumour), S15-03 (Sikorski-Maisky treaty overstated), E2-03 (2 pp / Pułk Szkolny dating), S12-02 (Teleki's title), S18-02 (false rumours). Most are the diarist repeating period rumour, not Wikipedia errors.

## Caveats

- The diary is a real-time record with rumours and hearsay. It is a good source for what a soldier knew and where he was, a weak one for events he did not see.
- Ep3-Ep19 are a sweep, so entities and gaps are missing. Some pages were not examined.
- Not verified on Wikipedia (flagged in the tables): the Operacja Paula raid, the Italian advance into Egypt, Tobruk, Teleki's title, Sikorski in Canada, the Indochina bases.
- Wikipedia gaps seen: no pl article on Polish soldiers in Vichy France or North Africa ("Polacy w Algierii", "Polacy w Afryce Północnej" are missing); no pl page for Carpiagne or Saïda; stubs for Campénéac, Guer, Augan, Orange, Sérignan-du-Comtat, Argelès (pl), Béchar (pl "Baszszar"). The en Argelès and Port-Vendres pages carry no Polish content. The pl "Centrum Wyszkolenia Broni Pancernej" covers a later unit, not the 1940 French centre.
- Image licences come from API metadata and must be checked on each file page. Files hosted on pl.wikipedia may be non-free or differ in licence. CC BY-SA material carries attribution and share-alike duties.

## Using the diary on Wikipedia: sourcing limits

A diary alone may not meet Wikipedia's rules. No original research (NOR) bars editors from adding their own reading of a primary source. Reliable sources (RS) usually means published or archived material. An unpublished family diary is generally not accepted as a source. Realistic routes:

1. Talk-page suggestions on the article, describing the diary detail and asking whether an editor can use it. Do not edit the article directly with it.
2. Cite an archived or published edition (library or archive deposit, a printed or online edition) once one exists. Then the diary becomes citable.
3. Upload Jim's own photos (of the diary pages, family photos he owns the rights to) to Wikimedia Commons under a free licence, with proper provenance.
4. Wikisource: transcribe the diary there, if the family is willing to publish it under a free licence. That makes it a published source, though editors may still judge its reliability.

Suggested order: 2 and 4 first (they unlock the rest), then 1 for the strongest rows.

## Open questions for Jim

1. Is there a published or archived edition of the diary, or a plan for one?
2. Spelling of "Segda" and "Sóbotnica" in the diary.
3. The "imieniny Ireny" on the border-crossing day: not verified against the calendar.
4. Does any family document name the author of the play (my "Janta-Połczyński" match is low to medium confidence)?
5. Who were Hofbauer, Krosnowski, Tyszka, Fuzeau, Piątkowski, Rzepecki, Jaroński, Segda, Ciągliński? Left unidentified, no digging.
6. The camp newsletter ("pisemko obozowe") that carried the Raczkiewicz nativity play: does a copy exist?
7. The "Pink-Ponk" village: unresolved.
8. Hendaye (Ep9): no usable image found; needs a manual search.
9. Does the project want to avoid CC BY-SA images in the final cut?
10. Ep7-Ep9 and the later episodes were not read in full: extend the sweep?
