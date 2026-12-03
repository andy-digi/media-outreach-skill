# media-outreach-skill

A Claude skill for any media and creator outreach, from spokesperson commentary, human stories and corporate news to launches, data stories, events, reactive work and issues. It runs one outreach cycle for a company, from story angles to a ranked list of reporters and creators to pitches in English and Chinese, and leaves everything in a tracker for a person to check before anything is sent.

## The method

`docs/workflow.md` sets out the seven steps, the tools behind each, and the guardrails.

## The skill

`skill/media-outreach` is the skill. Share a situation or a story and it runs one outreach cycle. It researches where the company stands, proposes angles for a person to pick, finds and scores named journalists and creators from their recent work, drafts pitches in English and Chinese, and builds a review pack. It never sends anything.

| File | What it does |
|---|---|
| `SKILL.md` | The seven steps and when each tool and script runs |
| `references/research.md` | How to research the situation, the journalists, and the creators |
| `references/pitch-writing.md` | The writing rules for pitches, creator notes, and holding lines |
| `references/compliance.md` | Contacts, open issues, regulated products, and claims |
| `references/tools.md` | Every tool call the skill makes, with fallbacks |
| `scripts/tracker.py` | The cycle's tracker, with checks that every record is complete and sourced |
| `scripts/extract_meta.py` | Reads byline, date, and outlet from scraped pages, and refuses to guess |
| `scripts/brief.py` | The situation brief from 90 days of coverage |
| `scripts/score.py` | Scores and ranks targets on fit, recency, audience, and language |
| `scripts/lint_copy.py` | Line checks on every draft, including figures that are not in the facts |
| `scripts/build_pack.py` | `tracker.xlsx`, `pitches.docx`, and `plan.md` for review |
| `scripts/briefing.py` | Interview briefing books for spokespeople, and media query briefings for the client's approver |
| `scripts/evaluate.py` | Coverage results, message pull-through, outcomes, hit rate, open follow-ups, and what desks led on |
| `scripts/fetch_page.py` | Reads pages without Firecrawl, by direct fetch or from the user's browser |
| `scripts/browser_snippet.js` | The script Claude in Chrome runs on an article to return its byline fields |
| `scripts/firecrawl_api.py` | Optional direct Firecrawl calls where a key exists but the tools are not connected |

`tests/run_cases.sh` runs every script on anonymised fixtures, covering the tracker checks, a planned spokesperson and human story cycle, several markets and spokespeople, queries, follow-ups, briefing books, reactive mode, peer check, voices, exclusives, copy checks, the review pack, evaluation, and byline reading by every route. Run it from the repo root.

`docs/case-study-test.md` records two test passes against thirteen past campaigns, described by type only, and what each changed in the skill.
