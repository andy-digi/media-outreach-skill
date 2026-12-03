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

## What comes next

The skill itself, as a `SKILL.md` with scripts for the steps that can be programmed. Those are the coverage brief, the byline search, the target scoring, the tracker, and the pitch drafts, with the check and send steps kept for a person.
