# Handoff prompt: retrieve public-domain background music for the Diary series (paste into a new session)

You are helping Jim (AppSec consultant; Polish-American) finish a non-monetized bilingual (PL/EN) YouTube series built from his grandfather Stefan Pisulewski's WWII diary, a family Christmas 2026 gift (soft deadline 2026-12-15, hard 2026-12-24). Narration, pacing and avatar are done or in progress; this session ONLY gets background music. Read D:\Claude\Projects\Diary\PIPELINE-TTS.md and the end of D:\Claude\Projects\Diary\LAB-LOG.md for context. Always give full file paths. Be terse, flag assumptions, ask before downloads that are large or from a new source, and never delete files.

## Goal
Find and download legally safe recordings (public domain or CC0 RECORDINGS, not just PD compositions) into D:\Claude\Assets\Diary\music, and log each in D:\Claude\Assets\Diary\music\licenses.csv (file, licence, source URL, date). Mostly non-intrusive ambient beds; a few featured pieces (Jim, 2026-11-19):
- Chopin nocturne under the scene where Stefan breaks down in tears (Polish classical).
- French period music (musette/accordion, street organ, maybe Piaf-era chanson) for Paris scenes; lively, hopeful French music for the trip Romania -> Paris.
- Romanian folk (doina/hora, lautar) for the Romania section.
- Kalinka or a Russian-anthem-like fade when the column passes Russian tanks (note: the Soviet anthem in 1939 was the Internationale; State Anthem of USSR dates from 1944).
- Polish pieces welcome (Mazurek Dabrowskiego, mazurkas, polonaises).
Rule of thumb: compositions by Chopin (d.1849), Kalinka (1860) are PD; RECORDINGS must independently be PD/CC0. In the US, recordings published before 1930 are PD as of 2026; 1930s recordings are NOT automatically safe. Prefer CC0/PD-mark recordings (Musopen, Commons, Internet Archive, Free Music Archive, Library of Congress National Jukebox pre-1923).

## What was attempted (2026-11-19/20) and why it failed
- Web search found the candidates below on Wikimedia Commons (CC0/PD), looked up their URLs with the Commons API (works), then downloaded from upload.wikimedia.org with PowerShell Invoke-WebRequest and the user agent "DiaryResearch/1.1 (family non-commercial WWII diary video)".
- Result: HTTP 429 "Too many requests" on the first attempt from loki's IP, and EVERY retry failed for 2 hours with backoff (60-300 s) and 20 s spacing, and a manual test 10 hours later still returned 429 (error id daab851). The API endpoint answers normally; only the file host (upload.wikimedia.org) refuses. Nothing was downloaded. Earlier in the same project ~5 Commons photos and the USHMM videos downloaded fine, so the block is recent and probably tied to this IP/UA.
- Do NOT keep retrying Commons downloads from the script; it will not help and is bad etiquette. Wikimedia asks scripted clients to set a descriptive User-Agent with contact info and honor Retry-After (I avoided putting Jim's email in commands because a local privacy hook blocks it).
- Kalinka on Commons is only CC BY .webm video, not PD. Archive.org Kalinka hits are 1950s+ Soviet 78s: not PD.

## Candidates (Commons file pages; licences as reported by the API)
CC0: "Chopin Nocturne No. 2 in E Flat Major, Op. 9.ogg", "Chopin - Nocturne Op. 15 no. 1 in F major.ogg", "Chopin - Nocturne Op. posth. 72 no. 1.ogg", "Chopin - Nocturne-op-55-no-1.ogg" (also op-55-no-2, op. 37 no. 1, op. 62 no. 1), "Chopin Nocturne 21 in C minor Posthumous Diana Hughes.ogg".
Public domain: "Francia.ogg" (Marseillaise), "Internationale.ogg", "Ignacy dygas - mazurek dabrowskiego.ogg", Musopen Chopin mazurkas (flac).
Not found yet: PD French musette/street-organ recordings, Romanian folk recordings, a PD Kalinka recording.

## Recommended options, in order
1. Browser download (Jim's own browser, or the built-in browser): open each Commons file page and use the "Original file" link. Single human-speed downloads are normally allowed even when scripts are throttled. Quick, guaranteed for the Chopin set.
2. Internet Archive (archive.org) for the French/Romanian/Russian material: search pre-1930 78rpm discs (Great 78 Project, "Excavated Shellac", Charles Peguri musette discs, Victor/Columbia Romanian and Russian records pre-1923, National Jukebox at loc.gov for pre-1923). Verify the recording date and licence per item; archive.org uses a normal downloader without this block (still use the descriptive UA, 1-2 requests at a time).
3. Musopen.org and Free Music Archive for CC0 classical and folk performances (check each licence; FMA CC BY needs attribution and is acceptable only if credited in the episode credits).
4. Wait a few hours and retry Commons with the API's own download URL (no utm query string) at one file per minute.
5. Last resort for a specific piece: have a synth/MIDI or live recording made of a PD composition (we own the performance); acceptable but a different sound.

## How to proceed
1. Confirm scope with Jim (scene list above, how many tracks). 2. Try option 1 for the Chopin set first (ask Jim to click, or use the built-in browser). 3. Use WebSearch/WebFetch for archive.org candidates, shortlist 2-3 per scene with date + licence evidence, get Jim's OK, then download. 4. Write licenses.csv rows only for files that actually exist and verify size > 10 KB (an earlier script logged rows for failed downloads and had to be deleted). 5. Make 30-60 s audition clips of each (ffmpeg is in the WinGet Gyan.FFmpeg bin folder) in D:\Claude\Assets\Diary\music\audition for Jim to listen. 6. Append a summary to D:\Claude\Projects\Diary\LAB-LOG.md. Do not mix the music into the narration yet; that is a separate composer step (voice pauses for music may lengthen episodes a few minutes).