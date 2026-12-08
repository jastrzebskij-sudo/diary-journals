#!/usr/bin/env python3
"""mk_prereqs.py [EP ...]            regenerate Episode-NN_prereqs.json (Ep2-19 by default), the checklist block in each Episode-NN_storyboard.md,
                                    and Episodes/_series/00-Series-Overview.md (series storyboard).
mk_prereqs.py set EP ITEM STATE [note...]   set a MANUAL item (STATE = done | open | na), e.g.  set 3 text_gate done "Jim reviewed 2026-12-09"
Template of items: Episodes/_series/Prereq-Template.json (add an item there and it appears for every episode not yet produced; this is how retro lessons roll forward).
Auto items are computed from files each run; manual items keep the state stored in Episode-NN_prereqs.json.
`blocks`: voice = must be done before voice generation starts; video = before Ditto/compose; release = before packaging.  Episode is READY (to produce) when every `voice` item is done/na."""
import sys, os, re, json, glob, datetime, unicodedata
sys.path.insert(0, "D:/Claude/Projects/Diary/tools"); import epaths as E
SER = E.SERIES; TODAY = datetime.date.today().isoformat()
TEMPLATE = SER + "/Prereq-Template.json"
DEFAULT_TEMPLATE = [
 {"id": "scope", "label": "Scope and boundaries set (partition.json)", "auto": True, "blocks": "voice"},
 {"id": "script_cut", "label": "Scripts (EN/PL) start and end at the partition's first and last entry", "auto": True, "blocks": "voice"},
 {"id": "boundary", "label": "Previous episode's last entry precedes this episode's first entry", "auto": True, "blocks": "voice"},
 {"id": "title", "label": "Title confirmed (not a working title)", "auto": True, "blocks": "release"},
 {"id": "jobs", "label": "Spoken-text jobs generated (EN and PL)", "auto": True, "blocks": "voice"},
 {"id": "text_flow", "label": "Text-only flow files generated (EN and PL)", "auto": True, "blocks": "voice"},
 {"id": "flags", "label": "All flow-file questions (Q:) answered in the JIM cell", "auto": True, "blocks": "voice"},
 {"id": "text_gate", "label": "Gate 1: text flow reviewed by Jim (spoken text, dates, numbers, names)", "auto": False, "blocks": "voice"},
 {"id": "respell", "label": "New names/places reviewed for EN respellings", "auto": False, "blocks": "voice", "lesson": "Ep2: names keep plain Polish spelling in EN voice; places get respellings"},
 {"id": "audio_gate", "label": "Gate 2: audio flow reviewed by Jim (clips played, pronunciation, pauses)", "auto": False, "blocks": "video", "lesson": "Ep2: 4 review rounds, most audio; review audio before any video render"},
 {"id": "intro_outro", "label": "Intro/outro newsreel chosen from the global events (and clip trimmed)", "auto": False, "blocks": "video"},
 {"id": "rights", "label": "Rights Register entries for intro/outro audio, images and clippings", "auto": False, "blocks": "video"},
 {"id": "photos", "label": "Photo/image cues listed (Episode-NN_photos.json) or confirmed none", "auto": False, "blocks": "video", "lesson": "Ep2: cue indices differ per language; check each cue against caption text"},
 {"id": "journal_pages", "label": "Journal page half-pages and scroll alignment checked (pages_pl.json vs audio)", "auto": False, "blocks": "release", "lesson": "Ep2: page flips drifted after audio edits; remap after every audio change"},
 {"id": "release_gate", "label": "Gate 3: video candidate reviewed (image choices, page/audio alignment)", "auto": False, "blocks": "release"},
]
if not os.path.exists(TEMPLATE): json.dump(DEFAULT_TEMPLATE, open(TEMPLATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
TPL = json.load(open(TEMPLATE, encoding="utf-8"))
PART = json.load(open(E.partition(), encoding="utf-8")); PART = PART["value"] if isinstance(PART, dict) else PART
EN_M = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
ROM = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XI":11,"XII":12}
MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def prow(n): return next((x for x in PART if x["ep"] == n), None)
def fmt(e): return f"{e[1]} {MN[e[0]-1]}"
def entry_dates(path):
    out = []
    for ln in open(path, encoding="utf-8-sig").read().splitlines():
        m = re.match(r"^(?:\w+,\s+)?([A-Z][a-z]+) (\d{1,2})(?!\d)(?:,? (\d{4}))?", ln.strip())
        if m and m.group(1) in EN_M:
            out.append((int(m.group(3) or 0), EN_M[m.group(1)], int(m.group(2)))); continue
        m = re.match(r"^(\d{1,2})/([IVX]+)/(\d{4})", ln.strip())
        if m and m.group(2) in ROM: out.append((int(m.group(3)), ROM[m.group(2)], int(m.group(1))))
    return out
def flow_questions(n):
    q = c = 0; rows = []
    for L in ("PL", "EN"):
        p = E.flow(n, L)
        if not os.path.exists(p): continue
        for ln in open(p, encoding="utf-8").read().split("\n"):
            if not ln.startswith("| `e"): continue
            cs = re.split(r"(?<!\\)\|", ln)
            if len(cs) < 11: continue
            jim, cl = cs[-3].strip(), cs[-2].strip()
            for m in re.finditer(r"([QC]): ", cl):
                if m.group(1) == "Q" and not jim: q += 1; rows.append(cs[1].strip().strip("`"))
                elif m.group(1) == "C" and not jim: c += 1
    return q, c, rows
def events_for(n):
    p = r"D:\Claude\Projects\Diary\Newsreel-Candidates.md"; out = []; on = False
    if not os.path.exists(p): return out
    for ln in open(p, encoding="utf-8").read().splitlines():
        if ln.startswith("## "): on = bool(re.match(rf"## Ep{n}\b", ln)); continue
        m = re.match(r"- \*\*(INTRO|OUTRO) #(\d+): (.*?)\*\* \(([^)]*)\)", ln)
        if on and m and m.group(3).strip().lower() != "none": out.append({"role": f"{m.group(1)} #{m.group(2)}", "event": m.group(3).strip(), "date": m.group(4)})
    return out
def auto_state(n, it, part):
    i = it["id"]; ed = E.epdir(n); N = f"{n:02d}"
    if i == "scope": return ("done", f"{fmt(part['first_entry'])} – {fmt(part['last_entry'])}, pages {part['first_page']} → {part['last_page']}") if part else ("open", "not in partition.json")
    if i == "script_cut":
        d = entry_dates(f"{ed}/text/script-EN.txt")
        if not d: return "open", "no dated headings found in script-EN.txt"
        f, l = (d[0][1], d[0][2]), (d[-1][1], d[-1][2])
        ok = f == tuple(part["first_entry"]) and l == tuple(part["last_entry"])
        return ("done" if ok else "open"), (f"script {fmt(f)} – {fmt(l)}" if ok else f"MISMATCH: script {fmt(f)} – {fmt(l)} vs partition {fmt(part['first_entry'])} – {fmt(part['last_entry'])}")
    if i == "boundary":
        pv = prow(n - 1)
        if not pv or not pv.get("last_entry"): return "done", "previous episode is Ep1 (released)"
        ok = (year_of(n-1, pv["last_entry"]), *pv["last_entry"]) < (year_of(n, part["first_entry"]), *part["first_entry"])
        return ("done" if ok else "open"), f"Ep{n-1} ends {fmt(pv['last_entry'])}; this starts {fmt(part['first_entry'])}"
    if i == "title":
        t = part["title_en"]; return ("open", f"working title: “{t}”") if "working" in t else ("done", t)
    if i == "jobs": ok = all(os.path.exists(f"{E.jobs(n)}/ep{N}_{l}2.json") for l in ("en", "pl")); return ("done" if ok else "open"), ""
    if i == "text_flow": ok = all(os.path.exists(E.flow(n, l)) for l in ("EN", "PL")); return ("done" if ok else "open"), ""
    if i == "flags":
        q, c, rows = flow_questions(n); return ("done" if q == 0 else "open"), f"{q} open question(s) (Q:){' on ' + ', '.join(rows[:6]) + (' …' if len(rows) > 6 else '') if q else ''}; {c} confirmation(s) (C:, default yes)"
    return "open", ""
def build(n):
    part = prow(n); pf = f"{E.epdir(n)}/Episode-{n:02d}_prereqs.json"; old = {}
    if os.path.exists(pf): old = {x["id"]: x for x in json.load(open(pf, encoding="utf-8"))["items"]}
    items = []
    for it in TPL:
        o = old.get(it["id"], {})
        if it.get("auto"): st, note = auto_state(n, it, part)
        else:
            st, note = o.get("state", "open"), o.get("note", "")
            if it["id"] == "photos" and os.path.exists(E.photos(n)) and st == "open": st, note = "done", "Episode-%02d_photos.json present" % n
            if n == 2 and not o: st, note = {"audio_gate": ("open", "Ep2 v10 in Jim's review"), "release_gate": ("open", "Ep2 v10 in Jim's review"), "journal_pages": ("open", "remap to v10 audio after Ep2 PL/EN compose")}.get(it["id"], ("done", "Ep2 built before this structure existed"))
        items.append({"id": it["id"], "label": it["label"], "state": st, "auto": bool(it.get("auto")), "blocks": it["blocks"], "note": note, "lesson": it.get("lesson", ""), **({"updated": o.get("updated")} if o.get("updated") else {})})
    q, c, _ = flow_questions(n)
    ready = all(x["state"] in ("done", "na") for x in items if x["blocks"] == "voice")
    ready_video = ready and all(x["state"] in ("done", "na") for x in items if x["blocks"] == "video")
    ev = events_for(n)
    doc = {"episode": n, "title": part["title_en"] if part else "", "generated": TODAY, "ready_for_voice": ready, "ready_for_video": ready_video,
           "open_voice": [x["id"] for x in items if x["blocks"] == "voice" and x["state"] == "open"], "open_questions": q, "open_confirmations": c, "global_events": ev, "items": items}
    json.dump(doc, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return doc
BOX = {"done": "x", "na": "x", "open": " "}
def storyboard_block(n, d, part):
    N = f"{n:02d}"; L = [f"<!-- PREREQS:START (generated by tools\\mk_prereqs.py from Episode-{N}_prereqs.json; edit states with `mk_prereqs.py set`) -->", "## Prerequisites",
         f"**{'READY for voice' if d['ready_for_voice'] else 'NOT READY for voice'}** · {'ready for video' if d['ready_for_video'] else 'not ready for video'} · open questions: {d['open_questions']} (confirmations with default yes: {d['open_confirmations']}) · updated {d['generated']}", "",
         f"Working files: [PL flow](Episode-{N}_PL_flow.md) · [EN flow](Episode-{N}_EN_flow.md) · [prerequisites JSON](Episode-{N}_prereqs.json) · [spoken-text overrides and logs](text/)", ""]
    for gate in ("voice", "video", "release"):
        its = [x for x in d["items"] if x["blocks"] == gate]
        L.append(f"**Before {'voice generation' if gate == 'voice' else 'video render' if gate == 'video' else 'release'}**")
        for x in its: L.append(f"- [{BOX[x['state']]}] {x['label']}" + (f" — {x['note']}" if x["note"] else "") + (" *(auto)*" if x["auto"] else ""))
        L.append("")
    if d["global_events"]:
        L.append("**Global events in this period (intro/outro candidates)**")
        for e in d["global_events"]: L.append(f"- {e['role']}: {e['event']} ({e['date']})")
        L.append("")
    L.append("<!-- PREREQS:END -->"); return "\n".join(L)
def write_storyboard(n, d, part):
    p = E.storyboard(n)
    if not os.path.exists(p): return
    s = open(p, encoding="utf-8").read(); blk = storyboard_block(n, d, part)
    s = re.sub(r"(?s)<!-- PREREQS:START.*?<!-- PREREQS:END -->", lambda m: blk, s) if "<!-- PREREQS:START" in s else re.sub(r"(?m)^(- \*\*Status:\*\*.*)$", lambda m: m.group(1) + "\n\n" + blk, s, count=1)
    sc = f"- **Scope:** {fmt(part['first_entry'])} {year_of(n, part['first_entry'])} – {fmt(part['last_entry'])} {year_of(n, part['last_entry'])} · pages {part['first_page']} → {part['last_page']}"
    s = re.sub(r"(?m)^- \*\*Scope:\*\* .*?(?= · folder)", lambda m: sc, s, count=1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
def year_of(n, e):
    # year from the old overview: Ep1-2 start 1939; Jan-Dec 1940 until Dec 1940; 1941 from Jan 1941 (Ep10 ends 19 Jan 1941); Ep19 ends 30 Jan 1942
    y = 1939 if n <= 2 and e[0] == 12 or n == 1 else None
    if y: return y
    if n <= 10: return 1940 if not (n == 10 and e[0] == 1) else 1941
    if n >= 19: return 1941 if e[0] == 12 else 1942
    return 1941
def overview(docs):
    old = open(SER + "/00-Series-Overview.md", encoding="utf-8").read(); tail = old[old.index("## Research files keyed"):] if "## Research files keyed" in old else ""
    L = ["# Stefan Pisulewski's Diary: Series Storyboard (19 episodes)", "",
         f"**Generated {TODAY}** by `tools\\mk_prereqs.py` from `Episodes\\_series\\partition.json` (single source of truth for scope), each episode's `Episode-NN_prereqs.json`, and `Newsreel-Candidates.md`. Do not edit the table by hand; change states with `mk_prereqs.py set EP ITEM STATE` or answer questions in the flow files. Decisions and their reasons: [Decision-Log.md](Decision-Log.md). Retrospectives: [Series-Retro-Log.md](Series-Retro-Log.md). Item template: [Prereq-Template.json](Prereq-Template.json).", "",
         "Process per episode: **Gate 1** text flow (Jim reviews spoken text; questions `Q:` answered in the JIM cell) → voice generation → **Gate 2** audio flow (clips played standalone) → video (Ditto + compose) → **Gate 3** video candidate (images, page/audio alignment) → release. READY = every pre-voice prerequisite is done.", "",
         "| Ep | Title (EN / PL) | Dates covered | Pages | Global events (intro/outro candidates) | Ready? | Open Q | Storyboard | Flow files |", "|--:|---|---|---|---|---|--:|---|---|"]
    tot_en = tot_pl = 0
    for part in PART:
        n = part["ep"]; d = docs.get(n)
        if n == 1:
            L.append(f"| 1 | Invasion and Flight / Inwazja i ucieczka | 1 Sep 1939 – 14 Dec 1939 | {part['first_page']} → {part['last_page']} | (released) | released | – | [storyboard](../{part['folder']}/Episode-01_storyboard.md) | – |"); continue
        ev = "; ".join(sorted({e['event'] for e in d['global_events'] if e['role'].startswith('INTRO')})[:2]) if d else ""
        rdy = ("**READY**" if d["ready_for_voice"] else f"blocked ({len(d['open_voice'])})") if d else ""
        N = f"{n:02d}"
        L.append(f"| {n} | {part['title_en']} / {part['title_pl']} | {fmt(part['first_entry'])} {year_of(n, part['first_entry'])} – {fmt(part['last_entry'])} {year_of(n, part['last_entry'])} | {part['first_page']} → {part['last_page']} | {ev or '(none chosen yet)'} | {rdy} | {d['open_questions'] if d else ''} | [storyboard](../{part['folder']}/Episode-{N}_storyboard.md) | [PL](../{part['folder']}/Episode-{N}_PL_flow.md) · [EN](../{part['folder']}/Episode-{N}_EN_flow.md) |")
    L += ["", "Word counts and estimated runtimes: see each episode's storyboard (they are refreshed when the scope changes).", ""]
    open(SER + "/00-Series-Overview.md", "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n" + tail)
def main():
    a = sys.argv[1:]
    if a and a[0] == "set":
        n = int(a[1]); item, st = a[2], a[3]; note = " ".join(a[4:]); assert st in ("done", "open", "na")
        pf = f"{E.epdir(n)}/Episode-{n:02d}_prereqs.json"; d = json.load(open(pf, encoding="utf-8")); x = next(i for i in d["items"] if i["id"] == item)
        assert not x["auto"], "auto items are computed"; x["state"] = st; x["note"] = note; x["updated"] = TODAY
        json.dump(d, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1); a = [str(n)]
    eps = [int(x) for x in a] if a else list(range(2, 20)); docs = {}
    for n in range(2, 20):
        if n in eps or os.path.exists(f"{E.epdir(n)}/Episode-{n:02d}_prereqs.json"):
            docs[n] = build(n) if n in eps else json.load(open(f"{E.epdir(n)}/Episode-{n:02d}_prereqs.json", encoding="utf-8"))
    for n in eps: write_storyboard(n, docs[n], prow(n))
    overview(docs)
    for n in sorted(docs): d = docs[n]; print(f"Ep{n:2d} {'READY  ' if d['ready_for_voice'] else 'blocked'} openQ={d['open_questions']:2d} C={d['open_confirmations']:2d} blockers(voice)={','.join(d['open_voice'])}")
main()
