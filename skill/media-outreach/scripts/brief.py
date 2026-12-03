#!/usr/bin/env python3
"""Step 1. Turn the coverage in the tracker into the situation brief.

Keeps coverage inside the window (90 days before the run date by default), puts negative
coverage first, flags an open issue and its protocol, lists the peer check, the facts each
later step may use, coverage likely to turn into a media query, the key messages, and the
public moments ahead that an ask can be tied to. Writes
brief.md in the workdir and prints it.

Usage
  brief.py WORKDIR [--days 90]
"""
import argparse, datetime as dt, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load  # noqa: E402

NEEDS = {
    "spokesperson": "the topic's news agenda, the spokesperson's standing (fact kind standing), and a view no one quoted so far has put",
    "human": "voices with consent and client vetting, the evidence behind their experience, and feature and broadcast desks",
    "corporate": "the numbers and what they compare with, a peer check, business and trade desks, and timing",
    "launch": "a competitor gap from the peer check, reviewers and trade titles, and how the product reaches them first",
    "data": "the finding that overturns an assumption, the desk it belongs to, and people inside the data",
    "event": "access rules, who each guest meets, speaker briefings, and the news the event carries",
    "reactive": "reporters on the story in the last 72 hours, a peer check, and who answers follow-ups",
    "issue": "the facts that can be shared, the holding line, and the issue protocol",
}


def month_of(date):
    """A month-only date such as 2026-11 returns (first day, last day); anything else None."""
    import re
    m = re.fullmatch(r"(\d{4})-(\d{2})", (date or "").strip())
    if not m:
        return None
    first = dt.date(int(m[1]), int(m[2]), 1)
    nxt = dt.date(first.year + (first.month == 12), first.month % 12 + 1, 1)
    return first, nxt - dt.timedelta(days=1)


def within(date, start, end):
    span = month_of(date)
    if span:
        return span[0] <= end and span[1] >= start
    try:
        d = dt.date.fromisoformat(date[:10])
    except (TypeError, ValueError):
        return None
    return start <= d <= end


def fmt_date(s):
    span = month_of(s)
    if span:
        return span[0].strftime("%b %Y")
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
    inside.sort(key=lambda c: c.get("date", ""), reverse=True)
    neg = [c for c in inside if c.get("tone") == "negative"]

    mode = data.get("mode", "planned")
    types = data.get("types", []) or (["reactive"] if mode == "reactive" else [])
    L = [f"# Situation brief, {data['company']}", "",
         f"Run date {fmt_date(end.isoformat())}. {'Reactive run.' if mode == 'reactive' else 'Planned cycle.'} "
         f"Coverage window {fmt_date(start.isoformat())} to {fmt_date(end.isoformat())}.", ""]
    if types:
        L += ["Type of outreach. " + ", ".join(types) + ".", ""]
        L += [f"For {t}, the research needs {NEEDS[t]}." for t in types if t in NEEDS] + [""]
    L += [
         "## The situation as given", "", data.get("situation", ""), ""]
    if data.get("open_issue"):
        L += ["## Open issue", ""]
        L += ["An issue is open. No proactive pitching until it is resolved, and every pitch carries the holding line.", ""]
        L += [f"Holding line. {data.get('holding_line') or '[to be agreed with the client before any pitch]'}", ""]
        ip = data.get("issue_protocol") or {}
        L += [f"Media contact. {ip.get('contact') or '[one named client contact for every media enquiry, to be agreed]'}"]
        if ip.get("paused"):
            L += ["Paused until the client lifts it. " + "; ".join(ip["paused"]) + "."]
        L += [""]
    peers = [f for f in data.get("facts", []) if f.get("kind") == "peer_check"]
    if peers or set(types) & {"reactive", "corporate", "launch"}:
        L += ["## Peer check", ""]
        L += [f"{f['id']}. {f['text']} Source {f.get('source', '')}" for f in peers] or \
             ["[No peer check recorded. Check what named peers have and have not announced before any claim of being first or only.]"]
        L += [""]
    standing = [f for f in data.get("facts", []) if f.get("kind") == "standing"]
    if standing or "spokesperson" in types:
        L += ["## Spokesperson standing", ""]
        L += [f"{f['id']}. {f['text']} Source {f.get('source', '')}" for f in standing] or \
             ["[Not yet researched. Find the topics and views the spokesperson already has on record.]"]
        L += [""]
    L += ["## Facts on the public record", ""]
    for f in [f for f in data.get("facts", []) if f.get("kind") not in ("peer_check", "standing")]:
        flag = "" if f.get("approved") else " (not yet confirmed by the client)"
        L += [f"{f['id']}. {f['text']} Source {f.get('source', '')}{(', ' + fmt_date(f['date'])) if f.get('date') else ''}{flag}"]
    L += ["", f"## Coverage in the window ({len(inside)} pieces, newest first)", ""]
    for c in inside:
        by = f", {c['author']}" if c.get("author") else ""
        L += [f"{c['id']}. [{c.get('tone', '?')}] {c['outlet']}{by}, {fmt_date(c['date'])}. {c['title']}. {c.get('summary', '')} {c['url']}".rstrip()]
    L += ["", "## Risk scan", ""]
    neg_undated = [c for c in undated if c.get("tone") == "negative"]
    L += [f"{c['id']}. {c['outlet']}, {fmt_date(c['date'])}. {c['title']}" for c in neg]
    L += [f"{c['id']}. {c['outlet']}, date to confirm. {c['title']}" for c in neg_undated]
    if not (neg or neg_undated):
        L += ["No negative coverage in the window."]
    if data.get("open_issue"):
        L += ["", "The open issue sets the timing. Any pitch waits for the client to lift the pause, and every reporter who covered the issue is likely to ask about it."]
    elif not (neg or neg_undated):
        L += ["Nothing found changes the timing."]
    if undated:
        L += ["", "Undated coverage, check the date before use", ""]
        L += [f"{c['id']}. {c['outlet']}. {c['title']} {c['url']}" for c in undated]
    risky = [c for c in inside if c.get("query_risk")]
    if risky:
        L += ["", "## Likely to turn into a media query", ""]
        L += [f"{c['id']}. {c['outlet']}, {fmt_date(c['date'])}. {c['title']}. {c.get('query_risk') if isinstance(c.get('query_risk'), str) else ''}".rstrip() for c in risky]
    msgs = data.get("messages", [])
    if msgs:
        L += ["", "## Key messages", ""] + [f"{m['id']}. {m['text']}" for m in msgs]
    ahead, waiting = [], []
    for h in data.get("hooks", []):
        try:
            d = dt.date.fromisoformat(h["date"][:10])
        except (KeyError, ValueError):
            waiting.append(h)
            continue
        if end <= d <= end + dt.timedelta(days=120):
            ahead.append((d, h))
    if ahead:
        L += ["", "## Public moments in the next 120 days", ""]
        L += [f"{h['id']}. {fmt_date(d.isoformat())}, {h['name']}. {h['relevance']}" for d, h in sorted(ahead, key=lambda x: x[0])]
    if waiting:
        L += ["", "## Moments waiting on the client (no date yet)", ""]
        L += [f"{h['id']}. {h['name']}. {h['relevance']}" + (f" Prepared line {h['prepared_line']}" if h.get('prepared_line') else "") for h in waiting]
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
