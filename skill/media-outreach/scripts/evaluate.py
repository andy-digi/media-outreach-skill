#!/usr/bin/env python3
"""Step 7. Evaluate the cycle once coverage has run.

Reads the coverage recorded in the tracker's results section and reports it in layers.
  Outputs   pieces, by language, format and tier, and how fast they followed the pitch
  Outtakes  tone, and message pull-through, the share of pieces that carried each key message
  Outcomes  what changed because of the coverage, as recorded in the tracker's outcomes
  Hit rate  which pitched targets ran, which did not, which pieces came unpitched, and
            which pitches still have a follow-up open
Writes evaluation.md in the workdir and prints it. Messages with low pull-through and desks
that did not run are listed for the next cycle's angles.

Record each piece first, after reading it:
  tracker.py add WORKDIR results --json '{"target_id":"T1","outlet":"...","url":"...","date":"YYYY-MM-DD",
      "language":"en","format":"print","tier":"tier1","tone":"positive",
      "messages_carried":["M1","M3"],"voice_used":"V1","headline_led_on":"the figure the desk led on"}'

Usage
  evaluate.py WORKDIR
"""
import argparse, collections, datetime as dt, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load  # noqa: E402


def pct(n, d):
    return f"{round(100 * n / d)}%" if d else "n/a"


def days(a, b):
    try:
        return (dt.date.fromisoformat(b[:10]) - dt.date.fromisoformat(a[:10])).days
    except (TypeError, ValueError):
        return None


def build(data):
    res = data.get("results", [])
    msgs = data.get("messages", [])
    targets = {t["id"]: t for t in data.get("targets", [])}
    pitches = data.get("pitches", [])
    L = [f"# Evaluation, {data['company']}", ""]
    if not res:
        return "\n".join(L + ["No coverage recorded yet. Add each piece to results after reading it.", ""])
    n = len(res)
    L += ["## Outputs", "", f"{n} pieces."]
    for key, label in (("language", "Language"), ("format", "Format"), ("tier", "Tier")):
        c = collections.Counter(r.get(key) or "not recorded" for r in res)
        L += [f"{label}. " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + "."]
    sent = {p["target_id"]: p.get("sent_date") for p in pitches if p.get("sent_date")}
    lags = [d for r in res if r.get("target_id") in sent for d in [days(sent[r["target_id"]], r.get("date"))] if d is not None]
    if lags:
        L += [f"Days from pitch to piece. Median {sorted(lags)[len(lags) // 2]}, fastest {min(lags)}, slowest {max(lags)}."]
    L += ["", "## Outtakes", ""]
    tone = collections.Counter(r.get("tone") or "not recorded" for r in res)
    L += ["Tone. " + ", ".join(f"{k} {v}" for k, v in tone.most_common()) + "."]
    if msgs:
        carried_any = sum(1 for r in res if r.get("messages_carried"))
        L += [f"Message pull-through. {carried_any} of {n} pieces ({pct(carried_any, n)}) carried at least one key message.", ""]
        L += ["| Message | Pieces carrying it | Share |", "|---|---|---|"]
        low = []
        for m in msgs:
            k = sum(1 for r in res if m["id"] in r.get("messages_carried", []))
            L += [f"| {m['id']} {m['text']} | {k} | {pct(k, n)} |"]
            if n and k / n < 0.3:
                low.append(m)
        by_lang = collections.defaultdict(lambda: [0, 0])
        for r in res:
            by_lang[r.get("language", "?")][0] += 1
            by_lang[r.get("language", "?")][1] += 1 if r.get("messages_carried") else 0
        L += ["", "Pull-through by language. " + ", ".join(f"{k} {pct(v[1], v[0])}" for k, v in by_lang.items()) + "."]
    else:
        low = []
        L += ["No key messages recorded, so pull-through cannot be measured. Set them before the next cycle."]
    amp = [r for r in res if r.get("amplified_by")]
    if amp:
        L += [f"Pieces shared by the reporter or outlet on their own social channels. {len(amp)} of {n}."]
    voices = [r for r in res if r.get("voice_used")]
    if voices:
        L += [f"Pieces that used a voice from the story. {len(voices)} of {n}."]
    led = [r for r in res if r.get("headline_led_on")]
    if led:
        L += ["", "What desks led on", ""] + [f"{r['outlet']}. {r['headline_led_on']}" for r in led]
    outs = data.get("outcomes", [])
    L += ["", "## Outcomes", ""]
    L += [f"{o.get('date', '')} {o.get('what', o) if isinstance(o, dict) else o}".strip() + (f" Source {o.get('source')}" if isinstance(o, dict) and o.get("source") else "") for o in outs] \
        or ["None recorded. Record what changed because of the coverage (a client decision, follow-on work, a policy or peer reference), with its source."]
    pitched = {p["target_id"] for p in pitches if p.get("status") in ("sent", "approved") or p.get("sent_date")}
    ran = {r.get("target_id") for r in res if r.get("target_id")}
    L += ["", "## Hit rate", ""]
    if pitched:
        L += [f"{len(pitched & ran)} of {len(pitched)} pitched targets ran ({pct(len(pitched & ran), len(pitched))})."]
        miss = [targets[t] for t in pitched - ran if t in targets]
        if miss:
            L += ["Did not run. " + "; ".join(f"{t['name']}, {t['outlet']}" for t in miss) + "."]
    open_f = [p for p in pitches if p.get("next_followup") and p.get("target_id") not in ran]
    if open_f:
        L += ["Follow-ups still open. " + "; ".join(f"{p['id']} next {p['next_followup']}" for p in open_f) + "."]
    unpitched = [r for r in res if not r.get("target_id") or r.get("target_id") not in pitched]
    if unpitched:
        L += [f"Unpitched or pick-up pieces. {len(unpitched)}."]
    L += ["", "## For the next cycle", ""]
    if low:
        L += ["Messages that under 30% of pieces carried. " + "; ".join(m["text"].rstrip(".") for m in low) + ". Rework how they are proven, or drop them."]
    if led:
        L += ["Write the next release for what desks led on, and place the frame inside it."]
    L += ["Record these as facts and coverage in the next cycle's tracker."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir"); a = ap.parse_args()
    text = build(load(a.workdir))
    with open(os.path.join(a.workdir, "evaluation.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
