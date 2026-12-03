#!/usr/bin/env python3
"""Steps 4 to 6 output. Build the review pack from the tracker.

Writes three files to the workdir:
  tracker.xlsx   Targets (ranked, scores visible), Coverage, Angles, Facts, Pitches, Questions
  pitches.docx   every pitch with its target, the reason for the pitch, the holding line,
                 placeholders highlighted yellow, a draft marking and page numbers
  plan.md        the outreach plan in the order of the sample deck: situation, workflow,
                 angles, journalists, creators, pitches, what was checked, what the client confirms

Usage
  build_pack.py WORKDIR
"""
import argparse, datetime as dt, os, re, sys

from docx import Document
from docx.enum.text import WD_COLOR_INDEX, WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(__file__))
from tracker import load  # noqa: E402
import fit_case  # noqa: E402

STEPS = [("Brief", "AI pulls company releases, 90 days of coverage on the company and the topic, and a risk scan", "Person sets what can be said"),
         ("Angles", "AI proposes angles from the product, the news, and each outlet's agenda", "Person picks two or three"),
         ("Find", "AI searches six months of bylines and records one relevant piece per target", ""),
         ("Rank", "Targets scored on fit, recency, audience, and language", ""),
         ("Draft", "AI drafts a pitch per target, in Chinese where the outlet writes in Chinese", ""),
         ("Check", "Person opens every cited article, confirms beats, and checks the Chinese", "Needs client approval"),
         ("Send", "Sent on agreed timing and logged. Replies feed the next cycle", "Needs client approval")]


def d(s):
    try:
        x = dt.date.fromisoformat((s or "")[:10]); return f"{x.day} {x.strftime('%b %Y')}"
    except ValueError:
        return s or ""


def xlsx(data, fn):
    wb = Workbook(); head = Font(bold=True, color="F1D49A"); fill = PatternFill("solid", fgColor="2A4343")
    def sheet(title, cols, rows, widths):
        ws = wb.create_sheet(title); ws.append(cols)
        for c in ws[1]:
            c.font, c.fill = head, fill
        for r in rows:
            ws.append(r)
        for i, w in enumerate(widths):
            ws.column_dimensions[get_column_letter(i + 1)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"
    wb.remove(wb.active)
    ts = sorted(data.get("targets", []), key=lambda t: (t.get("rank") is None, t.get("rank") or 0, -(t.get("score") or 0)))
    sheet("Targets", ["Rank", "Score", "Fit", "Recency", "Audience", "Language", "Mode", "Status", "Type", "Name", "Outlet",
                      "Beat", "Lang", "Format", "Tier", "Offer", "Recent piece", "Piece date", "Link", "Byline confirmed",
                      "Angle", "Why they fit", "Beat and evidence", "Interest", "News cycle", "Gap we fill", "Also",
                      "Audience reason", "Contact source"],
          [[t.get("rank"), t.get("score"), (f"{t.get('fit_used')} (set {t.get('fit')}, capped)" if t.get("fit_capped") else t.get("fit_used", t.get("fit"))), t.get("recency"), t.get("audience"), t.get("language_score"),
            t.get("mode"), t.get("status"), t.get("type"), t.get("name"), t.get("outlet"), t.get("beat"), t.get("language"),
            t.get("format"), t.get("tier"), ", ".join(t.get("offer", [])), (t.get("recent_piece") or {}).get("title"), (t.get("recent_piece") or {}).get("date"),
            (t.get("recent_piece") or {}).get("url"), "yes" if t.get("byline_confirmed") else "to confirm",
            t.get("angle"), t.get("fit_reason"),
            *[dict(fit_case.lines(t, data)).get(k, "") for k in ("Beat", "Interest", "News cycle", "Gap we fill", "Also")],
            t.get("audience_reason"), t.get("contact_source")] for t in ts],
          [6, 7, 8, 8, 9, 9, 10, 8, 10, 24, 22, 28, 6, 8, 9, 18, 40, 11, 40, 10, 7, 40, 45, 40, 45, 40, 40, 30, 24])
    sheet("Coverage", ["ID", "Date", "Tone", "Outlet", "Author", "Title", "Summary", "Link"],
          [[c["id"], c.get("date"), c.get("tone"), c.get("outlet"), c.get("author"), c.get("title"), c.get("summary"), c.get("url")]
           for c in sorted(data.get("coverage", []), key=lambda c: c.get("date", ""), reverse=True)],
          [5, 11, 9, 20, 20, 45, 50, 40])
    sheet("Angles", ["ID", "Picked", "Risk", "Angle", "Rests on", "Best fit", "Timing", "Why"],
          [[a["id"], "yes" if a.get("picked") else "", "yes" if a.get("risk") else "", a.get("title"), ", ".join(a.get("rests_on", [])),
            a.get("best_fit"), a.get("timing"), a.get("note", "")] for a in data.get("angles", [])], [5, 7, 6, 40, 12, 30, 30, 40])
    sheet("Facts", ["ID", "Confirmed by client", "Fact", "Date", "Source"],
          [[f["id"], "yes" if f.get("approved") else "no", f.get("text"), f.get("date"), f.get("source")] for f in data.get("facts", [])],
          [5, 10, 70, 11, 50])
    sheet("Pitches", ["ID", "Target", "Language", "Subject", "Status"],
          [[p["id"], p.get("target_id"), p.get("language"), p.get("subject"), p.get("status", "draft")] for p in data.get("pitches", [])],
          [5, 8, 9, 60, 10])
    sheet("Messages", ["ID", "Key message", "Proof (fact ids)"],
          [[m["id"], m.get("text"), ", ".join(m.get("proof", []))] for m in data.get("messages", [])], [5, 80, 20])
    sheet("Voices", ["ID", "Name or pseudonym", "Story", "Consent", "Client vetted", "Pseudonym used", "Formats willing", "Source"],
          [[v["id"], v.get("name"), v.get("story"), v.get("consent"), "yes" if v.get("client_vetted") else "no",
            "yes" if v.get("pseudonym") else "no", ", ".join(v.get("formats", [])), v.get("source")] for v in data.get("voices", [])],
          [5, 22, 60, 9, 10, 10, 18, 30])
    sheet("Public moments", ["ID", "Date", "Moment", "Why it matters", "Source"],
          [[h["id"], h.get("date"), h.get("name"), h.get("relevance"), h.get("source")]
           for h in sorted(data.get("hooks", []), key=lambda h: h.get("date", ""))], [5, 11, 35, 60, 40])
    if data.get("results"):
        sheet("Results", ["ID", "Date", "Outlet", "Language", "Format", "Tier", "Tone", "Messages carried", "Target", "Link"],
              [[r["id"], r.get("date"), r.get("outlet"), r.get("language"), r.get("format"), r.get("tier"), r.get("tone"),
                ", ".join(r.get("messages_carried", [])), r.get("target_id"), r.get("url")] for r in data["results"]],
              [5, 11, 22, 8, 8, 8, 9, 16, 8, 40])
    sheet("Questions", ["#", "Question for the client"], [[i + 1, q] for i, q in enumerate(data.get("client_questions", []))], [4, 100])
    wb.save(fn)


def add_page_number(section):
    p = section.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    r._r.append(f1); r._r.append(it); r._r.append(f2)


def para(doc, text, bold=False, size=11, color=None):
    p = doc.add_paragraph()
    for part in re.split(r"(\[[^\]]*\])", text):
        if not part:
            continue
        r = p.add_run(part); r.bold = bold; r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        if part.startswith("["):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if re.search(r"[　-鿿]", part):
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Microsoft YaHei")
    return p


def docx(data, fn):
    doc = Document(); st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
    sec = doc.sections[0]
    h = sec.header.paragraphs[0]; h.text = "Draft for review. Not for sending."; h.runs[0].font.color.rgb = RGBColor(0xD3, 0x5E, 0x36)
    add_page_number(sec)
    doc.add_heading(f"{data['company']} outreach pitches, {d(data.get('run_date'))}", 0)
    para(doc, "Yellow text is unconfirmed or missing and must be settled with the client before anything is sent.", size=10, color="4D4F42")
    if data.get("holding_line"):
        doc.add_heading("Holding line", 2); para(doc, data["holding_line"])
    tmap = {t["id"]: t for t in data.get("targets", [])}
    for p in data.get("pitches", []):
        t = tmap.get(p["target_id"], {})
        doc.add_page_break()
        doc.add_heading(f"{t.get('name', p['target_id'])}, {t.get('outlet', '')} ({p.get('language', 'en')})", 1)
        rp = t.get("recent_piece") or {}
        para(doc, f"Responds to {rp.get('title', '')}, {d(rp.get('date'))}. {rp.get('url', '')}", size=9, color="4D4F42")
        if t.get("status") == "hold":
            para(doc, "Status hold. Not to be sent while the issue is open.", bold=True, size=10, color="D35E36")
        para(doc, ("标题 " if p.get("language") == "zh" else "Subject ") + p.get("subject", ""), bold=True)
        for block in re.split(r"\n\s*\n", p.get("body", "")):
            para(doc, block.strip())
        doc.add_heading("Why this reporter", 3)
        if t.get("fit_reason"):
            para(doc, t["fit_reason"], size=9, color="4D4F42")
        for k, v in fit_case.lines(t, data):
            para(doc, f"{k}. {v}", size=9, color="D35E36" if k == "Still to research" else "4D4F42")
        if p.get("why"):
            para(doc, "Why this pitch. " + p["why"], size=9, color="4D4F42")
    if data.get("client_questions"):
        doc.add_page_break(); doc.add_heading("Questions for the client", 1)
        for i, q in enumerate(data["client_questions"], 1):
            para(doc, f"{i}. {q}")
    doc.save(fn)


def plan(data):
    angles = {a["id"]: a for a in data.get("angles", [])}
    L = [f"# Media and creator outreach for {data['company']}", "",
         f"Run date {d(data.get('run_date'))}. {'Reactive run, steps 1 to 5 compressed into hours.' if data.get('mode') == 'reactive' else 'Planned cycle.'}", "",
         "## Where the company stands", "", data.get("situation", ""), ""]
    if data.get("open_issue"):
        L += ["No proactive pitching until the open issue is resolved. Every pitch carries the holding line.", "",
              f"Holding line. {data.get('holding_line')}", ""]
    if data.get("messages"):
        L += ["## Key messages", ""] + [f"{m['id']}. {m['text']}" for m in data["messages"]] + [""]
    hooks = sorted(data.get("hooks", []), key=lambda h: h.get("date", ""))
    if hooks:
        L += ["## Public moments to tie asks to", ""] + [f"{d(h.get('date'))}, {h['name']}. {h.get('relevance', '')}" for h in hooks] + [""]
    L += ["## The workflow", "", "| Step | What happens | Who decides |", "|---|---|---|"]
    L += [f"| {i:02d} {s} | {w} | {p} |" for i, (s, w, p) in enumerate(STEPS, 1)]
    L += ["", "## Story angles", "", "| Angle | What it rests on | Best fit | Timing |", "|---|---|---|---|"]
    facts = {f["id"]: f for f in data.get("facts", [])}
    for a in data.get("angles", []):
        rests = "; ".join(facts[x]["text"] for x in a.get("rests_on", []) if x in facts)
        L += [f"| {a['id']} {a['title']}{' (picked)' if a.get('picked') else ''} | {rests} | {a.get('best_fit', '')} | {a.get('timing', '')} |"]
    for kind, head in (("journalist", "Journalists"), ("creator", "Creators and industry voices"), ("voice", None)):
        ts = [t for t in data.get("targets", []) if t.get("type") == kind or (kind == "creator" and t.get("type") == "voice")]
        if not ts or head is None:
            continue
        ts.sort(key=lambda t: (t.get("rank") is None, t.get("rank") or 0))
        L += ["", f"## {head}", "", "| Rank | Target | Format and tier | Recent relevant piece | Angle, mode and offer | Score |", "|---|---|---|---|---|---|"]
        for t in ts:
            rp = t.get("recent_piece") or {}
            by = "" if t.get("byline_confirmed") else " [byline to confirm]"
            offer = (", offer " + ", ".join(t["offer"])) if t.get("offer") else ""
            L += [f"| {t.get('rank') or '-'} | {t['name']}, {t['outlet']}{by} | {t.get('format', '')} {t.get('tier', '')} | "
                  f"[{rp.get('title', '')}]({rp.get('url', '')}), {d(rp.get('date'))} | "
                  f"{t.get('angle', '')} {angles.get(t.get('angle'), {}).get('title', '')}. {t.get('mode', '')}{offer} | {t.get('score', '')} |"]
        L += ["", f"### Why each {head.lower().rstrip('s') if head != 'Creators and industry voices' else 'voice'} fits", ""]
        for t in ts:
            L += [f"**{t['name']}, {t['outlet']}.** {t.get('fit_reason', '')}", ""]
            L += [f"{k}. {v}" for k, v in fit_case.lines(t, data)] + [""]
    L += ["", "## Pitches", ""]
    tmap = {t["id"]: t for t in data.get("targets", [])}
    L += [f"{p['id']}. {tmap.get(p['target_id'], {}).get('name', '')} ({p.get('language')}). {p.get('subject')}" for p in data.get("pitches", [])]
    vs = data.get("voices", [])
    if vs:
        ok = sum(1 for v in vs if v.get("consent") == "yes" and v.get("client_vetted"))
        L += ["", "## Voices from inside the story", "",
              f"{len(vs)} people identified, {ok} with consent and client vetting. Names, health and personal details stay in the tracker, not in this plan."]
    unconfirmed = [t for t in data.get("targets", []) if not t.get("byline_confirmed")]
    L += ["", "## How it was checked", "",
          f"Each target was found through a recent piece, read on {d(data.get('run_date'))}. "
          f"{len(data.get('targets', [])) - len(unconfirmed)} of {len(data.get('targets', []))} bylines were confirmed on the page; the rest are marked to confirm.",
          ""]
    covered = {t.get("language", "en") for t in data.get("targets", [])}
    gaps = [l for l in data.get("languages", []) if l not in covered]
    if gaps and data.get("targets"):
        L += [f"No target writes in {', '.join(gaps)}, although the client pitches in it. "
              "Find one through the client's media list or a media database before drafting in that language.", ""]
    L += ["## What the client confirms before anything goes out", ""]
    L += [f"{i}. {q}" for i, q in enumerate(data.get("client_questions", []), 1)]
    L += ["", "## Sources", ""]
    seen = set()
    for c in data.get("coverage", []) + [{"title": (t.get("recent_piece") or {}).get("title"), "url": (t.get("recent_piece") or {}).get("url"), "outlet": t.get("outlet")} for t in data.get("targets", [])]:
        if c.get("url") and c["url"] not in seen:
            seen.add(c["url"]); L += [f"[{c.get('outlet', '')}, {c.get('title', '')}]({c['url']})"]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir"); a = ap.parse_args()
    data = load(a.workdir)
    xlsx(data, os.path.join(a.workdir, "tracker.xlsx"))
    docx(data, os.path.join(a.workdir, "pitches.docx"))
    with open(os.path.join(a.workdir, "plan.md"), "w", encoding="utf-8") as f:
        f.write(plan(data))
    print("Wrote tracker.xlsx, pitches.docx and plan.md in " + a.workdir)


if __name__ == "__main__":
    main()
