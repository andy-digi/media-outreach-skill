#!/usr/bin/env python3
"""The case for pitching a target, checked and written out the same way everywhere.

A target's fit_case holds the evidence behind "why this reporter", in five parts.

  beat        what they cover, shown by at least two pieces from the last six months or
              their author page: {"summary": "...", "pieces": [{title, url, date}], "author_page": url}
  interest    what their coverage keeps returning to, the question it keeps asking or the
              stance it takes, drawn from the pieces read (sceptical of X, follows Y's rules,
              writes about people affected by Z). Not the beat restated.
  news_cycle  the live story that makes the pitch timely now and the question it leaves open
              that the angle answers: {"story", "date", "source", "next_question"}.
              For a feature with no news peg, set {"evergreen": true, "reason": "..."}.
  gap         what their coverage has not yet had that the pitch supplies (a voice, data,
              a case, the operating view, a local angle).
  other       anything else that bears on the pitch, as a list: the section or format they
              file for, their publishing rhythm, events they attend, past contact through the
              client's media list, or what they will ask about first.

The script adds one line itself: whether the reporter has already covered the company,
with tone, read from the coverage in the tracker.
"""
import datetime as dt

STALE_DAYS = 60


def missing(t, run_date=None):
    """Parts of the case that are absent or too thin to stand up."""
    fc = t.get("fit_case") or {}
    out = []
    beat = fc.get("beat") or {}
    pieces = beat.get("pieces") or []
    if not beat.get("summary"):
        out.append("beat summary")
    if run_date:
        def recent(pc):
            try:
                return (run_date - dt.date.fromisoformat(str(pc.get("date", ""))[:10])).days <= 183
            except ValueError:
                return False
        pieces = [pc for pc in pieces if recent(pc)]
    if len(pieces) < 2 and not beat.get("author_page"):
        out.append("beat evidence (two pieces from the last six months, or the author page)")
    if not fc.get("interest"):
        out.append("interest (what their coverage keeps returning to)")
    nc = fc.get("news_cycle") or {}
    if nc.get("evergreen"):
        if not nc.get("reason"):
            out.append("news_cycle reason for an evergreen pitch")
    else:
        for k in ("story", "date", "source", "next_question"):
            if not nc.get(k):
                out.append(f"news_cycle {k}")
        if nc.get("date") and run_date:
            try:
                age = (run_date - dt.date.fromisoformat(str(nc["date"])[:10])).days
                if age > STALE_DAYS:
                    out.append(f"news_cycle is {age} days old; find what is live now or mark the pitch evergreen")
            except ValueError:
                out.append("news_cycle date (YYYY-MM-DD)")
    if not fc.get("gap"):
        out.append("gap (what their coverage has not had that the pitch supplies)")
    return out


def prior_coverage(t, data):
    name = (t.get("name") or "").strip().lower()
    hits = [c for c in data.get("coverage", []) if name and (c.get("author") or "").strip().lower() == name]
    if not hits:
        return ""
    parts = [f"{c['id']} {c.get('tone', '?')}, {c.get('date', '')}, {c.get('title', '')}" for c in hits]
    neg = any(c.get("tone") == "negative" for c in hits)
    return (f"Has covered {data.get('company', 'the company')} before ({'; '.join(parts)})."
            + (" Expect the first question to be about that piece." if neg else ""))


def _d(s):
    try:
        x = dt.date.fromisoformat(str(s)[:10])
        return f"{x.day} {x.strftime('%b %Y')}"
    except ValueError:
        return str(s or "")


def _s(s):
    s = (s or "").strip()
    return s if not s or s[-1] in ".?!" else s + "."


def lines(t, data):
    """The case as labelled sentences, for the pack, the briefing and the spreadsheet."""
    fc = t.get("fit_case") or {}
    beat = fc.get("beat") or {}
    L = []
    if beat:
        ev = "; ".join(f"{p.get('title', '')} ({_d(p.get('date'))})" for p in beat.get("pieces", []))
        L.append(("Beat", (_s(beat.get("summary", "")) + (f" Shown by {ev}." if ev else "")
                           + (f" Author page {beat['author_page']}." if beat.get("author_page") else "")).strip()))
    if fc.get("interest"):
        L.append(("Interest", _s(fc["interest"])))
    nc = fc.get("news_cycle") or {}
    if nc.get("evergreen"):
        L.append(("News cycle", f"No news peg. {nc.get('reason', '')}"))
    elif nc:
        L.append(("News cycle", f"{nc.get('story', '')} ({_d(nc.get('date'))}, {nc.get('source', '')}). "
                                f"The question it leaves open. {_s(nc.get('next_question', ''))}"))
    if fc.get("gap"):
        L.append(("Gap we fill", _s(fc["gap"])))
    other = list(fc.get("other") or [])
    pc = prior_coverage(t, data)
    if pc:
        other.append(pc)
    if other:
        L.append(("Also", " ".join(o.rstrip(".") + "." for o in other)))
    gaps = missing(t, None)
    if gaps:
        L.append(("Still to research", _s(", ".join(gaps))))
    return L


def text(t, data):
    return "\n".join(f"{k}. {v}" for k, v in lines(t, data))
