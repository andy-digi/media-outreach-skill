#!/usr/bin/env python3
"""Step 4. Score and rank the targets in the tracker.

Four scores, each 1 to 5, kept visible so anyone can challenge a ranking.

  fit       set by Claude during research from the fit_case (beat, interest, news cycle, gap,
            anything else) and summarised in fit_reason. Capped at 3 until the case is complete.
            (How closely the recent piece
            matches the angle). Required; the script will not invent it.
  recency   computed from recent_piece.date against the run date
            5 within 30 days, 4 within 60, 3 within 90, 2 within 180, 1 older or undated
  audience  set by Claude, with audience_reason (does this outlet or channel reach the
            people the client needs). Required.
  language  computed. 5 if the target publishes in a language the client can pitch in and
            the market's main language, 4 if a pitch language but not the main one, 2 otherwise.

Weighted total = fit 0.40, recency 0.25, audience 0.20, language 0.15, out of 5.
Reactive and monitor targets are scored but not ranked for proactive pitching, and while
the tracker has an open issue every proactive target is marked hold.

Usage
  score.py WORKDIR            scores, ranks and saves the tracker, prints the table
"""
import argparse, datetime as dt, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load, save  # noqa: E402
from fit_case import missing as fit_missing  # noqa: E402

W = {"fit": 0.40, "recency": 0.25, "audience": 0.20, "language": 0.15}
MAIN_LANG = {"AU": "en", "UK": "en", "GB": "en", "US": "en", "IN": "en", "SG": "en", "MY": "en", "HK": "zh", "TW": "zh", "CN": "zh", "ID": "id", "TH": "th", "VN": "vi", "JP": "ja", "KR": "ko", "PH": "en"}


def recency(date, run):
    try:
        days = (run - dt.date.fromisoformat(date[:10])).days
    except (TypeError, ValueError):
        return 1, None
    for limit, s in ((30, 5), (60, 4), (90, 3), (180, 2)):
        if days <= limit:
            return s, days
    return 1, days


def language(lang, pitch_langs, main):
    if lang in pitch_langs and lang == main:
        return 5
    return 4 if lang in pitch_langs else 2


def run(data):
    run_date = dt.date.fromisoformat(data.get("run_date", dt.date.today().isoformat()))
    pitch_langs = set(data.get("languages", ["en"]))
    main = MAIN_LANG.get(data.get("market", "SG"), "en")
    missing = []
    for t in data.get("targets", []):
        for k in ("fit", "audience"):
            if not isinstance(t.get(k), (int, float)) or not 1 <= t[k] <= 5:
                missing.append(f"{t['id']} {t.get('name')}: {k} must be a number 1 to 5, with {k}_reason")
        r, days = recency((t.get("recent_piece") or {}).get("date"), run_date)
        t["recency"], t["recency_days"] = r, days
        t["language_score"] = language(t.get("language", "en"), pitch_langs, MAIN_LANG.get(t.get("market") or data.get("market", "SG"), "en"))
    if missing:
        return missing
    for t in data["targets"]:
        # A fit score is only as good as the case behind it. Without the full case it stays at 3 or below.
        gaps = fit_missing(t, run_date) if t.get("mode") == "proactive" else []
        t["fit_used"] = min(t["fit"], 3) if gaps else t["fit"]
        t["fit_capped"] = t["fit_used"] < t["fit"]
        t["score"] = round(t["fit_used"] * W["fit"] + t["recency"] * W["recency"] + t["audience"] * W["audience"]
                           + t["language_score"] * W["language"], 2)
        if t.get("mode") == "proactive":
            t["status"] = "hold" if data.get("open_issue") else t.get("status") if t.get("status") in ("approved", "sent") else "draft"
        else:
            t["status"] = t["mode"]
    pro = sorted([t for t in data["targets"] if t.get("mode") == "proactive"], key=lambda t: -t["score"])
    for i, t in enumerate(pro, 1):
        t["rank"] = i
    for t in data["targets"]:
        if t.get("mode") != "proactive":
            t["rank"] = None
    return []


def table(data):
    rows = sorted(data["targets"], key=lambda t: (t["rank"] is None, t["rank"] or 0, -t["score"]))
    out = ["rank  score  fit rec aud lang  mode       status  target"]
    for t in rows:
        out.append(f"{str(t['rank'] or '-'):>4}  {t['score']:>5}  {(str(t['fit_used']) + ('*' if t.get('fit_capped') else '')):>3} {t['recency']:>3} {t['audience']:>3} {t['language_score']:>4}  "
                   f"{t['mode']:<10} {t['status']:<7} {t['name']}, {t['outlet']}")
    if any(t.get("fit_capped") for t in rows):
        out.append("* fit capped at 3 until the case for the target is complete (tracker.py check lists what is missing)")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir")
    a = ap.parse_args()
    data = load(a.workdir)
    missing = run(data)
    if missing:
        print("Cannot score yet. Set these during research:\n" + "\n".join(missing))
        sys.exit(1)
    save(a.workdir, data)
    print(table(data))


if __name__ == "__main__":
    main()
