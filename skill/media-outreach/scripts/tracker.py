#!/usr/bin/env python3
"""Outreach tracker: one JSON file per cycle that every step reads and writes.

Usage
  tracker.py init  WORKDIR --company NAME --situation TEXT [--languages en,zh] [--market SG] [--mode planned|reactive]
                                                       [--type spokesperson,human,corporate,launch,data,event,reactive,issue]
  tracker.py add   WORKDIR SECTION --json '{...}'      (SECTION: facts, coverage, angles, targets, pitches,
                                                        messages, voices, hooks, results)
  tracker.py add   WORKDIR SECTION --file items.json   (a list of objects)
  tracker.py set   WORKDIR KEY --json VALUE            (top level keys, e.g. holding_line, open_issue)
  tracker.py pick  WORKDIR A1 A2                       (marks angles as picked by a person)
  tracker.py check WORKDIR                             (validates required fields; exit 1 on problems)
  tracker.py show  WORKDIR [SECTION]

Every record gets an id. Records with the same key (url for coverage, name plus outlet for
targets) are merged, not duplicated, so a rerun of the research updates the tracker in place.
"""
import argparse, datetime as dt, json, os, re, sys

FILE = "outreach.json"
SECTIONS = {
    "facts": ("F", lambda r: (r.get("text", "").strip().lower(),)),
    "coverage": ("C", lambda r: (norm_url(r.get("url", "")),)),
    "angles": ("A", lambda r: (r.get("title", "").strip().lower(),)),
    "targets": ("T", lambda r: (r.get("name", "").strip().lower(), r.get("outlet", "").strip().lower())),
    "pitches": ("P", lambda r: (r.get("target_id", ""), r.get("language", "en"))),
    "messages": ("M", lambda r: (r.get("text", "").strip().lower(),)),
    "voices": ("V", lambda r: (r.get("name", "").strip().lower(), r.get("story", "").strip().lower()[:60])),
    "hooks": ("H", lambda r: (r.get("name", "").strip().lower(), r.get("date", ""))),
    "results": ("R", lambda r: (norm_url(r.get("url", "")),)),
}
REQUIRED = {
    "facts": ["text", "source"],
    "coverage": ["title", "outlet", "url", "date", "tone"],
    "angles": ["title", "rests_on", "best_fit", "timing"],
    "targets": ["type", "name", "outlet", "beat", "language", "recent_piece", "angle", "mode", "contact_source"],
    "pitches": ["target_id", "language", "subject", "body"],
    "messages": ["text"],
    "voices": ["name", "story", "consent", "source"],
    "hooks": ["name", "date", "relevance", "source"],
    "results": ["outlet", "url", "date", "language", "format"],
}
FORMATS = {"print", "online", "tv", "radio", "podcast", "newsletter", "video", "social"}
TIERS = {"tier1", "trade", "vertical", "regional", "community"}
OFFERS = {"interview", "exclusive", "data", "voice", "review_unit", "event_access", "byline", "briefing", "statement"}
CONSENT = {"yes", "pending", "no"}
TYPES_OUTREACH = {"spokesperson", "human", "corporate", "launch", "data", "event", "reactive", "issue"}
TONES = {"positive", "neutral", "negative"}
MODES = {"proactive", "reactive", "monitor"}
TYPES = {"journalist", "creator", "voice"}


def norm_url(u):
    u = re.sub(r"[?#].*$", "", u.strip())
    return u.rstrip("/").lower()


def path(workdir):
    return os.path.join(workdir, FILE)


def load(workdir):
    p = path(workdir)
    if not os.path.exists(p):
        sys.exit(f"No tracker at {p}. Run: tracker.py init {workdir} --company ... --situation ...")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(workdir, data):
    data["updated"] = dt.datetime.now().isoformat(timespec="seconds")
    tmp = path(workdir) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path(workdir))


def next_id(items, prefix):
    n = [int(i["id"][1:]) for i in items if re.fullmatch(prefix + r"\d+", i.get("id", ""))]
    return f"{prefix}{(max(n) if n else 0) + 1}"


def add(data, section, rec):
    prefix, key = SECTIONS[section]
    items = data.setdefault(section, [])
    k = key(rec)
    for it in items:
        if key(it) == k and any(k):
            it.update({a: b for a, b in rec.items() if b not in (None, "")})
            return it["id"], "updated"
    rec = dict(rec)
    rec.setdefault("id", next_id(items, prefix))
    rec.setdefault("added", dt.date.today().isoformat())
    items.append(rec)
    return rec["id"], "added"


def problems(data):
    out = []
    for section, req in REQUIRED.items():
        for r in data.get(section, []):
            rid = r.get("id", "?")
            for f in req:
                if r.get(f) in (None, "", [], {}):
                    out.append(f"{section} {rid}: missing {f}")
            if section == "coverage" and r.get("tone") not in TONES:
                out.append(f"coverage {rid}: tone must be one of {sorted(TONES)}")
            if section == "targets":
                if r.get("mode") not in MODES:
                    out.append(f"targets {rid}: mode must be one of {sorted(MODES)}")
                if r.get("type") not in TYPES:
                    out.append(f"targets {rid}: type must be one of {sorted(TYPES)}")
                rp = r.get("recent_piece") or {}
                for f in ("title", "url", "date"):
                    if not rp.get(f):
                        out.append(f"targets {rid}: recent_piece missing {f}")
                cs = (r.get("contact_source") or "").lower()
                if cs and not any(w in cs for w in ("media list", "published", "desk", "database", "contact page", "official")):
                    out.append(f"targets {rid}: contact_source must be the client's media list, a media database or a published desk, not '{r.get('contact_source')}'")
                if r.get("angle") and r["angle"] not in {a["id"] for a in data.get("angles", [])}:
                    out.append(f"targets {rid}: angle {r['angle']} is not in angles")
            if section == "angles":
                fact_ids = {f["id"] for f in data.get("facts", [])}
                for fid in r.get("rests_on", []):
                    if fid not in fact_ids:
                        out.append(f"angles {rid}: rests_on {fid} is not in facts")
            if section == "pitches":
                if r.get("target_id") not in {t["id"] for t in data.get("targets", [])}:
                    out.append(f"pitches {rid}: target {r.get('target_id')} is not in targets")
    for t in data.get("targets", []):
        rid = t.get("id", "?")
        if t.get("format") and t["format"] not in FORMATS:
            out.append(f"targets {rid}: format must be one of {sorted(FORMATS)}")
        if t.get("tier") and t["tier"] not in TIERS:
            out.append(f"targets {rid}: tier must be one of {sorted(TIERS)}")
        bad = [o for o in t.get("offer", []) if o not in OFFERS]
        if bad:
            out.append(f"targets {rid}: offer {bad} not in {sorted(OFFERS)}")
    excl = {}
    for t in data.get("targets", []):
        if "exclusive" in t.get("offer", []):
            excl.setdefault(t.get("angle"), []).append(t["id"])
    for ang, ids in excl.items():
        if len(ids) > 1:
            out.append(f"angle {ang}: exclusive offered to {', '.join(ids)}. An exclusive goes to one outlet per angle")
    voices = {v["id"]: v for v in data.get("voices", [])}
    for v in voices.values():
        if v.get("consent") not in CONSENT:
            out.append(f"voices {v['id']}: consent must be one of {sorted(CONSENT)}")
    msg_ids = {m["id"] for m in data.get("messages", [])}
    for p in data.get("pitches", []):
        for vid in p.get("voices", []):
            v = voices.get(vid)
            if not v:
                out.append(f"pitches {p['id']}: voice {vid} is not in voices")
            elif v.get("consent") != "yes" or not v.get("client_vetted"):
                out.append(f"pitches {p['id']}: voice {vid} cannot be offered until consent is yes and the client has vetted the person")
    for r in data.get("results", []):
        for mid in r.get("messages_carried", []):
            if mid not in msg_ids:
                out.append(f"results {r['id']}: message {mid} is not in messages")
        if r.get("target_id") and r["target_id"] not in {t["id"] for t in data.get("targets", [])}:
            out.append(f"results {r['id']}: target {r['target_id']} is not in targets")
    if data.get("open_issue") and not data.get("holding_line"):
        out.append("open_issue is set but there is no holding_line")
    if data.get("open_issue") and not (data.get("issue_protocol") or {}).get("contact"):
        out.append("open_issue is set but issue_protocol has no single media contact. Ask the client who answers media")
    types = set(data.get("types", [])) | ({"reactive"} if data.get("mode") == "reactive" else set())
    kinds = {f.get("kind") for f in data.get("facts", [])}
    bad_types = types - TYPES_OUTREACH
    if bad_types:
        out.append(f"types {sorted(bad_types)} not in {sorted(TYPES_OUTREACH)}")
    if types & {"reactive", "corporate", "launch"} and "peer_check" not in kinds:
        out.append("this type of outreach needs a peer check fact (kind peer_check), what named peers have or have not announced")
    if "spokesperson" in types and "standing" not in kinds:
        out.append("spokesperson outreach needs the spokesperson's standing as a fact (kind standing), the topics and views they already have on record")
    if "human" in types and not any(v.get("consent") == "yes" and v.get("client_vetted") for v in data.get("voices", [])):
        out.append("human story outreach needs at least one voice with consent yes and client vetting before pitches go out")
    if "issue" in types and not data.get("open_issue"):
        out.append("issue outreach is set but open_issue is false. Set it, with the holding line and issue protocol")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("workdir"); p.add_argument("--company", required=True)
    p.add_argument("--situation", required=True); p.add_argument("--languages", default="en")
    p.add_argument("--market", default="SG"); p.add_argument("--run-date", default=dt.date.today().isoformat())
    p.add_argument("--mode", choices=["planned", "reactive"], default="planned")
    p.add_argument("--type", default="", help="comma list: " + ", ".join(sorted(TYPES_OUTREACH)))
    p = sub.add_parser("add"); p.add_argument("workdir"); p.add_argument("section", choices=SECTIONS)
    g = p.add_mutually_exclusive_group(required=True); g.add_argument("--json"); g.add_argument("--file")
    p = sub.add_parser("set"); p.add_argument("workdir"); p.add_argument("key"); p.add_argument("--json", required=True)
    p = sub.add_parser("pick"); p.add_argument("workdir"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("check"); p.add_argument("workdir")
    p = sub.add_parser("show"); p.add_argument("workdir"); p.add_argument("section", nargs="?")
    a = ap.parse_args()

    if a.cmd == "init":
        os.makedirs(a.workdir, exist_ok=True)
        if os.path.exists(path(a.workdir)):
            sys.exit(f"{path(a.workdir)} already exists. Use add or set.")
        save(a.workdir, {"company": a.company, "situation": a.situation, "market": a.market,
                         "languages": [x.strip() for x in a.languages.split(",") if x.strip()],
                         "run_date": a.run_date, "mode": a.mode,
                         "types": [x.strip() for x in a.type.split(",") if x.strip()], "open_issue": False, "holding_line": "",
                         "issue_protocol": {}, "facts": [], "coverage": [], "angles": [], "targets": [],
                         "pitches": [], "messages": [], "voices": [], "hooks": [], "results": [],
                         "client_questions": []})
        print(f"Created {path(a.workdir)}")
        return
    data = load(a.workdir)
    if a.cmd == "add":
        recs = json.loads(a.json) if a.json else json.load(open(a.file, encoding="utf-8"))
        recs = recs if isinstance(recs, list) else [recs]
        for r in recs:
            rid, how = add(data, a.section, r)
            print(f"{a.section} {rid} {how}")
        save(a.workdir, data)
    elif a.cmd == "set":
        data[a.key] = json.loads(a.json); save(a.workdir, data); print(f"set {a.key}")
    elif a.cmd == "pick":
        ids = set(a.ids)
        for ang in data.get("angles", []):
            ang["picked"] = ang["id"] in ids
        save(a.workdir, data); print("picked " + ", ".join(sorted(ids)))
    elif a.cmd == "check":
        pr = problems(data)
        print("\n".join(pr) if pr else "Tracker passes all checks.")
        sys.exit(1 if pr else 0)
    elif a.cmd == "show":
        print(json.dumps(data.get(a.section) if a.section else data, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
