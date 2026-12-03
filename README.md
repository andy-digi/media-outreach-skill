# media-outreach-skill

A Claude skill that runs one media and creator outreach cycle for a company. You describe a situation or a story in a sentence or two. Claude researches where the company stands, proposes story angles for you to pick, finds named journalists and creators from their recent work, builds the case for pitching each one, drafts pitches in English and Chinese, and hands you a review pack. It never sends anything. A person picks the angles, checks the research and approves every pitch.

It covers any kind of outreach. Spokesperson commentary on a story a desk is already covering, human stories, corporate news, launches, data stories, events, reactive commentary on a running story, and outreach while an issue is open.

## What it does, step by step

| Step | What Claude does | What you do |
|---|---|---|
| 1. Brief | Reads the company's own news and 90 days of coverage on the company and the topic, runs a risk scan, checks what named peers have announced, records the spokesperson's standing and the public moments in the next four months | Confirm what can be said |
| 2. Angles | Proposes three story angles, each resting on at least two sourced facts, with the desk it suits and its timing | Pick the angles |
| 3. Targets | Finds named journalists and creators who wrote on the topic recently, reads each article for the byline and date, and builds a five-part case for each (their beat shown by two pieces, what their coverage keeps returning to, the live news story and the question it leaves open, the gap the pitch fills, and anything else that bears on it) | Check the list |
| 4. Rank | Scores every target on fit, recency, audience and language, and holds the fit score at 3 until the case is complete | Challenge any ranking |
| 5. Draft | Writes a pitch per top target in the variant that suits the outreach, opening on the reporter's news story and interest, then runs line checks for banned words, punctuation, British spelling and any figure not in the facts | Edit |
| 6. Approve | Builds the review pack, and Gmail drafts if you ask | Approve and send yourself |
| 7. Evaluate | After coverage runs, reports pieces by language, format and tier, tone, message pull-through, outcomes and which pitched targets ran | Decide the next cycle |

Every record lives in one tracker file per cycle. The tracker refuses a target without a sourced recent piece, a contact address that did not come from the client's media list, a media database or a published desk, an exclusive offered to two outlets, a person from the story offered without consent, a Chinese pitch marked approved before a native speaker has checked it, and a pitch while an issue is open without the holding line.

## What you get

For each cycle, in a work folder you name.

| File | What it is |
|---|---|
| `brief.md` | The situation brief. The company's facts with sources, coverage newest first, the risk scan, the peer check, the spokesperson's standing, key messages and public moments |
| `outreach.json` | The cycle itself, which every other file is built from. Attach it to a new chat to carry on the cycle |
| `tracker.xlsx` | Ranked targets with every score visible and the full case for each, plus coverage, angles, facts, messages, voices, public moments, pitches and questions for the client |
| `pitches.docx` | Every pitch with its target, the piece it responds to, why this reporter, the holding line where an issue is open, unconfirmed text highlighted yellow, a draft marking and page numbers |
| `plan.md` | The outreach plan in reading order, which Claude can turn into a deck or a doc |
| `briefing_T1.docx` | On request, an interview briefing book for the spokesperson on one reporter, or a media query briefing for the client's approver |
| `evaluation.md` | After coverage, the results report |

What it will not do. Send any email or message, guess a byline or a contact address, use a personal email found through enrichment tools, invent a figure, or pitch while an issue is open.

## Prerequisites

### A Claude plan with skills and code execution

The skill runs Python scripts, so it needs code execution. Skills are available on the Free, Pro, Max, Team and Enterprise plans.

| Plan | Where to turn it on |
|---|---|
| Free, Pro, Max | Settings, then Capabilities. Turn on Code execution and file creation (called Create and edit files in the newer settings layout) |
| Team, Enterprise | An owner turns on Code execution and file creation and Skills in Organization settings, under Plugins and skills, in the Policy tab |

### Python packages

On claude.ai the code execution sandbox already has these. In Claude Code on your own machine, install them once.

```bash
python3 --version          # 3.9 or later
pip install python-docx openpyxl requests
```

`python-docx` builds the Word files and `openpyxl` the spreadsheet. `requests` is optional; `fetch_page.py` falls back to the standard library without it.

### Firecrawl (recommended)

Firecrawl is how the skill searches the web and reads articles. It returns each page's metadata, which is where the byline and publication date come from, so the research is reliable only with it. The skill still runs without it (see the fallbacks below), but more bylines come back marked "to confirm".

**Plan.** The free plan is enough. It gives 1,000 credits a month, refreshed monthly, with no credit card. A search costs 2 credits and reading one article costs 1, so the free plan covers 500 searches or 1,000 articles a month. A full cycle (brief, targets with their cases, and a few retries) used about 40 credits in testing, so the free plan covers roughly 20 cycles a month. Unused free credits do not roll over. Move to the Hobby plan only if you run many cycles a month or several people share one account.

**Sign up.**

1. Go to [firecrawl.dev](https://www.firecrawl.dev) and sign up with Google, GitHub or an email address. New accounts start on the free plan.
2. Nothing else is needed for Claude chat. For a terminal or scheduled run outside Claude chat, copy your API key from the dashboard at [firecrawl.dev/app/api-keys](https://www.firecrawl.dev/app/api-keys).

**Add Firecrawl to Claude.**

1. In Claude, open the [Firecrawl connector page](https://claude.ai/directory/connectors/firecrawl) (or search for Firecrawl in Customize, then Connectors).
2. Click Connect. Claude opens Firecrawl in your browser. Sign in, choose your team, and approve access. You do not paste an API key.
3. In a chat, click the + button at the bottom left, open Connectors, and check Firecrawl is turned on.

In Claude Code, the connector loads from your Claude account when you sign in with the same account. To add it to Claude Code on its own instead, run `claude mcp add --transport http firecrawl https://mcp.firecrawl.dev/v2/mcp-oauth`, then finish the sign-in from `/mcp`.

To check it works, ask Claude in a chat to "search the web with Firecrawl for [any recent news story]". The reply should show Firecrawl tool calls.

**Without Firecrawl.** The skill falls back in this order and says which route it used.

| Route | What it needs | Notes |
|---|---|---|
| Claude's web search and fetch | Nothing extra | Works everywhere. Bylines read this way are always marked "to confirm" |
| Direct fetch | Claude Code on your own machine | `fetch_page.py` reads the page itself and catches redirects. Does not run in Claude chat |
| Your browser | Claude in Chrome | For paywalled or blocked sites you can open yourself |
| Firecrawl API | A `FIRECRAWL_API_KEY` environment variable | Only for terminal or scheduled runs where the connector is not added. Needs a Firecrawl account, so it is not a fallback for users without one |

### Optional connectors

| Connector | Used for |
|---|---|
| Gmail | One draft per approved pitch, saved as a draft and never sent |
| Google Sheets | A shared tracker, if you ask for one |
| Zapier | Logging replies to the tracker, if you ask |
| Scheduled tasks | A monthly rerun of steps 1 to 5 that leaves drafts for review |

### From the client, before anything goes out

The skill flags these as questions rather than guessing them. The client's media list or a media database for contact addresses, one named approver, the single media contact if an issue is open, confirmation of every figure, consent and vetting for any person from the story, and a native speaker to check Chinese pitches.

## Installing

You do not need Claude Code. The skill runs in an ordinary Claude chat on the web, desktop or mobile app, and every script runs in Claude's own code sandbox, so nothing is installed on your computer. Claude Code is only another way to run it.

### In Claude chat (web, desktop or mobile)

1. Get the package. Either download `media-outreach.skill` from a Claude conversation, or build it from this repo.

   ```bash
   git clone https://github.com/andy-digi/media-outreach-skill.git
   cd media-outreach-skill/skill
   zip -r media-outreach.zip media-outreach -x '*/__pycache__/*'
   ```

   The repo is private, so cloning needs a GitHub account with access to it (sign in with `gh auth login` first, or download the zip from the repo page).

   The zip must contain the `media-outreach` folder at its top level, with `SKILL.md` inside it. A `.skill` file is the same zip under another name; rename it to `.zip` if the upload asks for one.
2. Check that code execution is on (see Prerequisites).
3. Open Customize, then Skills.
4. Click the plus button, then Create skill, then Upload a skill, and choose the zip.
5. Make sure the skill's toggle is on.
6. Sign up for Firecrawl and add its connector (see Prerequisites), and any optional connectors you want.

A skill you upload is private to your account. On a Team or Enterprise plan you can share it from Customize, then Skills, once an owner has turned sharing on.

Skills turned on in your Claude account also load in Claude Code when you sign in with the same account, so one upload covers both.

### Running it in Claude chat, and how it differs from Claude Code

| | Claude chat | Claude Code |
|---|---|---|
| Install | Upload the zip once. Nothing on your computer | Copy the folder and install the Python packages, or sign in with the account the skill was uploaded to |
| Python packages | Already in Claude's sandbox | `pip install python-docx openpyxl requests` |
| Reading articles | Firecrawl connector first (recommended), then Claude's web search, then Claude in Chrome for pages you can open yourself. The sandbox cannot fetch most websites directly, so `fetch_page.py` direct fetch does not run | Firecrawl, then direct fetch from your machine, then Chrome, then web search |
| Where the cycle lives | Inside the one conversation | In a folder on your computer |
| Carrying on later | Claude sends `outreach.json` with the review pack. Attach it to a new chat, say "carry on this outreach cycle", and Claude picks up where it left off | Point Claude at the same folder |
| Monthly reruns | A scheduled task, set up from the chat | The same |

In chat, keep the latest `outreach.json` Claude sends. It is the whole cycle (facts, coverage, angles, targets and their cases, pitches, follow-ups and results), and `tracker.xlsx` and the Word files are built from it. Claude sends a fresh copy whenever the tracker changes. If you work in a Claude Project, you can save it to the Project's files so every chat in the Project can use it.

### In Claude Code (optional)

If you already uploaded the skill in Claude chat, it loads in Claude Code when you sign in with the same account, and you only need the Python packages below. Otherwise, copy the skill folder into your personal skills folder, so it loads in every project.

```bash
git clone https://github.com/andy-digi/media-outreach-skill.git
mkdir -p ~/.claude/skills
cp -R media-outreach-skill/skill/media-outreach ~/.claude/skills/
pip install python-docx openpyxl requests
```

For one project only, copy it to `.claude/skills/media-outreach` inside that project instead. If the skills folder did not exist when Claude Code started, restart it. Run `/skills` to see it listed.

### Updating

Pull the repo and repeat the install. On claude.ai, delete the old skill from Customize, then Skills, and upload the new zip. In Claude Code, copy the folder over the old one.

### Checking the install

From the repo root, run the tests. They run every script on anonymised fixtures and need no network.

```bash
bash tests/run_cases.sh
```

## Using it

Type `/media-outreach` or ask in plain words, and give the situation. For example.

> Run media outreach for [company]. We want [spokesperson] quoted on [topic] in Singapore and Hong Kong, in English and Chinese, and we have [news] to announce next month.

Claude starts a work folder, shows you the brief, and asks you to pick angles before it researches targets. Say "reactive" for a running story, which starts from the last 72 hours of coverage.

## What is in this repo

`docs/workflow.md` sets out the seven steps, the tools behind each, and the guardrails. `docs/case-study-test.md` records the test passes against past campaigns, described by type only, and a live end-to-end run, with what each changed in the skill.

| File | What it does |
|---|---|
| `SKILL.md` | The seven steps and when each tool and script runs |
| `references/research.md` | How to research the situation, the journalists and creators, and the case for each target |
| `references/pitch-writing.md` | The writing rules for pitches, creator notes and holding lines |
| `references/compliance.md` | Contacts, open issues, regulated products and claims |
| `references/tools.md` | Every tool call the skill makes, with fallbacks |
| `scripts/tracker.py` | The cycle's tracker, with checks that every record is complete and sourced |
| `scripts/extract_meta.py` | Reads byline, date and outlet from scraped pages, flags redirected, syndicated and machine-translated pages, and refuses to guess |
| `scripts/brief.py` | The situation brief from 90 days of coverage |
| `scripts/fit_case.py` | Checks and writes out the five-part case for each target |
| `scripts/score.py` | Scores and ranks targets on fit, recency, audience and language |
| `scripts/lint_copy.py` | Line checks on every draft, including figures that are not in the facts |
| `scripts/build_pack.py` | `tracker.xlsx`, `pitches.docx` and `plan.md` for review |
| `scripts/briefing.py` | Interview briefing books and media query briefings |
| `scripts/evaluate.py` | Coverage results, message pull-through, outcomes, hit rate and open follow-ups |
| `scripts/fetch_page.py` | Reads pages without Firecrawl, by direct fetch or from your browser |
| `scripts/browser_snippet.js` | The script Claude in Chrome runs on an article to return its byline fields |
| `scripts/firecrawl_api.py` | Optional direct Firecrawl calls where a key exists but the connector is not added |
