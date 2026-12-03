#!/usr/bin/env python3
"""Optional. Call Firecrawl's HTTP API directly, for runs where the Firecrawl tools are not
connected (a scheduled job, a plain terminal). Needs FIRECRAWL_API_KEY in the environment.
When the Firecrawl tools are available in the session, use them instead; SKILL.md lists them.

Usage
  firecrawl_api.py search "QUERY" [--limit 10] [--tbs qdr:m] [--news] [--out results.json]
  firecrawl_api.py scrape URL [URL ...] [--outdir pages/]

search prints title, url, date and snippet per result and can save the raw JSON.
scrape saves one JSON file per page ({"markdown", "metadata"}), ready for extract_meta.py.
tbs uses Google's time filters: qdr:w past week, qdr:m past month, qdr:y past year.
"""
import argparse, hashlib, json, os, sys, time

API = os.environ.get("FIRECRAWL_API_URL", "https://api.firecrawl.dev/v1")


def key():
    k = os.environ.get("FIRECRAWL_API_KEY")
    if not k:
        sys.exit("FIRECRAWL_API_KEY is not set. Use the Firecrawl tools in the session instead.")
    return k


def post(path, body, tries=3):
    import requests
    for i in range(tries):
        r = requests.post(f"{API}/{path}", json=body, timeout=90,
                          headers={"Authorization": f"Bearer {key()}", "Content-Type": "application/json"})
        if r.status_code == 429 and i < tries - 1:
            time.sleep(int(r.headers.get("Retry-After", "5"))); continue
        r.raise_for_status()
        return r.json()


def search(q, limit, tbs, news):
    body = {"query": q, "limit": limit}
    if tbs:
        body["tbs"] = tbs
    if news:
        body["sources"] = ["news"]
    return post("search", body)


def scrape(url):
    return post("scrape", {"url": url, "formats": ["markdown"], "onlyMainContent": True})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--limit", type=int, default=10)
    s.add_argument("--tbs"); s.add_argument("--news", action="store_true"); s.add_argument("--out")
    c = sub.add_parser("scrape"); c.add_argument("urls", nargs="+"); c.add_argument("--outdir", default="pages")
    a = ap.parse_args()
    if a.cmd == "search":
        res = search(a.query, a.limit, a.tbs, a.news)
        if a.out:
            json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        data = res.get("data", [])
        items = data if isinstance(data, list) else (data.get("web", []) + data.get("news", []))
        for it in items:
            print(f"- {it.get('title')}\n  {it.get('url')}  {it.get('date', '')}\n  {(it.get('description') or it.get('snippet') or '')[:200]}")
    else:
        os.makedirs(a.outdir, exist_ok=True)
        for u in a.urls:
            try:
                res = scrape(u); d = res.get("data", res)
                fn = os.path.join(a.outdir, hashlib.md5(u.encode()).hexdigest()[:10] + ".json")
                json.dump({"markdown": d.get("markdown", ""), "metadata": d.get("metadata", {})}, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
                print(f"{u} -> {fn}")
            except Exception as e:
                print(f"{u} -> failed: {e}")


if __name__ == "__main__":
    main()
