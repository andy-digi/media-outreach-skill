---
name: media-outreach
description: Runs any media and creator outreach from a situation or story the user shares, planned or reactive, including spokesperson commentary, human stories, corporate news, launches, data stories, events and issues. Researches the company's position, coverage, peers and public moments, proposes story angles, finds and ranks named journalists and creators from their recent work, drafts pitches in English and Chinese for review, and evaluates coverage afterwards. Use when the user asks for an outreach plan, a media list, pitch targets, journalist research, a reactive response to a running story, or pitches for a company, launch or issue, or types /media-outreach.
---

# Media and creator outreach

One cycle runs seven steps. Claude does the research and first drafts for steps 1 to 5. A person decides at step 2 and approves at steps 6 and 7. Nothing is ever sent by the skill.

| Step | What happens | Who decides |
|---|---|---|
| 01 Brief | Pull the company's releases, 90 days of coverage on the company and the topic, and a risk scan | A person sets what can be said |
| 02 Angles | Propose angles from the product, the news, and each outlet's agenda | A person picks two or three |
| 03 Find | Search six months of bylines and record one relevant piece per target | |
| 04 Rank | Score targets on fit, recency, audience, and language | |
| 05 Draft | Draft a pitch per target, in Chinese where the outlet writes in Chinese | |
| 06 Check | Open every cited article, confirm beats, check the Chinese | Needs client approval |
| 07 Send | Send on agreed timing, log it, feed replies into the next cycle | Needs client approval |

Read `references/tools.md` for every tool call and script, `references/research.md` before steps 1 and 3, `references/pitch-writing.md` before step 5, and `references/compliance.md` before any target is added. `SCRIPTS` below means this skill's `scripts/` folder.

## Input

The user shares a situation or a story: a company and what is happening (a launch, results, a funding round, an expert view on a topic, a person's story, a report, an event, an issue, a policy change), or a story they want told. Settle five things from it, and ask in one message only for what cannot be found by research.

1. The company and its market (default Singapore).
2. The type of outreach, one or more of spokesperson (commentary or an expert on a story angle), human (people stories), corporate (results, milestones, funding, partnerships, appointments, community work), launch, data (a survey or report), event, reactive, and issue. The table in `references/research.md` says what each type needs.
3. The goal (coverage of a launch, a spokesperson's profile on a topic, a person's story told, a specific outlet).
4. The languages the company can pitch in (default English, plus Chinese where the market reads Chinese).
5. Anything the user already knows that is not public (launch date, spokesperson, what cannot be said).

Then decide the mode. A planned cycle is the default. A reactive run is for a decision the company makes during a running news event, or an inbound media query, where the window is hours or days; see "Reactive runs" below.

Then create the cycle's working folder and tracker.

```bash
python3 SCRIPTS/tracker.py init WORKDIR --company "NAME" --situation "WHAT THE USER SHARED" --languages en,zh --market SG --mode planned --type spokesperson,human
```

If the user attaches an `outreach.json` from an earlier conversation, do not init. Copy it into a new WORKDIR as `outreach.json`, run `tracker.py check WORKDIR` and `tracker.py due WORKDIR`, and carry on from the first step that is not done.

Set up a task list with the seven steps and a final check, and tick each off as it finishes.

Then check once whether Firecrawl is available. Look for `firecrawl_search` and `firecrawl_scrape` among the session's tools, loading them with ToolSearch "firecrawl" if they are deferred. If they are there, Firecrawl is the primary tool for every search and every page read in the cycle. If they are not, use the secondary route in `references/tools.md` for the whole cycle (WebSearch for search; direct fetch, then the user's browser, then WebFetch for pages) and tell the user in one line that the run is without Firecrawl. If a Firecrawl call fails twice for one page or query, use the secondary route for that item only and carry on with Firecrawl for the rest.

## Step 1. Brief, where the company stands

Research as `references/research.md` describes, for the type of outreach. Most cycles are about what the company wants to say, so start from the company's own news and the coverage of the topic, and run the short risk scan before anything is pitched. Record each fact with its source and date (`tracker.py add WORKDIR facts`), and each piece of coverage with its outlet, author, date, tone and a one-line summary (`tracker.py add WORKDIR coverage`). Read each article into `WORKDIR/pages/` and run `extract_meta.py` on it so the author and date come from the page. Use Firecrawl where it is connected, and otherwise the fallback order in `references/tools.md` (direct fetch, then the user's browser, then a web fetch summary whose byline is always marked to confirm).

Then, as `references/research.md` steps 5 to 9 set out for the type, record the peer check (a fact with `"kind": "peer_check"`), the public moments ahead (`tracker.py add WORKDIR hooks`), three or four key messages each proved by facts (`add WORKDIR messages`), the spokesperson's standing (a fact with `"kind": "standing"`), and any voices from inside the story that the client can offer (`add WORKDIR voices`, with consent and vetting). Tag coverage likely to become a media query with `query_risk`. For a cycle across several markets, init with `--markets SG,MY,ID` and give each target its `market`. Record two or three likely news scenarios with prepared lines, so a later reactive run starts from a template.

If coverage reports an incident still under review, or leadership is changing, set `open_issue` true, a holding line drawn only from what the company or the outlets have said with the current status left as a placeholder, and `issue_protocol` with the one media contact, what is paused and the line (`references/compliance.md`). Record positioning differences and anything unclear as client questions.

```bash
python3 SCRIPTS/brief.py WORKDIR
```

Show the user the brief's opening, the open issue if any, the peer check, and the facts and public moments that will carry the angles. This matches page 2 of the plan, "Start from where the company is".

## Step 2. Angles

Propose three angles, each resting on at least two fact ids, with the desk it is written for, best fit, timing and risk (`tracker.py add WORKDIR angles`). One carries the brand, one gives business desks figures, and any angle touching an open issue is marked risk and is for leadership to decide. Consider recasting the subject for a different desk, tying an ask to a public moment, and leading on a gap the peer check found.

Ask the user to pick two or three with AskUserQuestion, then `tracker.py pick WORKDIR A1 A2`. In an unattended run, pick the two lowest-risk angles and say so at the top of the output.

## Step 3. Find the targets, in detail

For each picked angle, find journalists and then creators and industry voices as `references/research.md` sets out. Every target needs a named person, the outlet, the beat confirmed from at least two pieces or an author page, one recent relevant piece with title, date and link, whether the byline was confirmed on the page, the language, the angle, the mode (proactive, reactive or monitor), a fit score with the case behind it (`fit_case`, in five parts: the beat shown by two pieces, the reporter's interest read across their coverage, the live news cycle and the question it leaves open, the gap the pitch fills, and anything else that bears on it; see `references/research.md`), an audience score and reason, the contact source, and its format, tier and what it is offered. Add each with `tracker.py add WORKDIR targets`.

Cover the formats and tiers the story needs: trade and vertical titles for a specialist audience, broadcast, radio and Chinese-language desks for the general public, and two or three reporters to pre-brief before an announcement. One exclusive per angle at most; `tracker.py check` refuses two. For several spokespeople, give each topic one owner.

A reporter who covered an open issue is reactive. A target whose angle depends on a leadership decision is monitor. Creators for regulated products follow `references/compliance.md`, and the compliance position is added as a client question.

```bash
python3 SCRIPTS/tracker.py check WORKDIR
```

Fix every problem it lists before moving on. A target with no dated, linked recent piece is dropped, not kept with a guess.

## Step 4. Rank

```bash
python3 SCRIPTS/score.py WORKDIR
```

It holds a proactive target's fit at 3 until its case is complete, computes recency from the piece's date and language from the market, combines them with the fit and audience scores set in step 3, and ranks proactive targets. While an issue is open, proactive targets are marked hold. Show the user the ranked table.

## Step 5. Draft the pitches

Read `references/pitch-writing.md` in full. For each of the top proactive targets (five by default), and for the top creator, choose the variant for the type of outreach (spokesperson, human story, corporate news, data, launch and review, event invitation, reactive, feature or creator note), write the two sentences (the story, and the assumption it overturns and for whom), then draft. A reporter whose recent piece is the peg gets the reactive commentary variant. Draft a Chinese pitch for each target that publishes in Chinese, written for the outlet. Draft the resolution statement outline for reactive targets, not a feature pitch.

Lead each pitch on the concrete thing the desk will headline and place the frame inside it. For opinion pages and trade titles, use the byline and op-ed variant; for a person telling their own story, the first-person column. Any pitch not in English needs a native speaker's check, recorded as `native_checked`, before approval. Match the offer to the format. Offer a voice only once their consent is yes and the client has vetted them, and list their id in the pitch's `voices`. Every figure and claim must already be in the tracker facts, and a claim of first, only or ahead of peers needs the peer check. Unconfirmed mechanisms, dates, names and positioning go in [square brackets] marked for client confirmation and are added to the client questions. Record each pitch with its subject, body (paragraphs separated by blank lines), language, and a one-line `why` (`tracker.py add WORKDIR pitches`).

Then check your own drafts in this order. The story pass, where each pitch has an antagonist, a mechanism, a restated story before the ask, and passes the list test. The message pass, where every claim is in the facts and nothing claims more than the source. The line pass, run with the script.

```bash
python3 SCRIPTS/lint_copy.py --workdir WORKDIR
```

Fix every MUST and every SHOULD that is not a deliberate placeholder, then run it again until it is clean apart from open placeholders.

## Step 6. Build the review pack

```bash
python3 SCRIPTS/tracker.py check WORKDIR && python3 SCRIPTS/build_pack.py WORKDIR
```

This writes `tracker.xlsx` (ranked targets with scores, formats and offers visible, coverage, angles, facts, key messages, voices, public moments, pitches, client questions), `pitches.docx` (each pitch with its target and source, the holding line, placeholders highlighted yellow, draft marking and page numbers) and `plan.md` (the plan in the order of the sample deck). Send the user `tracker.xlsx`, `pitches.docx` and `outreach.json` with SendUserFile, and say in one line that `outreach.json` is the file to attach in a new conversation to carry on the cycle. In a chat the work folder does not outlast the conversation. Send `outreach.json` again whenever the tracker changes after that (follow-ups, results, outcomes). If the user wants a deck or a shared doc, build it from `plan.md` in the artifact type they ask for.

When an interview is agreed, set the interview details and likely questions on the target and build the spokesperson's briefing book with `python3 SCRIPTS/briefing.py WORKDIR --target T1`.

Tell the user, briefly, the open issue and its holding line, the client questions, every byline still to confirm, and that the Chinese needs a native speaker's check. Stop here. Steps 6 and 7 are the person's.

## Step 7. Only after the user approves named pitches

Create one Gmail draft per approved pitch, addressed from the client's media list, with `create_draft`. Never send. Update each pitch's status to approved or sent in the tracker as the user confirms. If the user asks, set up a monthly scheduled task that reruns steps 1 to 5 into a new workdir and leaves drafts for review, and a Zapier workflow that logs replies to the tracker. Replies and coverage from this cycle become facts and coverage in the next.

Log every follow-up with `tracker.py follow WORKDIR P1 --note "..." --next YYYY-MM-DD` and check `tracker.py due WORKDIR` at the start of each session. Broadcast slots can slip by months; keep following up until the piece runs or the producer drops it.

When a reporter asks a question, record it (`tracker.py add WORKDIR queries` with outlet, reporter, asked, deadline and status), draft the response as `references/pitch-writing.md` sets out, and build the approver's briefing with `python3 SCRIPTS/briefing.py WORKDIR --query Q1`. After any interview, run the fact check in `references/compliance.md` and log what was corrected.

After an event or a briefing, record each attendee's interest and the follow-up planned, and give the client a recap the next day. Once coverage runs, read each piece and record it (`tracker.py add WORKDIR results`, with the key messages it carried, its format and language, and what it led on), then run the evaluation.

```bash
python3 SCRIPTS/evaluate.py WORKDIR
```

Record what changed because of the coverage as outcomes (a client decision, follow-on work, a policy or peer reference, with a source). The evaluation reports pieces by language, format and tier, tone, message pull-through, outcomes, which pitched targets ran, open follow-ups, and what desks led on. Messages under 30% pull-through and desks that led on something other than the pitch shape the next cycle's angles.

## Reactive runs

For a decision during a running news event, or an inbound query, init with `--mode reactive` and run steps 1 to 5 in one pass, in hours. Research starts from reporters who covered the event in the last 72 hours, across print, online, broadcast and radio, in each language. A peer check is required (`tracker.py check` refuses a reactive run without one), and so is a named client voice for follow-up questions. Confirm every detail that affects customers (eligibility, dates, amounts) with the client before the first pitch. Each pitch is the next development in the reporter's own story, under 200 words. Inbound queries get response lines for the client's approval. If the client declines a request, tell the reporter plainly. The person still picks the angle and approves every pitch; in a reactive run that is one message, not a meeting.

## Rules that hold at every step

Every finding carries a link and a date. The skill works without Firecrawl, through the fallbacks in `references/tools.md`, but never lowers the evidence bar to do so. Nothing is guessed: a byline the page does not show is "to confirm", a date the page does not show is left empty, and a fact with no source is not used. Contacts never come from private sources, and people who speak from inside the story are reached only through the client, with consent recorded. No proactive pitch goes out during an open issue, and the issue protocol is held without adding to it. The skill drafts and the person sends.
