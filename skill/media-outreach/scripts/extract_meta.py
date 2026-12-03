#!/usr/bin/env python3
"""Pull byline, date, outlet and title out of scraped article pages.

Feed it what a scrape returned: Firecrawl scrape JSON files ({"markdown":..., "metadata":...}),
or plain .md / .html files. It looks in the page metadata first (author, article:author,
parsely-author, twitter:data1, publishedTime, article:published_time and similar), then in the
text for a "By Name" byline. It never guesses: a field it cannot find comes back empty and
byline_confirmed is false, so the tracker shows the target as "byline to confirm".

Usage
  extract_meta.py FILE [FILE ...]            prints one JSON object per file
  extract_meta.py FILE ... --as-coverage     prints coverage records ready for tracker.py add
"""
import argparse, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_page import parse_meta, to_text  # noqa: E402

AUTHOR_KEYS = ["author", "article:author", "og:article:author", "article:author_name", "parsely-author", "authors", "author_1", "dc.creator",
               "sailthru.author", "byl", "twitter:data1"]
DATE_KEYS = ["article:published_time", "publishedTime", "parsely-pub-date", "datePublished",
             "pubdate", "publish_date", "date", "created", "dc.date", "og:published_time"]
OUTLET_KEYS = ["og:site_name", "ogSiteName", "application-name", "twitter:site"]
TITLE_KEYS = ["og:title", "ogTitle", "title", "twitter:title", "parsely-title"]
URL_KEYS = ["og:url", "ogUrl", "url", "sourceURL"]
BYLINE_RE = re.compile(r"(?:^|\n|\|)\s*(?:By|BY|by)\s+\[?([A-Z][\w.'’\- ]{1,60}?)\]?(?:\(|\s*\||\s*\n|,|\s+and\s|$)")
JSONLD_AUTHOR = re.compile(r'"author"\s*:\s*(?:\[\s*)?\{[^}]*?"name"\s*:\s*"([^"]+)"', re.S)
JSONLD_DATE = re.compile(r'"datePublished"\s*:\s*"([^"]+)"')
NOT_NAMES = {"the", "our", "staff", "editorial", "team", "reuters", "bloomberg", "admin"}


def first(meta, keys):
    for k in keys:
        v = meta.get(k)
        if isinstance(v, list):
            v = v[0] if v else None
        if v and str(v).strip():
            return str(v).strip()
    return ""


def clean_author(a, outlet=""):
    a = html.unescape(a or "").strip()
    a = re.sub(r"^(by|written by)\s+", "", a, flags=re.I)
    if "-" in a and " " not in a:  # slug such as jane-tan
        a = " ".join(w.capitalize() for w in a.split("-"))
    if not a or a.lower() in NOT_NAMES or (outlet and a.lower() == outlet.lower()):
        return ""
    if a.startswith("@") or "http" in a:
        return ""
    return a


def norm_date(d):
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", d or "")
    if m:
        return "-".join(m.groups())
    m = re.search(r"^(\d{4})(\d{2})(\d{2})$", (d or "").strip())
    return "-".join(m.groups()) if m else ""


def from_record(rec, name=""):
    meta = rec.get("metadata") or {}
    raw = rec.get("html") or rec.get("rawHtml") or ""
    text = rec.get("markdown") or (to_text(raw) if raw else "")
    outlet = first(meta, OUTLET_KEYS).lstrip("@")
    author = clean_author(first(meta, AUTHOR_KEYS), outlet)
    src = "metadata" if author else ""
    if not author:
        m = JSONLD_AUTHOR.search(raw) or JSONLD_AUTHOR.search(text)
        src = "structured data"
        if not m:
            m, src = BYLINE_RE.search(text[:6000]), "page text"
        if m:
            author = clean_author(m.group(1), outlet)
        src = src if author else ""
    date = norm_date(first(meta, DATE_KEYS))
    if not date:
        m = (JSONLD_DATE.search(raw) or JSONLD_DATE.search(text)
             or re.search(r'<time[^>]*datetime=["\']([^"\']+)', raw, re.I)
             or re.search(r"<time[^>]*>\s*(\d{4}-\d{2}-\d{2})", raw, re.I))
        date = norm_date(m.group(1)) if m else ""
    title = first(meta, TITLE_KEYS)
    if outlet and title.endswith(" - " + outlet):
        title = title[: -len(outlet) - 3]
    url = first(meta, URL_KEYS)
    # A scrape can be redirected to a different article (seen with paywalled pages).
    redirected = bool(meta.get("sourceURL") and meta.get("url") and
                      meta["sourceURL"].rstrip("/") != meta["url"].rstrip("/"))
    src_url = meta.get("sourceURL") or url
    date_src = "metadata" if date else ""
    if not date:
        m = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/|story(20\d\d)(\d\d)(\d\d)", src_url or "")
        if m:
            g = [x for x in m.groups() if x]
            date, date_src = "-".join(g), "url"
    if not outlet and src_url:
        outlet = re.sub(r"^www\.", "", re.sub(r"^https?://([^/]+).*$", r"\1", src_url))
    if redirected:
        # The page served is a different article, so nothing on it belongs to the one asked for.
        title, author, src, date, date_src = "", "", "", "", ""
    # Syndicated copies name the first publisher; the reporter's own desk is the one to pitch.
    original = first(meta, ["original-source", "dc.source", "syndication-source"])
    if original and src_url and re.sub(r"^https?://(www\.)?([^/]+).*$", r"\2", original) == \
            re.sub(r"^https?://(www\.)?([^/]+).*$", r"\2", src_url):
        original = ""
    # Machine-translated editions carry the original reporter's byline, not a local reporter's.
    translated = bool(re.search(r"translation-statement|由\s*AI\s*翻[译譯]|AI[- ]translated|machine[- ]translated",
                                raw + text[:3000], re.I))
    return {"file": name, "url": src_url, "title": title, "outlet": outlet,
            "author": author, "author_source": src, "date": date, "date_source": date_src,
            "byline_confirmed": bool(author) and not redirected,
            "redirected_to": meta.get("url") if redirected else "",
            "syndicated_from": original,
            "machine_translated": translated}


def load(fn):
    raw = open(fn, encoding="utf-8", errors="replace").read()
    if fn.endswith(".json"):
        d = json.loads(raw)
        if "data" in d and isinstance(d["data"], dict):
            d = d["data"]
        return d
    if fn.endswith((".html", ".htm")):
        return {"metadata": parse_meta(raw), "html": raw}
    return {"metadata": {}, "markdown": raw}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+"); ap.add_argument("--as-coverage", action="store_true")
    a = ap.parse_args()
    out = []
    for fn in a.files:
        try:
            r = from_record(load(fn), fn)
        except Exception as e:  # keep going; report the file
            r = {"file": fn, "error": str(e)}
        if a.as_coverage and "error" not in r:
            r = {"title": r["title"], "outlet": r["outlet"], "url": r["url"], "date": r["date"],
                 "author": r["author"], "byline_confirmed": r["byline_confirmed"], "tone": "", "summary": ""}
        out.append(r)
    json.dump(out if len(out) > 1 else out[0], sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
