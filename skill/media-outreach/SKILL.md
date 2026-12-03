---
name: media-outreach
description: Runs a media and creator outreach cycle from a situation or story the user shares. Researches the company's position and coverage, proposes story angles, finds and ranks named journalists and creators from their recent work, and drafts pitches in English and Chinese for review. Use when the user asks for an outreach plan, a media list, pitch targets, journalist research, or pitches for a company, launch or issue, or types /media-outreach.
---

# Media and creator outreach

One cycle runs seven steps. Claude does the research and first drafts for steps 1 to 5. A person decides at step 2 and approves at steps 6 and 7. Nothing is ever sent by the skill.

| Step | What happens | Who decides |
|---|---|---|
| 01 Brief | Pull the company's releases and 90 days of coverage, negative included | A person sets what can be said |
| 02 Angles | Propose angles from the product, the news, and each outlet's agenda | A person picks two or three |
| 03 Find | Search six months of bylines and record one relevant piece per target | |
| 04 Rank | Score targets on fit, recency, audience, and language | |
| 05 Draft | Draft a pitch per target, in Chinese where the outlet writes in Chinese | |
| 06 Check | Open every cited article, confirm beats, check the Chinese | Needs client approval |
| 07 Send | Send on agreed timing, log it, feed replies into the next cycle | Needs client approval |

Read `references/tools.md` for every tool call and script, `references/research.md` before steps 1 and 3, `references/pitch-writing.md` before step 5, and `references/compliance.md` before any target is added. `SCRIPTS` below means this skill's `scripts/` folder.

## Input

The user shares a situation or a story: a company and what is happening (a launch, a funding round, an issue, a policy change), or a story they want told. Settle four things from it, and ask in one message only for what cannot be found by research.

1. The company and its market (default Singapore).
2. The goal of the cycle (launch coverage, reputation after an issue, thought leadership, a specific outlet).
3. The languages the company can pitch in (default English, plus Chinese where the market reads Chinese).
4. Anything the user already knows that is not public (launch date, spokesperson, what cannot be said).

Then create the cycle's working folder and tracker.

```bash
python3 SCRIPTS/tracker.py init WORKDIR --company "NAME" --situation "WHAT THE USER SHARED" --languages en,zh --market SG
```

Set up a task list with the seven steps and a final check, and tick each off as it finishes.

Then check once whether Firecrawl is available. Look for `firecrawl_search` and `firecrawl_scrape` among the session's tools, loading them with ToolSearch "firecrawl" if they are deferred. If they are there, Firecrawl is the primary tool for every search and every page read in the cycle. If they are not, use the secondary route in `references/tools.md` for the whole cycle (WebSearch for search; direct fetch, then the user's browser, then WebFetch for pages) and tell the user in one line that the run is without Firecrawl. If a Firecrawl call fails twice for one page or query, use the secondary route for that item only and carry on with Firecrawl for the rest.

## Step 1. Brief, where the company stands

Research as `references/research.md` describes. Record each fact with its source and date (`tracker.py add WORKDIR facts`), and each piece of coverage with its outlet, author, date, tone and a one-line summary (`tracker.py add WORKDIR coverage`). Read each article into `WORKDIR/pages/` and run `extract_meta.py` on it so the author and date come from the page. Use Firecrawl where it is connected, and otherwise the fallback order in `references/tools.md` (direct fetch, then the user's browser, then a web fetch summary whose byline is always marked to confirm).

If coverage reports an incident still under review, set `open_issue` true and a holding line drawn only from what the company or the outlets have said, with the current status left as a placeholder. Record positioning differences and anything unclear as client questions.

```bash
python3 SCRIPTS/brief.py WORKDIR
```

Show the user the brief's opening, the open issue if any, and the facts that will carry the angles. This matches page 2 of the plan, "Start from where the company is".

## Step 2. Angles

Propose three angles, each resting on at least two fact ids, with best fit, timing and risk (`tracker.py add WORKDIR angles`). One carries the brand, one gives business desks figures, and any angle touching an open issue is marked risk and is for leadership to decide.

Ask the user to pick two or three with AskUserQuestion, then `tracker.py pick WORKDIR A1 A2`. In an unattended run, pick the two lowest-risk angles and say so at the top of the output.

## Step 3. Find the targets, in detail

For each picked angle, find journalists and then creators and industry voices as `references/research.md` sets out. Every target needs a named person, the outlet, the beat confirmed from at least two pieces or an author page, one recent relevant piece with title, date and link, whether the byline was confirmed on the page, the language, the angle, the mode (proactive, reactive or monitor), a fit score and reason, an audience score and reason, and the contact source. Add each with `tracker.py add WORKDIR targets`.

A reporter who covered an open issue is reactive. A target whose angle depends on a leadership decision is monitor. Creators for regulated products follow `references/compliance.md`, and the compliance position is added as a client question.

```bash
python3 SCRIPTS/tracker.py check WORKDIR
```

Fix every problem it lists before moving on. A target with no dated, linked recent piece is dropped, not kept with a guess.

## Step 4. Rank

```bash
python3 SCRIPTS/score.py WORKDIR
```

It computes recency from the piece's date and language from the market, combines them with the fit and audience scores set in step 3, and ranks proactive targets. While an issue is open, proactive targets are marked hold. Show the user the ranked table.

## Step 5. Draft the pitches

Read `references/pitch-writing.md` in full. For each of the top proactive targets (five by default), and for the top creator, choose the variant, write the two sentences (the story, and the assumption it overturns and for whom), then draft. A reporter whose recent piece is the peg gets the reactive commentary variant. Draft a Chinese pitch for each target that publishes in Chinese, written for the outlet. Draft the resolution statement outline for reactive targets, not a feature pitch.

Every figure and claim must already be in the tracker facts. Unconfirmed mechanisms, dates, names and positioning go in [square brackets] marked for client confirmation and are added to the client questions. Record each pitch with its subject, body (paragraphs separated by blank lines), language, and a one-line `why` (`tracker.py add WORKDIR pitches`).

Then check your own drafts in this order. The story pass, where each pitch has an antagonist, a mechanism, a restated story before the ask, and passes the list test. The message pass, where every claim is in the facts and nothing claims more than the source. The line pass, run with the script.

```bash
python3 SCRIPTS/lint_copy.py --workdir WORKDIR
```

Fix every MUST and every SHOULD that is not a deliberate placeholder, then run it again until it is clean apart from open placeholders.

## Step 6. Build the review pack

```bash
python3 SCRIPTS/tracker.py check WORKDIR && python3 SCRIPTS/build_pack.py WORKDIR
```

This writes `tracker.xlsx` (ranked targets with scores visible, coverage, angles, facts, pitches, client questions), `pitches.docx` (each pitch with its target and source, the holding line, placeholders highlighted yellow, draft marking and page numbers) and `plan.md` (the plan in the order of the sample deck). Send the user `tracker.xlsx` and `pitches.docx` with SendUserFile. If the user wants a deck or a shared doc, build it from `plan.md` in the artifact type they ask for.

Tell the user, briefly, the open issue and its holding line, the client questions, every byline still to confirm, and that the Chinese needs a native speaker's check. Stop here. Steps 6 and 7 are the person's.

## Step 7. Only after the user approves named pitches

Create one Gmail draft per approved pitch, addressed from the client's media list, with `create_draft`. Never send. Update each pitch's status to approved or sent in the tracker as the user confirms. If the user asks, set up a monthly scheduled task that reruns steps 1 to 5 into a new workdir and leaves drafts for review, and a Zapier workflow that logs replies to the tracker. Replies and coverage from this cycle become facts and coverage in the next.

## Rules that hold at every step

Every finding carries a link and a date. The skill works without Firecrawl, through the fallbacks in `references/tools.md`, but never lowers the evidence bar to do so. Nothing is guessed: a byline the page does not show is "to confirm", a date the page does not show is left empty, and a fact with no source is not used. Contacts never come from private sources. No proactive pitch goes out during an open issue. The skill drafts and the person sends.
