# MAKING-OF-LOG.md (raw material and open decisions for the Making Of appendix)
Separate from MAKING-OF.md (being written in another chat). This file is append-only: dated facts and numbers as they happen, plus decisions we will need to make later. Do not invent figures; mark gaps.
Appendix episode work starts after we are well into Notebook 2 (Jim, 2026-11-17). Nothing here needs deciding now.

## Decisions to make later (record, do not resolve yet)
1. Narrator of the appendix: the cloned grandfather voice, a different voice, or Jim. Disclosure wording for synthetic voice and face.
2. Framing: the counterpoint story to criticism of AI use. Credit split wording (Jim's ear and decisions vs tooling). Include failures, false alarms and human review steps, not only wins.
3. Languages (PL and EN?), length, audience (family only vs public YouTube), where it sits in the playlist.
4. Diagrams: which (architecture evolution, front-loaded iteration on Ep1, chunking and lead-in, normalizer layers, deterministic tools vs token spend), static vs animated, who builds them, source of numbers.
5. Token and cost numbers: what to disclose (weekly allocation percentages, compute hours, hardware), how to measure them honestly (we only have rough figures so far).
6. What family or personal details and which archival media may appear in a public making-of; licence and credit rules from sources-ledger.md.
7. Whether to show tool internals (scripts, logs) on screen; privacy of paths and accounts.
8. Where the finished appendix and the MAKING-OF.md live (repo, YouTube description, both).

## Facts and numbers log (append as we go)
- 2026-11-11 to 2026-11-14: tooling built and TTS/face models trialled on loki (VoxCPM2, Ditto, others tested and dropped); decision to front-load quality work on Episode 1 before scaling to later episodes.
- 2026-11-15: pronunciation lexicon built by ear (review pages 1-7); VoxCPM2 "ultimate cloning" chosen by ear; Ditto replaces mouth-only lip animation.
- 2026-11-16 (one day): normalizer grew from abbreviation table to numbers/dates with case agreement, Morfeusz2 validation (92.7% agreement on 382 cases with evidence, eight verb-government errors fixed), battalion/"Panc." expansion, Polish by-ear respellings (Otfotsk, Helm, Pe Zet El).
- 2026-11-16: start-of-chunk "kh" artifact traced to chunks without the lead-in word; fix = prepend "Tak.", find it with Whisper word timestamps, cut at the gap midpoint, check the first expected word. Jim: Polish Ep1 v3 "everything sounds perfect" (before his full listen).
- 2026-11-16: QA distinction learned: a job can run fine while its output fails QA; some QA flags were false alarms (respelled names, digit spelling); a chunk dropped by QA leaves an audible cut-off, so excluded chunks must be listed and decided by ear.
- 2026-11-16: chunking lets us re-render only the affected pieces (8 chunks of 113 in minutes) instead of whole episodes; job files hold frozen normalized text, retext.py finds what changed.
- 2026-11-16: token-awareness: weekly allocation 78% used, about 10% that day; heavy work was GPU (cheap in tokens); deterministic scripts (normalizer, retext, checker, concat, backup) replace repeated model reasoning; research agent and browsing used sparingly.
- 2026-11-16: research lessons: AI-generated terminology summaries (Google AI Overview) contained invented terms; real sources tracked in research-B2\sources-ledger.md for credits.
- Metrics we can still gather from files (not yet compiled): number of chunks per episode, re-render counts per round, QA flag counts, compute hours per stage (pl2.log, chain.log, LAB-LOG.md timings).

- 2026-11-18: budget plan (Jim): weekly allocation at 85% on Wed 11-18; Wed stays token-conservative (local scripts, GPU, no browsing/agents); lean in after new tokens Thursday; three budget resets available (Duet trial) are HELD IN RESERVE and used only as a deliberate response to over-use next week, if meaningful progress is being made. Claude flags at ~95% and never uses a reset itself.

