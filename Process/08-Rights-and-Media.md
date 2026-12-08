# 08 - Rights and media

Last verified: 2026-12-08.

## Rights

- `Rights-Register.md` (project root) lists items used WITHOUT a cleared licence. Purpose: if a rights holder contacts Jim or the channel, acknowledge promptly and comply (remove/replace, re-render affected episodes, answer the claimant). Non-monetized family project.
- Current open item: Ep2 intro (David H. Popper radio talk, 17 Dec 1939, 43 s; Guardian 15 Dec 1939 clipping). Jim's decision 2026-12-03: proceed, comply with any retraction.
- Prereq item `rights` (blocks video): every intro/outro audio, image and clipping used must have a Rights Register entry or a clear licence recorded in `Archival-Images\manifest.csv` / `credits.csv`.
- Rules from Jim: clips not in EN/PL need music or voice-over; silence only for profound impact and then we never add our own music; trimming is allowed unless the licence forbids alteration; no outreach to museums/archives/people without Jim's go-ahead.

## Where media lives

| What | Where |
|---|---|
| Diary page scans | `Images\` (e.g. `2-26.jpg`), `Archival-Images\nb1\` |
| Archival images (old episode numbering ep01-ep04 + General) | `Archival-Images\`; index `manifest.csv`, attribution `credits.csv`. The `episode` column uses the OLD 16-episode numbering; use dates. |
| Newsreel intro/outro candidates (global events) | `D:\Claude\Assets\Diary\newsreel\candidates\epNN\`; human-readable list `Newsreel-Candidates.md`, Polish list `Newsreel-Polish-Candidates.md` |
| Wikipedia/Commons research | `Episodes\_series\wiki-research\` (Entity-Index.csv, Wiki-Intersections.md, Image-Candidates.md) |
| Per-episode photo cues | `Episodes\NN-*\Episode-NN_photos.json`; images in `Episodes\NN-*\images\`, clips in `clips\` |

## Media review (2026-12-08) - how it was done and how to use it

Jim asked for a review of Ep2-19 for referenced events/locations and historical events in each date range. Six research agents (three episodes each) read the EN flow text, checked held media, searched for candidates, and wrote per episode:

- `Episodes\NN-*\Episode-NN_media-plan.md` - summary, ranked cue table (chunk ids, diary reference, media type, what we hold, best candidate with URL/licence/rights risk, priority), historical events in the date range, NEED-AGENT briefs (searches still to run), static stretches.
- `Episodes\NN-*\Episode-NN_media-cues.json` - list of `{chunk_id, also_chunks, cue, type, have, candidate_url, licence, risk, priority}`.

Caveats recorded by the agents: Commons/IWM pages were often unreachable, so licences are `check` until confirmed at download time; many "held" items are thumbnails only; dates marked UNVERIFIED in a plan are from background knowledge.

Planned follow-up (not yet done unless noted in NOTES.md): merge cues into the CLAUDE column of the flow files (snapshot first, JIM cells untouched; hold Ep2/Ep3 while Jim is editing them), run the NEED-AGENT searches, download chosen items with a rights record, then fill `photos.json`.

## Process for adding a media item

1. Candidate from a plan/cues file or Jim.
2. Confirm licence on the source page (not from memory); record archive, id, URL, licence, attribution string.
3. Download (tools `b_download.py`/`b_fetch.py` family; see 04a) into the episode `images\` or `clips\`; update `Archival-Images\manifest.csv` and `credits.csv`.
4. If the licence is not clearly free: add a Rights Register entry and get Jim's decision.
5. Add the cue to `Episode-NN_photos.json`; check cue indices per language against caption text (Ep2 lesson: indices differ per language).