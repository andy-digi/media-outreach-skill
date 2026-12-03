#!/usr/bin/env python3
"""Briefing documents, built from the tracker so every line traces to a source.

Interview briefing book, for a spokesperson before an interview with a target.
  briefing.py WORKDIR --target T1
  Covers the interview details, the reporter (beat, recent piece, other pieces, what they
  argued), the angle and why it fits, the key messages with their proof, the likely
  questions with suggested answers, the facts to use with sources, what to avoid (open
  issue, holding line, unconfirmed points), any voice involved (pseudonym only), and the
  fact check to run after the interview.
  Set on the target first: interview {date, format, spokesperson, location},
  likely_questions [{q, answer, fact_ids}], and reporter_notes (what their coverage argues).

Media query briefing, for the client's approver when a reporter asks a question.
  briefing.py WORKDIR --query Q1
  Covers what was asked and by when, what the reporter has already reported, what has been
  said publicly, what can be confirmed, what cannot be shared and why, the proposed
  response, and who approves it.
  Set on the query first: context, can_confirm [..], cannot_share [..], response, approver.

Writes briefing_T1.docx or query_Q1.docx in the workdir, marked draft, with page numbers.
"""
import argparse, os, sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load  # noqa: E402
from build_pack import add_page_number, para, d  # noqa: E402
import fit_case  # noqa: E402


def doc_start(title, sub):
    doc = Document(); st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
    sec = doc.sections[0]
    h = sec.header.paragraphs[0]; h.text = "Draft for review. Confidential."
    h.runs[0].font.color.rgb = RGBColor(0xD3, 0x5E, 0x36)
    add_page_number(sec)
    doc.add_heading(title, 0)
    para(doc, sub, size=10, color="4D4F42")
    return doc


def section(doc, head, lines):
    doc.add_heading(head, 2)
    if not lines:
        para(doc, "[To be completed before the briefing goes to the client.]")
    for ln in lines:
        para(doc, ln)


def interview(data, tid):
    t = next((x for x in data.get("targets", []) if x["id"] == tid), None)
    if not t:
        sys.exit(f"{tid} is not a target in the tracker")
    facts = {f["id"]: f for f in data.get("facts", [])}
    ang = next((a for a in data.get("angles", []) if a["id"] == t.get("angle")), {})
    iv = t.get("interview") or {}
    rp = t.get("recent_piece") or {}
    doc = doc_start(f"Briefing book. {t['name']}, {t['outlet']}",
                    f"{data['company']}. Prepared {d(data.get('run_date'))}. Yellow text is unconfirmed.")
    section(doc, "The interview", [
        f"Date and time. {iv.get('date') or '[to confirm]'}",
        f"Format. {iv.get('format') or t.get('format') or '[to confirm]'}, {t.get('language', 'en')}",
        f"Spokesperson. {iv.get('spokesperson') or '[to confirm]'}",
        f"Location or link. {iv.get('location') or '[to confirm]'}"])
    others = [f"{o.get('title')}, {d(o.get('date'))}. {o.get('url', '')}" for o in t.get("other_pieces", [])]
    section(doc, "The reporter", [
        f"{t['name']}, {t['outlet']}. Beat. {t.get('beat', '')}."
        + ("" if t.get("byline_confirmed") else " [Byline to confirm.]"),
        f"Most relevant recent piece. {rp.get('title', '')}, {d(rp.get('date'))}. {rp.get('url', '')}",
        *(["Other recent pieces."] + others if others else []),
        f"What their coverage argues. {t.get('reporter_notes') or '[to complete from the pieces read]'}"])
    section(doc, "The story we are offering", [
        f"Angle. {ang.get('title', '')}.",
        f"Why it fits this reporter. {t.get('fit_reason', '')}",
        *[f"{k}. {v}" for k, v in fit_case.lines(t, data)]])
    msgs = []
    for m in data.get("messages", []):
        proof = "; ".join(facts[x]["text"] for x in m.get("proof", []) if x in facts)
        msgs.append(f"{m['id']}. {m['text']}" + (f" Proof. {proof}" if proof else ""))
    section(doc, "Key messages", msgs)
    qs = []
    for i, q in enumerate(t.get("likely_questions", []), 1):
        src = ", ".join(q.get("fact_ids", []))
        qs.append(f"Q{i}. {q.get('q')}")
        qs.append(f"Suggested answer. {q.get('answer') or '[to draft]'}" + (f" (facts {src})" if src else ""))
    section(doc, "Likely questions", qs)
    section(doc, "Facts to use, with sources",
            [f"{f['id']}. {f['text']} Source {f.get('source', '')}" + ("" if f.get("approved") else " [not yet confirmed by the client]")
             for f in data.get("facts", [])])
    avoid = []
    if data.get("open_issue"):
        avoid.append(f"An issue is open. If asked, use only the holding line. {data.get('holding_line', '')}")
    avoid += [f"Unconfirmed. {q}" for q in data.get("client_questions", [])]
    section(doc, "What to avoid or hold", avoid or ["Nothing recorded. Check with the client before the interview."])
    vids = {v for p in data.get("pitches", []) if p.get("target_id") == tid for v in p.get("voices", [])}
    vs = [v for v in data.get("voices", []) if v["id"] in vids]
    if vs:
        section(doc, "People taking part", [f"{v['id']}. {v.get('story')}. Agreed formats {', '.join(v.get('formats', []))}. "
                                            f"{'Use the pseudonym only.' if v.get('pseudonym') else ''} Consent {v.get('consent')}."
                                            for v in vs])
    section(doc, "After the interview, the fact check", [
        "Check every quote, name, title, figure and date the reporter sends back against the facts above.",
        "Check any pseudonym and personal detail with the person themselves before replying.",
        "Log what was corrected, and any request that goes beyond what was agreed, in the tracker."])
    fn = os.path.join(args.workdir, f"briefing_{tid}.docx"); doc.save(fn); return fn


def query(data, qid):
    q = next((x for x in data.get("queries", []) if x["id"] == qid), None)
    if not q:
        sys.exit(f"{qid} is not a query in the tracker")
    doc = doc_start(f"Media query. {q.get('outlet')}", f"{data['company']}. Status {q.get('status')}. Yellow text is unconfirmed.")
    section(doc, "The query", [f"Reporter. {q.get('reporter')}, {q.get('outlet')}.", f"Asked. {q.get('asked')}",
                               f"Deadline. {q.get('deadline')}"])
    prior = [c for c in data.get("coverage", []) if c.get("outlet") == q.get("outlet")]
    section(doc, "What the reporter and others have already reported",
            [f"{c['outlet']}, {d(c.get('date'))}. {c['title']}. {c.get('summary', '')} {c.get('url', '')}" for c in prior]
            + ([q["context"]] if q.get("context") else []))
    section(doc, "What can be confirmed", q.get("can_confirm", []))
    section(doc, "What cannot be shared, and why", q.get("cannot_share", []))
    section(doc, "Proposed response", [q.get("response") or "[to draft. Answer only what was asked, in plain facts.]"])
    section(doc, "Approval", [f"Approver. {q.get('approver') or '[one named client approver]'}",
                              "If the client decides not to respond, tell the reporter plainly before the deadline."])
    fn = os.path.join(args.workdir, f"query_{qid}.docx"); doc.save(fn); return fn


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir")
    g = ap.add_mutually_exclusive_group(required=True); g.add_argument("--target"); g.add_argument("--query")
    args = ap.parse_args()
    data = load(args.workdir)
    print("Wrote " + (interview(data, args.target) if args.target else query(data, args.query)))
