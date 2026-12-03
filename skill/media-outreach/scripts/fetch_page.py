#!/usr/bin/env python3
"""Fallback page reader for runs without Firecrawl.

Saves each article as a page record ({"markdown", "html", "metadata"}) in the same shape a
Firecrawl scrape gives, so extract_meta.py reads the byline, date and outlet the same way.
The metadata keeps the address asked for (sourceURL) and the address served (url), so a
redirect to a different article is caught and its byline is not used.

Two ways in.

  Direct fetch, where the script can reach the web (Claude Code on your machine, a terminal):
    fetch_page.py URL [URL ...] --outdir WORKDIR/pages

  From the browser, where the script cannot reach the web (a sandboxed cloud workspace).
  In Claude in Chrome, open the article and run browser_snippet.js (in this folder) with
  javascript_tool. Save the string it returns to a file, then convert it:
    fetch_page.py --from-browser saved.json --requested URL --outdir WORKDIR/pages

Prints the path of each saved record. A page that fails is reported and skipped.
"""
import argparse, hashlib, html as htmllib, json, os, re, sys

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
META_RE = re.compile(r"<meta\b[^>]*>", re.I)
ATTR_RE = re.compile(r'([\w:.-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')', re.S)


def parse_meta(raw):
    """Collect <meta property|name|itemprop=... content=...> in either attribute order."""
    meta = {}
    for tag in META_RE.findall(raw):
        attrs = {m.group(1).lower(): htmllib.unescape(m.group(3) if m.group(3) is not None else m.group(4))
                 for m in ATTR_RE.finditer(tag)}
        key = attrs.get("property") or attrs.get("name") or attrs.get("itemprop")
        if key and "content" in attrs and key not in meta:
            meta[key] = attrs["content"].strip()
    m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.I | re.S)
    if m and "title" not in meta:
        meta["title"] = htmllib.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    return meta


def to_text(raw):
    """Readable text for byline matching, keeping line breaks at block ends."""
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", raw)
    t = re.sub(r"(?i)<br\s*/?>|</?(p|div|h[1-6]|li|time|header|section|article|title|head|body|figure|figcaption)\b[^>]*>", "\n", t)
    t = htmllib.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def record(requested, served, raw):
    meta = parse_meta(raw)
    meta["sourceURL"], meta["url"] = requested, served
    return {"markdown": to_text(raw)[:60000], "html": raw[:400000], "metadata": meta}


def from_browser(d, requested):
    """Accept browser_snippet.js output ({url, title, meta, ld, text}) or a full page ({url, html})."""
    served = d.get("url") or requested
    if d.get("html"):
        return record(requested, served, d["html"])
    meta = dict(d.get("meta") or {})
    if d.get("title"):
        meta.setdefault("title", d["title"])
    meta["sourceURL"], meta["url"] = requested, served
    ld = "".join('<script type="application/ld+json">' + json.dumps(
        {"datePublished": x.get("datePublished", ""), "author": [{"name": n} for n in x.get("author", [])]}) + "</script>"
        for x in d.get("ld") or [])
    return {"markdown": d.get("text", ""), "html": ld, "metadata": meta}


def save(rec, outdir, requested):
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, hashlib.md5(requested.encode()).hexdigest()[:10] + ".json")
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False)
    return fn


def fetch(url, timeout=30):
    try:
        import requests
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "en-GB,en;q=0.9,zh;q=0.8"},
                         timeout=timeout, allow_redirects=True)
        r.raise_for_status()
        if not r.encoding or r.encoding.lower() == "iso-8859-1":
            r.encoding = r.apparent_encoding
        return r.url, r.text
    except ImportError:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            cs = resp.headers.get_content_charset() or "utf-8"
            return resp.geturl(), resp.read().decode(cs, errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--outdir", default="pages")
    ap.add_argument("--from-browser", help="JSON saved from the browser with keys url and html")
    ap.add_argument("--requested", help="the article address you asked for, used with --from-browser")
    a = ap.parse_args()
    if a.from_browser:
        if not a.requested:
            sys.exit("--requested URL is needed with --from-browser, so a redirect can be detected")
        raw = open(a.from_browser, encoding="utf-8").read()
        d = json.loads(raw)
        if isinstance(d, str):  # javascript_tool may return the JSON as a quoted string
            d = json.loads(d)
        print(f"{a.requested} -> {save(from_browser(d, a.requested), a.outdir, a.requested)}")
        return
    if not a.urls:
        sys.exit("Give one or more URLs, or --from-browser FILE --requested URL")
    failed = 0
    for u in a.urls:
        try:
            served, raw = fetch(u)
            print(f"{u} -> {save(record(u, served, raw), a.outdir, u)}")
        except Exception as e:
            failed += 1
            print(f"{u} -> failed ({e.__class__.__name__}: {str(e)[:120]}). Try the browser route.")
    sys.exit(1 if failed == len(a.urls) else 0)


if __name__ == "__main__":
    main()
