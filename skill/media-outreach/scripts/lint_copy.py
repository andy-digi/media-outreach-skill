#!/usr/bin/env python3
"""Line checks for pitch copy, run on every draft before it is shown.

Checks English copy for the house mechanics (banned words, colons and dashes, negative
parallelism, missing Oxford commas, American spellings, throat clearing, long sentences)
and checks every draft, English or Chinese, for figures that do not appear in the tracker's
facts and for open [placeholders]. Story checks (antagonist, mechanism, list test) need
judgement and are done by Claude, as SKILL.md describes; this script does the mechanical part.

Usage
  lint_copy.py --workdir WORKDIR            lints every pitch in the tracker
  lint_copy.py FILE [FILE ...]              lints text or markdown files (no figure check)
  lint_copy.py --text "..."                 lints one string
Exit code 1 when any MUST issue is found.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))

BANNED = """firstly moreover furthermore however therefore additionally specifically generally consequently
importantly similarly nonetheless indeed thus alternatively notably despite essentially unless arguably
ensure vibrant bustling essential vital underscores landscape tapestry soul crucible ultimately pesky
promptly enhance emphasise emphasize delve foster subsequently nestled symphony dance dynamic evolving
reverberate revolutionise revolutionize folks labyrinthine labyrinth moist remnant gossamer enigma whispering
metamorphosis indelible keen""".split()
BANNED_PHRASES = ["as a result", "as well as", "in contrast", "in order to", "even if", "to consider",
                  "it depends on", "that being said", "you may want to", "it's important to note",
                  "this is not an exhaustive list", "you could consider", "in summary", "on the other hand",
                  "as previously mentioned", "it's worth noting that", "it is worth noting", "in conclusion",
                  "to summarize", "to summarise", "to put it simply", "dive into", "in today's", "hustle and bustle",
                  "game changer", "a testament to", "sights unseen", "sounds unheard", "as a professional",
                  "i am reaching out", "i'm reaching out", "i hope this email finds you", "meaningful story",
                  "comprises of", "we are excited", "we're excited", "thrilled to"]
NEG_PARALLEL = [r"\bnot (?:just|only|merely)\b[^.?!]{0,80}\bbut\b", r"\bisn[’']t\b[^.?!]{0,60}[,;] it[’']s\b",
                r"\bis not\b[^.?!]{0,60}[,;] it is\b", r"\bit[’']s not\b[^.?!]{0,60}[,;] it[’']s\b",
                r"\bnot\b \w+(?: \w+)?, but\b"]
US_SPELL = {"organize": "organise", "organization": "organisation", "recognize": "recognise", "analyze": "analyse",
            "prioritize": "prioritise", "color": "colour", "behavior": "behaviour", "center": "centre",
            "favorite": "favourite", "program ": "programme ", "license ": "licence ", "defense": "defence",
            "catalog ": "catalogue ", "traveled": "travelled", "modeling": "modelling", "optimize": "optimise",
            "minimize": "minimise", "maximize": "maximise", "summarize": "summarise", "realize": "realise"}
OPENERS = ["Ultimately", "Whilst"]
CJK = re.compile(r"[　-鿿]")
# Claims that need a recorded peer check, and superlatives that need a source in the facts.
FIRST_ONLY = re.compile(r"\b(the first (?:\w+ ){0,4}?(?:to|in (?:singapore|asia|the region|the world|the market|the industry)|of its kind)|first to|the only (?:\w+ ){0,4}?(?:to|that|which|in (?:singapore|asia|the region|the market))|only one to|no other|none of (?:its|the) (?:peers|rivals|competitors)|no peer|ahead of (?:its )?(?:peers|rivals))\b", re.I)
SUPERLATIVE = re.compile(r"\b(leading|largest|biggest|best|unique|pioneer(?:ing)?|world[- ]class|market leader|unrivalled|unmatched)\b", re.I)
ZH_FIRST_ONLY = re.compile(r"(首家|首个|第一家|唯一|领先|最大|最佳)")


def is_zh(text):
    return len(CJK.findall(text)) > len(re.findall(r"[A-Za-z]", text)) / 3


def strip_urls(t):
    return re.sub(r"https?://\S+", " ", t)


def figures(text):
    t = strip_urls(re.sub(r"\[[^\]]*\]", " ", text))
    out = set()
    for m in re.finditer(r"(?:US|S|HK|RM|A)?\$?\d[\d,.]*\s*(?:%|per cent|percent|billion|million|bn|m\b|k\b)?", t):
        s = m.group(0).strip().rstrip(".,")
        if re.fullmatch(r"\d{1,2}", s) or re.fullmatch(r"(19|20)\d\d", s):  # small counts and years are not checked
            continue
        out.add(s)
    return out


def norm_fig(s):
    return re.sub(r"[\s,]", "", s.lower()).replace("percent", "%").replace("percent", "%").replace("us$", "$")


def claims(text, facts_text, has_peer_check):
    out = []
    pat = ZH_FIRST_ONLY if is_zh(text) else FIRST_ONLY
    for m in pat.finditer(strip_urls(text)):
        if not has_peer_check:
            out.append(("MUST", f"claim '{m.group(0)}' needs a peer check recorded in the facts (kind peer_check)"))
        else:
            out.append(("SHOULD", f"claim '{m.group(0)}'. Check it says no more than the peer check found"))
    if not is_zh(text):
        body = re.sub(r"(?im)\bbest (?:regards|wishes)\b|^\s*best,?\s*$", " ", strip_urls(text))
        for m in SUPERLATIVE.finditer(body):
            if m.group(0).lower() not in facts_text.lower():
                out.append(("MUST", f"superlative '{m.group(0)}' is not in any sourced fact. Remove it or add the source"))
    return out


def lint(text, facts_text="", label="text", has_peer_check=None):
    issues = []  # (severity, message)
    if not text.strip():
        return [("MUST", "empty text")]
    for ph in re.findall(r"\[[^\]]+\]", text):
        issues.append(("SHOULD", f"open placeholder {ph}. Resolve with the client before sending"))
    if has_peer_check is not None:
        issues += claims(text, facts_text, has_peer_check)
    if facts_text:
        known = {norm_fig(f) for f in figures(facts_text)}
        for f in figures(text):
            if norm_fig(f) not in known:
                issues.append(("MUST", f"figure '{f}' does not appear in the tracker facts. Add the fact with its source or remove it"))
    if is_zh(text):
        if re.search(r"[：:]", strip_urls(text)):
            issues.append(("COULD", "colon in Chinese copy. Fine in Chinese, but check it is not in the subject line"))
        return issues
    body = strip_urls(text)
    low = body.lower()
    for w in BANNED:
        if re.search(rf"\b{re.escape(w)}\b", low):
            issues.append(("MUST", f"banned word '{w}'"))
    for p in BANNED_PHRASES:
        if p in low:
            issues.append(("MUST", f"banned phrase '{p}'"))
    for m in re.finditer(r"(?<!\d):(?!\d)|[–—]", body):
        ctx = body[max(0, m.start() - 25): m.end() + 15].replace("\n", " ")
        issues.append(("MUST", f"colon or dash in '...{ctx}...'"))
    for pat in NEG_PARALLEL:
        for m in re.finditer(pat, body, re.I):
            issues.append(("MUST", f"negative parallelism in '{m.group(0)[:70]}'. State the claim directly"))
    for m in re.finditer(r"\b(\w+(?: \w+){0,3}), (\w+(?: \w+){0,3}) (and|or) (\w+)", body):
        before = body[max(0, m.start() - 2): m.start()]
        # A comma that opens a relative or subordinate clause is not a list.
        if re.match(r"(?:in |of |to |for |at |on |by )?(?:which|whom|whose|who|where|when|while|after|before|because|since|although|though|as|if)\b",
                    m.group(2), re.I):
            continue
        if not before.endswith(", ") and not re.search(r"\d", m.group(0)):
            issues.append(("SHOULD", f"possible missing Oxford comma in '{m.group(0)}'"))
    for us, uk in US_SPELL.items():
        if us in low:
            issues.append(("SHOULD", f"American spelling '{us.strip()}', use '{uk.strip()}'"))
    for para in re.split(r"\n\s*\n", body):
        if any(para.strip().startswith(o) for o in OPENERS):
            issues.append(("SHOULD", f"paragraph opens with '{para.strip().split()[0]}'"))
    for s in re.split(r"(?<=[.?!])\s+|\n+", body):
        n = len(s.split())
        if n > 40:
            issues.append(("SHOULD", f"{n} word sentence starting '{s[:50]}...'. Split it"))
    return issues


def report(label, issues):
    if not issues:
        return f"{label}: clean"
    order = {"MUST": 0, "SHOULD": 1, "COULD": 2}
    lines = [f"{label}:"] + [f"  {s:<6} {m}" for s, m in sorted(set(issues), key=lambda x: order[x[0]])]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*"); ap.add_argument("--workdir"); ap.add_argument("--text")
    a = ap.parse_args()
    results = []
    if a.workdir:
        from tracker import load
        data = load(a.workdir)
        facts = " ".join(f.get("text", "") for f in data.get("facts", []))
        peer = any(f.get("kind") == "peer_check" for f in data.get("facts", []))
        for p in data.get("pitches", []):
            txt = f"{p.get('subject', '')}\n\n{p.get('body', '')}"
            results.append((f"{p['id']} {p.get('target_id')} {p.get('language')}", lint(txt, facts, has_peer_check=peer)))
        hl = data.get("holding_line")
        if hl:
            results.append(("holding line", lint(hl, facts, has_peer_check=peer)))
    for fn in a.files:
        results.append((fn, lint(open(fn, encoding="utf-8").read())))
    if a.text:
        results.append(("text", lint(a.text)))
    if not results:
        sys.exit("Nothing to lint.")
    print("\n".join(report(l, i) for l, i in results))
    sys.exit(1 if any(s == "MUST" for _, i in results for s, _ in i) else 0)


if __name__ == "__main__":
    main()
