# Tool calls the skill uses

Use the first available option in each row. The scripts in `scripts/` do every step that does not need judgement or the network.

## Research (steps 1 and 3)

| Need | First choice | Fallback |
|---|---|---|
| Find coverage, bylines and creators | `firecrawl_search` with `query`, `limit` 10 to 20, `tbs` "qdr:m" for the past month or "qdr:y" for the year, `sources` ["news"] for news | `WebSearch` with mode "standard", then "extended" if thin; `scripts/firecrawl_api.py search` with FIRECRAWL_API_KEY |
| Read an article and its byline | `firecrawl_scrape` with `url`, `onlyMainContent` true. Save the JSON result to `WORKDIR/pages/` and run `scripts/extract_meta.py` on it | `WebFetch` asking for title, author, date and summary; `scripts/firecrawl_api.py scrape URL --outdir WORKDIR/pages` |
| Read a long result saved to a file | `Read` or `Bash` with python on the saved JSON | |
| A reporter's other recent work | `firecrawl_search` "site:OUTLET-DOMAIN REPORTER NAME" with `tbs` "qdr:y", or scrape the author page on the outlet's site | `WebSearch` |
| Creators on YouTube | `alexandria_library_read` with provider "youtube-com", capability "videos/search_videos" then "videos/channel_videos" | `firecrawl_search` "site:youtube.com TOPIC" |
| Podcasts | `firecrawl_search` for the show page on Apple Podcasts or Spotify, then `firecrawl_scrape` | `WebSearch` |
| Regulator guidance | `firecrawl_search` "site:mas.gov.sg TOPIC" (or the market's regulator) | `WebSearch` |

Never use a people or contact enrichment tool to find a journalist's personal email. Contacts come from the client's media list or the outlet's published desk only.

## Tracker and outputs (steps 2, 4 and 5)

| Need | Script |
|---|---|
| Start a cycle | `scripts/tracker.py init WORKDIR --company NAME --situation "..." --languages en,zh --market SG` |
| Record facts, coverage, angles, targets, pitches | `scripts/tracker.py add WORKDIR SECTION --json '{...}'` or `--file items.json` |
| Record the open issue and holding line | `scripts/tracker.py set WORKDIR open_issue --json true` and `set WORKDIR holding_line --json '"..."'` |
| Record client questions | `scripts/tracker.py set WORKDIR client_questions --json '[...]'` |
| Record the angles the user picked | `scripts/tracker.py pick WORKDIR A1 A2` |
| Check every record is complete and sourced | `scripts/tracker.py check WORKDIR` |
| Situation brief | `scripts/brief.py WORKDIR` |
| Score and rank targets | `scripts/score.py WORKDIR` |
| Line checks on every draft | `scripts/lint_copy.py --workdir WORKDIR` |
| Review pack (tracker.xlsx, pitches.docx, plan.md) | `scripts/build_pack.py WORKDIR` |

## Handing over (step 6 and 7, only after the user approves)

| Need | Tool |
|---|---|
| Give the user the files | `SendUserFile` for tracker.xlsx and pitches.docx |
| Shared tracker, if the user asks for one | Google Sheets connector, or the Sheets artifact type |
| Email drafts, one per approved pitch | Gmail `create_draft` with the recipient from the client's media list. Never `send_message` |
| Log replies to the tracker | Zapier, a workflow on new replies in the outreach label that appends to the tracker sheet, only if the user asks |
| Monthly rerun of steps 1 to 5 | A scheduled task (`create_trigger`) whose prompt names the company, the workdir and this skill, leaving drafts for review |
