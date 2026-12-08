> SUPERSEDED 2026-11-30: see PRODUCTION-SPEC.md (pipeline and gates) and PRODUCTION-GUIDE.md (rules). Kept as history.

# Ep1 + Ep2 release candidate: "code complete" checklist (2026-11-25)

Status words: DONE (exists and checked by a file test), EXISTS (file there, not reviewed by anyone), PARTIAL, TODO, BLOCKED (needs Jim), N/A.
Checked today by file listing and ffprobe only. No video, audio or image content was reviewed except scans 6, 7 and 33.
Layout: each table has episodes as rows and components as columns, grouped so no table needs sideways scrolling.

## A. Text and narration audio
| Episode | Script text | Narration audio | Audio ear-check | Names and pronunciation |
|---|---|---|---|---|
| Ep1 | DONE: EN 3435 words, PL 2622 | EXISTS: v7 EN 1544 s, PL 1354 s (v7 identical to v6) | TODO: Jim listens at spots in PIPELINE-TTS.md | DONE per log: BN, Pisulewski splice approved |
| Ep2 | DONE text; 12+ open spoken-form questions in Episodes\prep-PL-flags-ep2-4.md | TODO: no Ep2 job files in lab\jobs; builders look Ep1-specific (unverified). Est. 1-2 h per language incl. QA (estimate) | TODO after audio | TODO: new names (Sérignan, Orange, etc.) need audition |

## B. Avatar and timing
| Episode | Ditto lipsync video | Ditto review | Timing and cue map | Scene cue times |
|---|---|---|---|---|
| Ep1 | EXISTS: EN 1544.0 s, PL 1354.1 s, 1024x1024, 25 fps (durations match audio within 0.1 s) | TODO: Jim checks lip sync and the 4 segment joins (about every 5 min); stills not viewed | EXISTS: v7 manifests (EN, PL) | TODO: map each scene to chunk ids, separately for EN and PL |
| Ep2 | TODO after audio: about 70 min per language (Ep1 figure; estimate) | TODO | TODO after audio | TODO |

## C. Visuals
| Episode | Journal page backgrounds | Notebook photos and footnotes | Landmark stills | Video clips |
|---|---|---|---|---|
| Ep1 | DONE: scans 2R-15L, order and sentence anchors (nb1-page-order.csv, nb1-summary-anchors.csv). Scans 8-12 anchors from agent reading only. Soft: about 2.5x upscale | PARTIAL: crops done (holy card, ribbon, 2 group photos, Paris-soir). Boxes approximate, tighten. Scan 33 clipping fits L9 | 15 on disk. L1-L5, L8, L9 covered. L6 and L7 open (accepted as journal-only). Weak: Jeńcy1 (496 px) | EXISTS, unreviewed: 3 newsreel opener candidates (NARA Universal 803, 807, USHMM bulletin 48), USHMM V01-V12. Opener pick BLOCKED |
| Ep2 | DONE: scans 15L-23L mapped | PARTIAL: crops done (15R x2, 16L, 18L x2). BLOCKED: scan 33 to Ep1 L9 or Ep2 L2? Caption narration (lines 116, 118, 173) undecided | 21 on disk (about 5 generic context). Open: L6 rail journey, L8 Holland rumour | TODO: none assigned; V09, V10 possible, unreviewed |

## D. Sound
| Episode | Music picks | Music audition and levels | Loudness and mix spec | Captions (SRT) |
|---|---|---|---|---|
| Ep1 | PARTIAL: Kalinka (Janpolski 1910), Chopin beds, Romanian, Polish tracks on disk. Gap: French musette. BLOCKED: tears scene location | TODO: Jim auditions. Proposed bed 10-12 dB under voice plus sidechain duck, 2-3 s crossfades | TODO: loudness target not chosen. BLOCKED: music-only beats yes or no | TODO: build from manifests, EN and PL |
| Ep2 | TODO: nothing assigned. Ideas: Rydel carol (nativity), Chopin bed (camp). Cinema evening: no PD music, stay silent | TODO | same spec as Ep1 | TODO |

## E. Build and release
| Episode | Scene spec | Composer tool | Credits and rights | Render, QA, title and description |
|---|---|---|---|---|
| Ep1 | PARTIAL: enriched-v2 draft (e01-s00..s21) must become a per-language machine spec | TODO: new tool needed (c_assemble.py is the old SadTalker-era assembler) | PARTIAL: Credits.md and credits.csv (70 rows). Needs on-screen credits, description block, per-item attribution (IWM, Bundesarchiv). Manual checks open (USMA, Commons policy, IWM) | TODO: render, play-through QA, title overlay text, description |
| Ep2 | PARTIAL: enriched-v2 draft (25 lines) is thin | shared with Ep1 | PARTIAL: CC BY-SA 3.0 items (Mont Ventoux, Sérignan) need credit | TODO |

## Critical path today (my assessment)
1. Jim decisions: music-only beats; tears scene location; opener clip; scan 33 placement; Ep2 caption narration and the Ep2 spoken-form answers; loudness target; meaning of "no file ID visual".
2. Jim listens to Ep1 v7 and reviews the Ditto joins.
3. I write the composer and per-language scene spec for Ep1, render a 60-second proof, then EN, then PL.
4. Ep2 audio and Ditto are the long pole. Ep2 in the same day is tight; the Ep1 candidate should not wait for it.

## Not verified
- Contents of the Ditto videos, newsreels and USHMM clips (not viewed).
- Rights wording on individual images beyond the credits file.
- Whether the Ep2 job builders can be reused without edits.
