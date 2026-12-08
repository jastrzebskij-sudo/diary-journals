#!/usr/bin/env python3
"""Ep2 consolidated review batch (2026-12-06): apply Jim's PL/EN flow-file notes to the job files.
- edits spoken text of existing chunks by id (ids never renumbered; merged EN chunks are dropped, positions shift and the config is remapped by remap_config_ep2.py)
- marks changed / glitchy chunks for redo (wav deleted, status cleared, seed bumped)
- appends the new tail chunks (28 and 29 January) taken from a fresh mk_jobs_ep run (D:\\Claude\\_home\\fresh_jobs)
Run on Windows: python apply_batch_ep2.py [--go]   (dry-run by default; wav deletions and writes happen only with --go)
Writes a provenance log Episodes\\02-Winter-Quarters\\text\\spoken-overrides-batch-2026-12-06.json
"""
import json, sys, os, re, shutil, pathlib
sys.stdout.reconfigure(encoding="utf-8")
GO = "--go" in sys.argv
P11 = os.environ.get("P11", "..")        # pause marker after the barrack-number list in EN chunk 11 (Jim: '..'; fallback '.')
ED = pathlib.Path(r"D:\Claude\Projects\Diary\Episodes\02-Winter-Quarters")
JD = ED / "audio" / "jobs"
FRESH = pathlib.Path(r"D:\Claude\_home\fresh_jobs")

# ftok comes from mk_jobs_ep.py (expected-token function used by the omission gate)
src = open(r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py", encoding="utf-8").read().split("def build(L):")[0]
sys.argv = ["x", "2"]
os.chdir(r"D:\Claude\Assets\Diary\lab")
ns = {"__name__": "m", "__file__": r"D:\Claude\Assets\Diary\lab\mk_jobs_ep.py"}
exec(compile(src, "mk", "exec"), ns)
ftok = ns["ftok"]

PL_FULL = {
 "e02pl017": "dwudziestego szóstego grudnia Drugi dzień świąt pracujemy.",
 "e02pl018": "dwudziestego siódmego grudnia Nic ważnego. dwudziestego ósmego grudnia.",
 "e02pl033": "Stoją od lewej,, kapral Walczak, Józef,, plutonowy Pawłowski, Stanisław,, plutonowy Matyjasek, bombardier. Siedzi kapral Pisulewski, Stefan",
 "e02pl035": "Stoją od lewej,, kapral Raczkowski Feliks, podporucznik Łowczowski Stefan, kapral Walczak Józef, i kapral Pisulewski.",
 "e02pl043": "Wyjeżdżamy z Jasełkami na wioski do kwaterujących tam oddziałów. W jednej miejscowości, której nazwy nie pamiętam, odegraliśmy jasełka na tle pałacyku. Pałacyk niegdyś piękny, dziś jest opuszczony, mieszkają w nim dwie kobiety, jednej z nich mąż jest na froncie w randze sierżanta.",
 "e02pl046": "Z Guer pojechaliśmy do Comblesac i tam to samo odegraliśmy w szkole. Jedenasta kompania tam kwaterująca przyjmowała nas bardzo serdecznie. Po przedstawieniu było przyjęcie w kafejce z winem i wódką, czekoladą serem chlebem i ciastkami.",
 "e02pl053": "Z Zamku przyjeżdża dwu żandarmów starszy wachmistrz Kołodziejczyk, Wieczorem popijamy, kapral Orłowski stawia koniak bo wrócił z urlopu.",
 "e02pl062": "Przyjeżdża z Paryża samochodem kapral Kanigowski którego spotkałem przypadkiem przed dowództwem obozu. Poszliśmy do chorążego Sepkowskiego i umówiliśmy się że pojedziemy do Campaniac. Nocował u mnie na stole na którem położyliśmy dwa sienniki. Wieczór zebrali się zamkowcy.",
 "e02pl066": "Byliśmy w kafejce na koniaku, puźniej poprawiliśmy to na kwaterze. Powracamy do Coetquidan na godzinę dwunastą. Jestem kompletnie pijany.",
 "e02pl070": "Nastruj w całem miasteczku zepsuty jest tem wypadkiem. Mimo to ludzi było dużo. Odegraliśmy jasełka na polu i przebieraliśmy się w przydrożnej kafejce (restauracji).",
 "e02pl074": "Zdjęcia z jasełek w Coetquidan, fotografował Bożenko.",
 "e02pl082": "Numer rozkazu, szesnaście z dnia siedemnastego stycznia tysiąc dziewięćset czterdziestego roku. Mam szczęście do tego numeru bo przybycie do obozu, i stwierdzenie stopnia, było w rozkazie numer szesnaście, z dnia dziesiątego października, tysiąc dziewięćset trzydziestego dziewiątego roku.",
 "e02pl091": "Warunki są tu dużo gorsze niż w Coetquidan, bo śpimy na łomie, sala ogromna, kominek średniowieczny. Dwa razy dziennie dają kawę a raz dziennie, to jest na obiad, dają mięso, zupę i kartofle lub makaron.",
 "e02pl097": "dwudziestego drugiego stycznia tysiąc dziewięćset czterdziestego roku Poniedziałek, dwudziestego trzeciego stycznia tysiąc dziewięćset czterdziestego roku Wtorek. Czas płynie na grze w karty i jedzeniu.",
 "e02pl100": "Jedziemy po drzewo na poligon, lecz z powodu strzelania nas nie wpuszczono. Przeto nazbieraliśmy drzewa na polach chłopskich gdzie go było sporo. Piszę list do Irenki. Palec skaleczony dokucza mi.",
}
PL_FIND = {
 "e02pl032": [("Z POBYTU", "z pobytu")],
 "e02pl048": [("tagże poszlibyśmy", "tagże, poszlibyśmy")],
 "e02pl078": [("Pancernej Niestety", "Pancernej. Niestety")],
 "e02pl079": [("zapuźno zato", "zapuźno, zato")],
 "e02pl081": [("stopni do tego", "stopni, do tego")],
 "e02pl086": [("Walczakowi oblicza", "Walczakowi, oblicza")],
 "e02pl087": [("Hoffbauera to pomogło.", "Hoffbauera. To pomogło.")],
 "e02pl098": [("na światło (świece)", "na świece")],
 "e02pl102": [("czterdziestego roku Piątek Po", "czterdziestego roku, Piątek. Po")],
}
PL_REDO_ONLY = ["e02pl006", "e02pl044", "e02pl045", "e02pl069"]   # glitches the transcript check cannot hear: new take

EN_FIND = {
 "e02en011": [("in the H area eighty-one seventy-nine seventy-seven. Besides", "in area aitch eighty-one seventy-nine seventy-seven" + P11 + " Besides")],
 "e02en022": [("at ten A M a transport", "at ten in the morning a transport")],
 "e02en049": [("at ten thirty P M Sagański", "at ten thirty P M. Sagański")],
 "e02en055": [("In one locality", "In won locality")],
 "e02en056": [("one of whose husband", "won of whose husband")],
 "e02en060": [("at the school of the eleventh Company. The unit billeted there received us very warmly.", "at the school. The eleventh Company, the unit billeted there, received us very warmly.")],
 "e02en061": [("chocolate,", "chocolat,")],
 "e02en067": [("Two gendarmes arrive from the Castle - Senior Warrant Officer Kołodziejczyk.", "Too of Senior Warrant Officer Kołodziejczyk's gendarmes from the Castle arrive.")],
 "e02en090": [("Janta-Połczyński", "Yanta-Połczyński")],
 "e02en093": [("photo by Bożenko", "photo bye Bożenko")],
 "e02en097": [("A few degrees [of frost], and in the evening", "It melted, and in the evening")],
 "e02en098": [("ate dinner", "eight dinner")],
 "e02en110": [("barrack H sixty-five", "barrack aitch sixty-five")],
 "e02en115": [("drive off to Kahm-pah-nyak via Gair. After reporting to headquarters eye was assigned to the Quartermaster Company. Eye was given quarters where twelve comrades live.",
               "drive off to Campaniac via Guer. After reporting to headquarters, eye was assigned to quarters shared with twelve other fellows.")],
 "e02en122": [("for light (candles)", "for candles")],
}
EN_MERGE = [("e02en020", "e02en021"), ("e02en052", "e02en053"), ("e02en084", "e02en085"), ("e02en095", "e02en096")]
EN_REDO_ONLY = ["e02en105"]   # 'eye' read as 'ee'; 034 (clipped 'January') left as is: Jim says little errors add to the old-recording feel

def load(L):
    d = json.load(open(JD / f"ep02_{L}2.json", encoding="utf-8")); return d, {i["id"]: i for i in d["items"]}

log = {"pl": {}, "en": {}}
def settext(it, new, L, why):
    old = it["text"]
    if old == new: return
    log[L][it["id"]] = {"old": old, "new": new, "why": why}
    it["text"] = new; it["exp"] = [ftok(new)]

# ---------- PL
dpl, ipl = load("pl")
for k, new in PL_FULL.items(): settext(ipl[k], new, "pl", "Jim PL note"); ipl[k]["_redo"] = True
for k, pairs in PL_FIND.items():
    t = ipl[k]["text"]
    for a, b in pairs:
        assert a in t, (k, a, t)
        t = t.replace(a, b, 1)
    settext(ipl[k], t, "pl", "Jim PL note"); ipl[k]["_redo"] = True
for k in PL_REDO_ONLY: ipl[k]["_redo"] = True; log["pl"].setdefault(k, {"why": "glitch retake, text unchanged"})

# tail: fresh[-3:] -> ids pl104..pl106 (the fresh list is shifted by one because of the date-heading fix; ids 0..103 stay as they are)
fpl = json.load(open(FRESH / "ep02_pl2.json", encoding="utf-8"))["items"]
tail_pl = fpl[-3:]
assert tail_pl[0]["text"].startswith("dwudziestego ósmego stycznia"), tail_pl[0]["text"][:40]
NEW_PL = []
for j, f in enumerate(tail_pl):
    n = 104 + j; it = json.loads(json.dumps(ipl["e02pl103"]))
    txt = f["text"].replace("czterdzieści Poniedziałek", "tysiąc dziewięćset czterdziestego roku Poniedziałek")
    it.update({"id": f"e02pl{n:03d}", "text": txt, "seed": 108000 + n, "out": str(ED / "audio" / "ep02_pl2" / f"e02pl{n:03d}.wav"), "par": f["par"]})
    it["exp"] = [ftok(txt)]
    for k in ("status", "why", "heard", "note", "composed", "heard_full"): it.pop(k, None)
    it["_redo"] = True; it["_new"] = True; NEW_PL.append(it); log["pl"][it["id"]] = {"new": txt, "why": "new tail (28-29 Jan)"}
dpl["items"] += NEW_PL

# ---------- EN
den, ien = load("en")
for k, pairs in EN_FIND.items():
    t = ien[k]["text"]
    for a, b in pairs:
        assert a in t, (k, a, t)
        t = t.replace(a, b, 1)
    settext(ien[k], t, "en", "Jim EN note"); ien[k]["_redo"] = True
for keep, drop in EN_MERGE:
    new = ien[keep]["text"].rstrip() + " " + ien[drop]["text"].lstrip()
    settext(ien[keep], new, "en", f"merged with {drop} (Jim: one chunk)"); ien[keep]["_redo"] = True
    den["items"] = [i for i in den["items"] if i["id"] != drop]; log["en"][drop] = {"why": f"dropped, merged into {keep}"}
    try: os.remove(ien[drop]["out"]) if GO else None
    except OSError: pass
for k in EN_REDO_ONLY: ien[k]["_redo"] = True; log["en"].setdefault(k, {"why": "retake, text unchanged"})
fen = json.load(open(FRESH / "ep02_en2.json", encoding="utf-8"))["items"]
tail_en = fen[-4:]
assert tail_en[0]["text"].startswith("January twenty-eighth"), tail_en[0]["text"][:40]
NEW_EN = []
for j, f in enumerate(tail_en):
    n = 128 + j; it = json.loads(json.dumps(ien["e02en127"]))
    it.update({"id": f"e02en{n:03d}", "text": f["text"], "seed": 107000 + n, "out": str(ED / "audio" / "ep02_en2" / f"{n:03d}.wav"), "par": f["par"]})
    it["exp"] = [ftok(it["text"])]
    for k in ("status", "why", "heard", "note", "composed", "heard_full"): it.pop(k, None)
    it["_redo"] = True; it["_new"] = True; NEW_EN.append(it); log["en"][it["id"]] = {"new": it["text"], "why": "new tail (28-29 Jan)"}
den["items"] += NEW_EN

def finish(L, d):
    n = 0
    for it in d["items"]:
        if it.pop("_redo", False):
            if GO:
                try: os.remove(it["out"])
                except OSError: pass
            for k in ("status", "why", "heard", "heard_full", "note"): it.pop(k, None)
            if not it.pop("_new", False): it["seed"] += 31
            n += 1
    print(L, "items", len(d["items"]), "redo", n)

for L, d in (("pl", dpl), ("en", den)): finish(L, d)
for L in ("pl", "en"):
    print("---", L, "changes")
    for k, v in log[L].items(): print(k, "|", v.get("why"), "|", (v.get("new") or "")[:170])
if GO:
    for L, d in (("pl", dpl), ("en", den)):
        f = JD / f"ep02_{L}2.json"; shutil.copy(f, str(f) + ".pre-batch-2026-12-06.bak")
        json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(log, open(ED / "text" / "spoken-overrides-batch-2026-12-06.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WRITTEN")
else:
    print("dry run: nothing written, no wavs deleted")
