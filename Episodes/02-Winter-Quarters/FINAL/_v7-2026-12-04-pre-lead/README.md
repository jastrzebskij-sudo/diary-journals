# Episode 2 - Winter Quarters / Zimowe kwatery (v7)

Built 2026-12-03. Videos: Episode-02_EN_Winter-Quarters.mp4 (23:47), Episode-02_PL_Zimowe-kwatery.mp4 (20:52). 1280x720, 25 fps, about -16 LUFS. Subtitles in subtitles\ (EN and PL for each video), descriptions in description-EN/PL.txt. Earlier v6 files are in _v6-2026-12-03\.

## What changed since v6
- EN voice: plain Polish personal names (e.g. Czapinski, Zegarlowski; Sikorski spoken "Shikorski"); places keep respellings.
- PL: skipped phrase in the 16 XII entry fixed (chunk e02pl001 regenerated); whole-chunk ASR omission check run on both languages.
- New intro (43 s): Guardian headline 15 Dec 1939 under a radio excerpt (D. H. Popper, Foreign Policy Association, 17 Dec 1939) about the League of Nations expelling the USSR. Replaces the invasion-of-Poland opener.

## Open items
1. RIGHTS: intro audio (Past Daily / Gordon Skene Sound Collection) and the Guardian clipping (Newspapers.com) are used without a cleared licence. Jim's decision: proceed; acknowledge and comply with any retraction request. See Rights-Register.md.
2. Check in the finished audio that given names read plain (Jozef, Stanislaw, Feliks) and that "Rifleman" reads right (earlier ASR heard "Refailman").
3. Place names still use English respellings (Kohn-bleh-sak, Kway-kee-dahn, Kahm-pah-nyak ...). The ASR omission gate flags these as omitted (false positives); 11 EN chunks were hand-accepted after reading the ASR text. Gate should ignore respelled tokens.
4. End-credit roll (credits.csv) does not list the intro sources; they appear in the intro's on-screen credit line and in the description.
5. Archival images credit line in descriptions: "to be completed before publishing".
6. Chapter breaks of equal short length for Ep1/Ep2 not implemented.