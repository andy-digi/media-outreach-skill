# media-outreach-skill

A Claude skill for media and creator outreach, in development. It will run one outreach cycle for a company, from story angles to a ranked list of reporters and creators to pitches in English and Chinese, and leave everything in a tracker for a person to check before anything is sent.

## What is here now

`docs/workflow.md` sets out the seven steps, the tools behind each, and the guardrails. It is the specification the skill will be built to.

`samples/the sample company` holds the working sample the method came from, a 12 slide outreach plan for the sample company built in December 2026.

| File | What it is |
|---|---|
| `outreach-sample.pptx` | The PowerPoint version |
| `build_pptx.py` | Rebuilds the PowerPoint with python-pptx |
| `slides/gen_slides.py` | Rebuilds the Claude Slides version into `slides/project/` |

To rebuild either version, run `python3 samples/the sample company/build_pptx.py` or `python3 samples/the sample company/slides/gen_slides.py`.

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
| `scripts/evaluate.py` | Coverage results, message pull-through, hit rate, and what desks led on |
| `scripts/fetch_page.py` | Reads pages without Firecrawl, by direct fetch or from the user's browser |
| `scripts/browser_snippet.js` | The script Claude in Chrome runs on an article to return its byline fields |
| `scripts/firecrawl_api.py` | Optional direct Firecrawl calls where a key exists but the tools are not connected |

`tests/run_the sample company.sh` runs every script on the the sample company sample, and `tests/run_cases.sh` tests the reactive mode, peer check, voices, exclusives, and evaluation on an anonymised fixture. Run both from the repo root.

`docs/case-study-test.md` records the test against thirteen past campaigns, described by type only, and what each changed in the skill.
