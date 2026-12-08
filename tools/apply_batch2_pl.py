#!/usr/bin/env python3
"""Ep2 PL batch 2 (2026-12-07): Jim's PL flow-file review.
1. Global rule (Jim): a full stop after every entry date -> inserted by regex on all PL chunks.
2. Jim's explicit 'Pacing' strings applied as full spoken texts.
3. Redo marks (wav deleted, status cleared, seed bumped) for every changed chunk plus chunks next to reported stray sounds.
Run: python apply_batch2_pl.py [--go]  (dry run by default)
"""
import json, sys, os, re, shutil, pathlib
sys.stdout.reconfigure(encoding="utf-8")
GO = "--go" in sys.argv
ED = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters")
jf = ED / "audio" / "jobs" / "ep02_pl2.json"
src = open(r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py", encoding="utf-8").read().split("def build(L):")[0]
sys.argv = ["x", "2"]; os.chdir(r"D:\Claude\Assets\Diary\lab")
ns = {"__name__": "m", "__file__": r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py"}; exec(compile(src, "mk", "exec"), ns); ftok = ns["ftok"]

ORD = "pierwszego|drugiego|trzeciego|czwartego|piątego|szóstego|siódmego|ósmego|dziewiątego|dziesiątego|jedenastego|dwunastego|trzynastego|czternastego|piętnastego|szesnastego|siedemnastego|osiemnastego|dziewiętnastego|dwudziestego|trzydziestego"
DATE = re.compile(r"(?:^|(?<=\. ))((?:(?:%s),? ?){1,4}(?:grudnia|stycznia)(?: tysiąc dziewięćset (?:trzydziestego dziewiątego|czterdziestego)(?: roku)?)?(?:,? (?:Poniedziałek|Wtorek|Środa|Czwartek|Piątek|Sobota|Niedziela|czwartek))?)" % ORD)
def add_stops(t):
    out = []; last = 0; hit = False
    for m in DATE.finditer(t):
        hit = True
        end = m.end(); nxt = t[end:end + 1]
        out.append(t[last:end]); last = end
        if nxt not in (".", ",", ";", ":", "!", "?"): out.append(".")
    out.append(t[last:]); t = "".join(out)
    if hit and t and t[-1] not in ".!?": t += "."
    return t

EXPLICIT = {
 "e02pl016": "dwudziestego piątego grudnia. Całe popołudnie jestem zajęty na przedstawieniach. O godzinie dziesiątej rano przybył transport z Rumunii w którym znajdował się jeden przelotny znajomy z Bukaresztu, zdaje mi się że dr lasów państwowych.",
 "e02pl020": "trzydziestego grudnia. Przyjechał do obozu chorąży Grzyb, starszy sierżant Sagański Aleksander, plutonowy Zegarłowski Tadeusz, i kapral Miklas.",
 "e02pl021": "Sagański i Zegarłowski poszli zaraz ze mną do Comblesak do porucznika Gulina którego zastaliśmy gdy wybierał się do Gieur, przez drogę rozmawialiśmy o wszystkich znajomych. Po drodze zaopatrzyliśmy się w wino, szproty, cukier. Zegarłowski i Sagański śpią u mnie.",
 "e02pl023": "trzydziestego pierwszego grudnia. Sagański i Zegarłowski dostają paczki z komitetu gwiazdkowego. Po południu jesteśmy na przedstawieniu w sali kina, ja przedstawiam. Wieczorem składamy się na trzy litry wina. Idziemy spać o dziewiątej trzydzieści.",
 "e02pl033": "Stoją od lewej, kapral Walczak, Józef plutonowy Pawłowski Stanisław, plutonowy Matyjasek, bombardier. Siedzi kapral Pisulewski Stefan",
 "e02pl035": "Stoją od lewej, kapral Raczkowski Feliks, podporucznik Łowczowski Stefan, kapral Walczak Józef, i kapral Pisulewski.",
 "e02pl040": "szóstego stycznia tysiąc dziewięćset czterdziestego roku. Sobota, Trzech Króli.",
 "e02pl059": "Otrzymuję kartkę od starszego wachmistrza Zarychty i list od panny Ireny Ciemniak, dość serdeczny. Pan podpułkownik Hofbauer obiecał mi że odeśle mnie do pułku, lecz do którego to nie wiem.",
 "e02pl070": "Nastruj w całem miasteczku zepsuty jest tym wypadkiem. Mimo to ludzi było dużo. Odegraliśmy jasełka na polu i przebieraliśmy się w przydrożnej kafejce i restauracji.",
 "e02pl071": "Następnie zaproszono nas do kasyna gdzie dobrze żeśmy sobie podjedli i popili. Pan major Żyrkiewicz którego już znam z pod Łucka, bardzo miły człowiek, powiedział że gdyby nie wypadek samolotowy to byli już ludzie wyznaczeni z bembnami i mieli zwoływać na przedstawienie.",
 "e02pl078": "Zrana chodziłem do baraku H sześćdziesiąt pięć gdzie znajduje się stacja zborna Broni Pancernej ażeby oficer Broni Pancernej zgodził się na przyjęcie mnie do Broni Pancernej. Niestety porucznik Czerniewski wyjechał do Rennes.",
 "e02pl086": "Rano idę się zameldować do Stacji Zbornej Broni Pancernej w baraku H sześćdziesiąt pięć, lecz po dwugodzinnym oczekiwaniu nie zastałem oficera. Powracam na Stację Zborną i oddaję magazyn kaprałowi Walczakowi oblicza chorąży Kapusta.",
 "e02pl103": "dwudziestego siódmego stycznia tysiąc dziewięćset czterdziestego roku Sobota, Nic ważnego.",
 "e02pl104": "dwudziestego ósmego stycznia tysiąc dziewięćset czterdziestego roku, Niedziela. Wycieczka do Coetquidan. W drodze na poligonie znajduję piękne muszle które zabieram na pamiątkę. Walczak na swój koszt mnie podstrzygł i dał mi siennik.",
}
REDO_ONLY = ["e02pl005", "e02pl102"]   # neighbours of reported stray 'kropka' (end of 005 / start of 102)

d = json.load(open(jf, encoding="utf-8")); items = {i["id"]: i for i in d["items"]}
log = {}
for it in d["items"]:
    new = add_stops(it["text"])
    if it["id"] in EXPLICIT: new = EXPLICIT[it["id"]]
    if new != it["text"]:
        log[it["id"]] = {"old": it["text"], "new": new, "why": "Jim PL review 2026-12-07 (date full stop / pacing)"}
        it["text"] = new; it["exp"] = [ftok(new)]; it["_redo"] = True
for k in REDO_ONLY:
    items[k]["_redo"] = True; log.setdefault(k, {"why": "retake: stray 'kropka' next to this chunk"})
for it in d["items"]:
    if it.pop("_redo", False):
        if GO:
            try: os.remove(it["out"])
            except OSError: pass
        for k in ("status", "why", "heard", "heard_full", "note", "_vok"): it.pop(k, None)
        it["seed"] += 37
print("chunks changed/redo:", len(log))
for k, v in log.items(): print(k, "|", (v.get("new") or v["why"])[:140])
if GO:
    shutil.copy(jf, str(jf) + ".pre-batch2-2026-12-07.bak")
    json.dump(d, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(log, open(ED / "text" / "spoken-overrides-batch2-PL-2026-12-07.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(sorted(log), open(r"D:\Claude\_home\ids_pl2.json", "w"), indent=0)
    print("WRITTEN")
else: print("dry run")
