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

For each cycle. In Claude chat these arrive as files in the conversation.

| File | What it is |
|---|---|
| `brief.md` | The situation brief. The company's facts with sources, coverage newest first, the risk scan, the peer check, the spokesperson's standing, key messages and public moments |
| `outreach.json` | The cycle itself, which every other file is built from. Keep the latest copy, and attach it to a new chat to carry on the cycle |
| `tracker.xlsx` | Ranked targets with every score visible and the full case for each, plus coverage, angles, facts, messages, voices, public moments, pitches and questions for the client |
| `pitches.docx` | Every pitch with its target, the piece it responds to, why this reporter, the holding line where an issue is open, unconfirmed text highlighted yellow, a draft marking and page numbers |
| `plan.md` | The outreach plan in reading order, which Claude can turn into a deck or a doc |
| `briefing_T1.docx` | On request, an interview briefing book for the spokesperson on one reporter, or a media query briefing for the client's approver |
| `evaluation.md` | After coverage, the results report |

What it will not do. Send any email or message, guess a byline or a contact address, use a personal email found through enrichment tools, invent a figure, or pitch while an issue is open.

## What you need

| | Needed for | Cost |
|---|---|---|
| A Claude account with code execution turned on | Running the skill. Free, Pro, Max, Team and Enterprise plans all work | Your current plan |
| A Firecrawl account, connected to Claude | Reading articles for bylines and dates. Recommended, not required | Free plan (1,000 credits a month) is enough |
| Claude in Chrome | Reading paywalled pages you can open yourself. Optional | Free |
| Gmail, Google Sheets, Zapier connectors | Email drafts, a shared tracker, logging replies. Optional | Free to connect |
| From the client | Their media list, one approver, confirmed figures, consent from anyone in the story, a native speaker for Chinese pitches | The skill asks for these as it goes |

You do not need Claude Code, GitHub, Python or anything installed on your computer. The skill runs in an ordinary Claude chat on the web, desktop or mobile app, and its scripts run in Claude's own sandbox.

## Set up in Claude chat (about 10 minutes)

Do the steps in order. Each ends with a check.

### Step 1. Turn on code execution

The skill runs Python scripts, so Claude needs code execution.

- **Free, Pro or Max.** In Claude, open Settings, then Capabilities, and turn on **Code execution and file creation** (called **Create and edit files** in the newer settings layout).
- **Team or Enterprise.** An owner opens Organization settings, then Plugins and skills, then the Policy tab, and turns on both **Code execution and file creation** and **Skills**. Members cannot change this themselves.

Check. The setting shows as on.

### Step 2. Create a Firecrawl account

1. Go to [firecrawl.dev](https://www.firecrawl.dev) and click Sign up.
2. Sign up with Google, GitHub or an email address. New accounts start on the free plan, and no card is asked for.

Check. You can see the Firecrawl dashboard with 1,000 credits.

Which plan. The free plan is enough. It gives 1,000 credits a month, refreshed monthly. A search costs 2 credits and reading one article costs 1, so it covers 500 searches or 1,000 articles a month. A full cycle used about 40 credits in testing, which is roughly 20 cycles a month on the free plan. Unused credits do not roll over. Move to the Hobby plan only if you run many cycles a month or several people share one account.

### Step 3. Connect Firecrawl to Claude

1. Open the [Firecrawl connector in Claude](https://claude.ai/directory/connectors/firecrawl), or in Claude open Customize, then Connectors, and search for Firecrawl.
2. Click Connect. Firecrawl opens in your browser.
3. Sign in with the account from step 2, choose your team, and approve access. You do not need an API key.

Check. Start a new chat, click the **+** button at the bottom left, open Connectors, and make sure Firecrawl is turned on. Then ask "Search the web with Firecrawl for today's news on [any topic]". The reply should show Firecrawl being used.

### Step 4. Download the skill file

Download **[dist/media-outreach.zip](dist/media-outreach.zip)** from this repo. On GitHub, open the file and click the download button (Download raw file). Do not unzip it. The repo is private, so you need to be signed in to GitHub with access to it; if you do not have access, ask the owner to send you the file.

If someone sent you `media-outreach.skill` in a Claude chat instead, download that. It is the same file; if the upload in step 5 does not accept it, rename it to `media-outreach.zip`.

Do not use GitHub's green Code button, then Download ZIP. That downloads the whole repo, which Claude will not accept as a skill.

Check. You have one file, `media-outreach.zip`, of about 60 KB.

### Step 5. Upload the skill to Claude

1. In Claude, open Customize, then Skills.
2. Click the **+** button, then **Create skill**, then **Upload a skill**.
3. Choose `media-outreach.zip`.

Check. **media-outreach** appears in your skills list with its toggle on. If the toggle is off, turn it on.

### Step 6. Try it

Start a new chat, make sure Firecrawl is on (step 3), and type

> /media-outreach Run media outreach for [company]. We want [spokesperson] quoted on [topic] in Singapore, in English and Chinese.

Check. Claude says it is using the media-outreach skill, researches, and shows you a situation brief, then asks you to pick angles.

That is the whole setup. The skill is private to your account. On a Team or Enterprise plan you can share it from Customize, then Skills, once an owner has turned sharing on.

## If something goes wrong

| What you see | What to do |
|---|---|
| The upload is rejected | Make sure you uploaded `dist/media-outreach.zip` and not the whole repo. The zip must hold a folder called `media-outreach` with `SKILL.md` inside it. Check code execution is on (step 1) |
| There is no Skills page, or no Upload option | Code execution or Skills is off. On Team or Enterprise, ask an owner to do step 1 |
| Claude does not use the skill | Type `/media-outreach` at the start of the message, or say "use the media-outreach skill". Check its toggle is on in Customize, then Skills |
| Claude says Firecrawl is not available | Turn Firecrawl on under the **+** button in that chat. If it is missing, repeat step 3 |
| Firecrawl says you are out of credits | Wait for the monthly refresh or move to a paid plan. The skill falls back to Claude's own web search meanwhile, with more bylines marked "to confirm" |
| Many bylines come back "to confirm" | Usually paywalled pages. Connect Claude in Chrome and open the page in your own browser when Claude asks |

## Using it day to day

Type `/media-outreach` or ask in plain words, and give the situation. Claude shows you the brief and asks you to pick angles before it researches reporters. Say "reactive" for a running story, which starts from the last 72 hours of coverage.

**Keep the latest `outreach.json`.** In a chat, the cycle lives inside that one conversation. Claude sends `outreach.json` with the review pack and again whenever the tracker changes. To carry on in another chat (follow-ups, results, evaluation), attach it and say "carry on this outreach cycle". If you work in a Claude Project, save it to the Project's files so every chat there can use it.

**Monthly reruns.** Ask Claude in a chat to set up a scheduled task that reruns the research for the company each month and leaves drafts for review.

**Updating the skill.** Download the new `dist/media-outreach.zip`, delete the old skill in Customize, then Skills (the **...** button, then Delete), and upload the new one as in step 5.

## Set up in Claude Code (optional)

Only if you also want to run it in Claude Code in a terminal.

1. If you uploaded the skill in Claude chat, sign in to Claude Code with the same account and it loads the skill and your connectors. Go to step 3.
2. Otherwise, copy the skill folder into your personal skills folder.

   ```bash
   git clone https://github.com/andy-digi/media-outreach-skill.git
   mkdir -p ~/.claude/skills
   cp -R media-outreach-skill/skill/media-outreach ~/.claude/skills/
   ```

   The repo is private, so cloning needs a GitHub account with access (run `gh auth login` first). For one project only, copy it to `.claude/skills/media-outreach` inside that project. Restart Claude Code if the skills folder is new.
3. Install the Python packages once (Python 3.9 or later).

   ```bash
   pip install python-docx openpyxl requests
   ```

4. If Firecrawl did not come over from your Claude account, add it with `claude mcp add --transport http firecrawl https://mcp.firecrawl.dev/v2/mcp-oauth`, then run `/mcp` and finish the sign-in.

Check. Run `/skills` and look for media-outreach.

### How Claude chat and Claude Code differ

| | Claude chat | Claude Code |
|---|---|---|
| Install | Upload the zip once | Synced from your Claude account, or the folder copied in, plus the Python packages |
| Reading articles | Firecrawl, then Claude's web search, then Claude in Chrome. The sandbox cannot fetch most sites directly | Firecrawl, then a direct fetch from your machine, then Chrome, then web search |
| Where the cycle lives | Inside the conversation, carried on with `outreach.json` | In a folder on your computer |
| Without the Firecrawl connector | Claude's web search | Also `FIRECRAWL_API_KEY` from [firecrawl.dev/app/api-keys](https://www.firecrawl.dev/app/api-keys) for terminal or scheduled runs |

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

## For maintainers

After changing anything under `skill/media-outreach`, run the tests and rebuild the upload file, then commit both.

```bash
bash tests/run_cases.sh
./build.sh
```

The tests run every script on anonymised fixtures and need no network. `build.sh` writes `dist/media-outreach.zip` with the `media-outreach` folder at its top level, which is the layout Claude's upload expects. Keep the description in `SKILL.md` under 200 characters, the limit for skills uploaded to claude.ai.
