#!/usr/bin/env python3
"""Step 1. Turn the coverage in the tracker into the situation brief.

Keeps coverage inside the window (90 days before the run date by default), puts negative
coverage first, flags an open issue, and lists the facts each later step may use. Writes
brief.md in the workdir and prints it.

Usage
  brief.py WORKDIR [--days 90]
"""
import argparse, datetime as dt, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load  # noqa: E402

ORDER = {"negative": 0, "neutral": 1, "positive": 2}


def within(date, start, end):
    try:
        d = dt.date.fromisoformat(date[:10])
    except (TypeError, ValueError):
        return None
    return start <= d <= end


def fmt_date(s):
    try:
        d = dt.date.fromisoformat(s[:10])
        return f"{d.day} {d.strftime('%b %Y')}"
    except (TypeError, ValueError):
        return s or "undated"


def build(data, days):
    end = dt.date.fromisoformat(data.get("run_date", dt.date.today().isoformat()))
    start = end - dt.timedelta(days=days)
    cov = data.get("coverage", [])
    inside = [c for c in cov if within(c.get("date"), start, end)]
    undated = [c for c in cov if within(c.get("date"), start, end) is None]
    inside.sort(key=lambda c: (ORDER.get(c.get("tone"), 1), c.get("date", "")), reverse=False)
    neg = [c for c in inside if c.get("tone") == "negative"]

    L = [f"# Situation brief, {data['company']}", "",
         f"Run date {fmt_date(end.isoformat())}. Coverage window {fmt_date(start.isoformat())} to {fmt_date(end.isoformat())}.", "",
         "## The situation as given", "", data.get("situation", ""), ""]
    if data.get("open_issue") or neg:
        L += ["## Open issue", ""]
        if data.get("open_issue"):
            L += ["An issue is open. No proactive pitching until it is resolved, and every pitch carries the holding line.", ""]
        L += [f"Holding line. {data.get('holding_line') or '[to be agreed with the client before any pitch]'}", ""]
    L += ["## Facts on the public record", ""]
    for f in data.get("facts", []):
        flag = "" if f.get("approved") else " (not yet confirmed by the client)"
        L += [f"{f['id']}. {f['text']} Source {f.get('source', '')}{(', ' + fmt_date(f['date'])) if f.get('date') else ''}{flag}"]
    L += ["", f"## Coverage in the window ({len(inside)} pieces, {len(neg)} negative)", ""]
    for c in inside:
        by = f", {c['author']}" if c.get("author") else ""
        L += [f"{c['id']}. [{c.get('tone', '?')}] {c['outlet']}{by}, {fmt_date(c['date'])}. {c['title']}. {c.get('summary', '')} {c['url']}".rstrip()]
    if undated:
        L += ["", "Undated coverage, check the date before use", ""]
        L += [f"{c['id']}. {c['outlet']}. {c['title']} {c['url']}" for c in undated]
    qs = data.get("client_questions", [])
    if qs:
        L += ["", "## Questions for the client", ""] + [f"{i + 1}. {q}" for i, q in enumerate(qs)]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir"); ap.add_argument("--days", type=int, default=90)
    a = ap.parse_args()
    text = build(load(a.workdir), a.days)
    with open(os.path.join(a.workdir, "brief.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
