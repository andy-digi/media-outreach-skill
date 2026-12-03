# Tool calls the skill uses

Firecrawl is the primary tool. Use the first choice in each row when Firecrawl is in the session, and the fallback only when it is not, or when a Firecrawl call fails twice for the same item. The scripts in `scripts/` do every step that does not need judgement or the network.

## Research (steps 1 and 3)

| Need | First choice | Fallback |
|---|---|---|
| Find coverage, bylines and creators | `firecrawl_search` with `query`, `limit` 10 to 20, `tbs` "qdr:m" for the past month or "qdr:y" for the year, `sources` ["news"] for news | `WebSearch` with mode "standard", then "extended" if thin; `scripts/firecrawl_api.py search` with FIRECRAWL_API_KEY |
| Read an article and its byline | `firecrawl_scrape` with `url`, `onlyMainContent` true. Save the JSON result to `WORKDIR/pages/` and run `scripts/extract_meta.py` on it | See "Reading pages without Firecrawl" below |
| Read a long result saved to a file | `Read` or `Bash` with python on the saved JSON | |
| A reporter's other recent work | `firecrawl_search` "site:OUTLET-DOMAIN REPORTER NAME" with `tbs` "qdr:y", or scrape the author page on the outlet's site | `WebSearch` |
| Creators on YouTube | `alexandria_library_read` with provider "youtube-com", capability "videos/search_videos" then "videos/channel_videos" | `WebSearch` "site:youtube.com TOPIC", then read the channel page by the route below |
| Podcasts | `firecrawl_search` for the show page on Apple Podcasts or Spotify, then `firecrawl_scrape` | `WebSearch` |
| Regulator guidance | `firecrawl_search` "site:mas.gov.sg TOPIC" (or the market's regulator) | `WebSearch` |
| Peer check | `firecrawl_search` "PEER NAME TOPIC" with `tbs` "qdr:m" for each named peer, then the peer's newsroom | `WebSearch` |
| Public moments | `firecrawl_search` for the budget date, open consultations ("site:gov.sg consultation TOPIC"), awareness days and industry events in the next four months | `WebSearch` |
| Spokesperson standing | `firecrawl_search` "SPOKESPERSON NAME" with `tbs` "qdr:y" for interviews, quotes, talks and bylines | `WebSearch` |
| Broadcast and radio desks covering a running story | `firecrawl_search` with `sources` ["news"] and `tbs` "qdr:d" or "qdr:w", plus the broadcaster's own site | `WebSearch` |

## Reading pages without Firecrawl

Every route ends in a page record in `WORKDIR/pages/`, so `scripts/extract_meta.py` reads the byline, date and outlet the same way and still refuses to guess. Use the first that works for each page.

1. Firecrawl. `firecrawl_scrape`, as above.
2. Direct fetch, where scripts can reach the web (Claude Code on the user's machine, a terminal). `python3 scripts/fetch_page.py URL [URL ...] --outdir WORKDIR/pages`. It records the address asked for and the address served, so a redirect to another article is caught.
3. The user's browser, where scripts cannot reach the web (a sandboxed cloud workspace) or a site blocks the fetch. In Claude in Chrome, open the article in a new tab, run the contents of `scripts/browser_snippet.js` with `javascript_tool`, save the string it returns to `WORKDIR/pages/raw-N.json` with Write, then run `python3 scripts/fetch_page.py --from-browser WORKDIR/pages/raw-N.json --requested URL --outdir WORKDIR/pages`. The snippet returns only the byline, date and title fields and a short excerpt, with query strings removed.
4. Last resort. `WebFetch` asking for the title, author, publication date and a one-line summary. Its answer is a summary, not the page, so record the target with `byline_confirmed` false and `author_source` "web fetch summary", whatever name it gives. The pack then shows the byline as "to confirm".

`scripts/firecrawl_api.py` is not a fallback for users without Firecrawl. It needs a Firecrawl API key and is only for runs where the key exists but the tools are not connected.

Never use a people or contact enrichment tool to find a journalist's personal email. Contacts come from the client's media list or the outlet's published desk only.

## Tracker and outputs (steps 2, 4 and 5)

| Need | Script |
|---|---|
| Start a cycle | `scripts/tracker.py init WORKDIR --company NAME --situation "..." --languages en,zh --market SG` |
| Record facts, coverage, angles, targets, pitches, messages, voices, hooks, results | `scripts/tracker.py add WORKDIR SECTION --json '{...}'` or `--file items.json` |
| Record the issue protocol | `scripts/tracker.py set WORKDIR issue_protocol --json '{"contact":"...","paused":["..."],"line":"..."}'` |
| Record the open issue and holding line | `scripts/tracker.py set WORKDIR open_issue --json true` and `set WORKDIR holding_line --json '"..."'` |
| Record client questions | `scripts/tracker.py set WORKDIR client_questions --json '[...]'` |
| Record the angles the user picked | `scripts/tracker.py pick WORKDIR A1 A2` |
| Check every record is complete and sourced | `scripts/tracker.py check WORKDIR` |
| Situation brief | `scripts/brief.py WORKDIR` |
| Score and rank targets | `scripts/score.py WORKDIR` |
| Line checks on every draft | `scripts/lint_copy.py --workdir WORKDIR` |
| Review pack (tracker.xlsx, pitches.docx, plan.md) | `scripts/build_pack.py WORKDIR` |
| Interview briefing book for a spokesperson | `scripts/briefing.py WORKDIR --target T1` |
| Media query briefing for the client's approver | `scripts/briefing.py WORKDIR --query Q1` |
| Log a follow-up, and list what is due | `scripts/tracker.py follow WORKDIR P1 --note "..." --next YYYY-MM-DD`, then `scripts/tracker.py due WORKDIR` |
| Record outcomes | `scripts/tracker.py set WORKDIR outcomes --json '[{"date":"...","what":"...","source":"..."}]'` |
| Evaluate coverage (pull-through, outcomes, hit rate, what desks led on) | `scripts/evaluate.py WORKDIR` |

## Handing over (step 6 and 7, only after the user approves)

| Need | Tool |
|---|---|
| Give the user the files | `SendUserFile` for tracker.xlsx and pitches.docx |
| Shared tracker, if the user asks for one | Google Sheets connector, or the Sheets artifact type |
| Email drafts, one per approved pitch | Gmail `create_draft` with the recipient from the client's media list. Never `send_message` |
| Log replies to the tracker | Zapier, a workflow on new replies in the outreach label that appends to the tracker sheet, only if the user asks |
| Monthly rerun of steps 1 to 5 | A scheduled task (`create_trigger`) whose prompt names the company, the workdir and this skill, leaving drafts for review |
