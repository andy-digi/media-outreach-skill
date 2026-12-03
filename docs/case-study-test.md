# Test run against past case studies

Thirteen past campaigns were walked through the skill as it stood on 3 December 2026. For each, the question was whether the skill would have found or produced what made the campaign work. Clients are described by type only.

| # | Case, by type | What made it work | Would the skill have done it? | Change made |
|---|---|---|---|---|
| 1 | Device maker launching from its home market into APAC and EMEA | Key messages fixed globally, emphasis set per market, and message pull-through measured each quarter | No. The skill drafted pitches but never set key messages or measured whether coverage carried them | Key messages in the tracker, and `evaluate.py` for pull-through |
| 2 | Enterprise technology firm with silent regional leaders | Each spokesperson's topics came from an audit of where they already had standing | No. The spokesperson was a placeholder | Spokesperson standing check in research |
| 3 | Fintech with a sensitive survey | Recast the data for a different desk, and found real users inside the data, vetted by the client, for broadcast and print | Partly. It found angles but had no way to find or protect real people, and no format per outlet | Voices section with consent, and format per target |
| 4 | App platform judged by a general news story | Credibility won in sector trade titles, one sector at a time, with exclusives kept for the top title in each | No. Targets had no tier or sector, and no exclusive logic | Tier and offer per target, one exclusive per angle enforced |
| 5 | Premium device entering a market led by two rivals | A competitor review found a claim neither rival could make, and reviewers tested it themselves | No. There was no competitor check | Peer and competitor check, required before any "first" or "only" claim |
| 6 | Phone launch moved online | Product reached reviewers first, tier one titles got an equal first look, the event was the moment it opened | No. Offers were not tracked | Offer types (review unit, event access) and equal-access note |
| 7 | University lead generation in four languages | One message, localised at the point of response, checked by native speakers | Yes for Chinese. Other languages were not handled | Language handling widened, native check required for any non-English draft |
| 8 | Security congress on a restricted site | Access plan confirmed before invitations, briefing books for specialists, a two-hour broadcast turnaround | No. There was no event or reactive tempo | Reactive mode, and an event note in the research steps |
| 9 | New arts non profit with no media history | Journalists met before the announcement, and desks led on the concrete number whatever the release led on | Partly. Pitches led on the frame and there was no pre-briefing step | Write for the headline the desk will use, pre-briefing step, post-event recap |
| 10 | Health charity's advocacy paper | Survivors' own words with privacy protected, asks tied to public decision moments, Chinese desks ran the paper while English desks used it in wider stories | No. There were no voices, no public calendar, and no language-desk difference | Voices with consent, a public moments calendar, and desk behaviour by language |
| 11 | Insurer's fortnightly news brief | Each item tied to a team's work, and items likely to become media queries flagged | Partly. The brief listed coverage without flags | Brief flags likely queries and lists public moments ahead |
| 12 | Insurer's reactive cover during a conflict | Pitch built on each reporter's own coverage, a peer check gave the news point, a senior voice for follow-ups, done in three days across print, TV and radio in two languages | Partly. Reporter-led pitches were there, but no reactive tempo, no peer check, no broadcast or radio desks | Reactive mode, peer check, formats |
| 13 | Insurer's complaint and leadership change | Plain facts early, one contact and one line, proactive work paused, every activity checked against the protocol | Partly. Open issues held pitches but there was no protocol or pause list | Issue protocol in compliance, and a pause list in the tracker |

## What the skill now does differently

It runs in two modes. A planned cycle works as before. A reactive run, for a decision made during a running news event or an inbound query, compresses steps 1 to 5 into hours, starts from the reporters already covering the event, and requires a peer check and a named voice for follow-up questions.

It checks peers and competitors before any claim of being first or only, and the copy check refuses those words without a recorded peer check.

It records people who can speak from inside the story, and will not let a voice into a pitch until consent, client vetting and any pseudonym are recorded.

It records each target's format, tier and what is offered (interview, exclusive, data, a voice, a review unit, event access, a byline), and refuses two exclusives on the same angle.

It keeps key messages and, after coverage runs, measures how much of it carried each message, by language and format.

It lists public moments ahead (budgets, consultations, awareness days, industry events) so asks can be tied to a public decision.

## Second pass, after the skill was widened to every type of outreach

The same thirteen campaigns were run again on 3 December 2026, each classified by type and traced through the current steps, pitch variants and checks. Clients are described by type only.

| # | Case, by type | Outreach type | Still missing after the first pass | Change made |
|---|---|---|---|---|
| 1 | Device maker launching across APAC and EMEA | launch, corporate | One market only. No way to hold targets in several markets with emphasis set per market | Targets carry their own market, scoring reads each target's market, messages carry per-market emphasis |
| 2 | Enterprise firm with eleven spokespeople | spokesperson | One spokesperson at a time. No way to give each person topics that do not overlap, and no byline workflow for trade titles | Standing recorded per person with a topic owner check, and a byline and op-ed variant |
| 3 | Fintech survey turned into a broadcast and print story | data, human | A broadcast slot slipped three months and was kept alive by follow-up. A survey definition was queried by the reporter. Neither had a place in the skill | Follow-up log with due dates, and media query handling with a briefing |
| 4 | App platform rebuilt in sector titles | spokesperson, corporate | Twenty-five thought leadership pieces came from bylines and panels, which had no variant | Byline and op-ed variant |
| 5 | Premium device launch | launch | Covered after the first pass | None |
| 6 | Phone launch moved online | launch, event | Journalists' own social posts counted in the results, but results had no field for them | Results record social amplification |
| 7 | Four-language lead generation | (paid, outside media outreach) | Languages beyond English and Chinese had no native-check rule tied to the tracker | Any non-English pitch needs a native check recorded before approval |
| 8 | Security congress | event | Briefing books for specialist speakers and a two-hour broadcast turnaround had no output | Briefing book script, query handling with deadlines |
| 9 | New arts non profit | corporate, human, event | An interview ran from a briefing book and a factual error was caught at the fact check | Briefing book, and a fact check log before publication |
| 10 | Health charity advocacy | human, data, spokesperson | A first-person column by a survivor, with publication moved to fit an embargo, had no variant | First-person column variant, with consent and the author's sign-off |
| 11 | Insurer's news brief | (insight, feeds angles) | Prepared lines for likely news events were the stated next step | Scenario prep, with prepared lines recorded as hooks |
| 12 | Insurer's reactive cover | reactive | A peer check and a spokesperson line prepared in advance were the stated next step | Scenario prep |
| 13 | Insurer's complaint and leadership change | issue | A media query briefing (what was said, what the policy covers, what can be confirmed) had no output | Media query briefing from the briefing script |

Results across the cases were reported as outputs, outtakes and outcomes. The skill measured the first two; it now records outcomes (a client decision, follow-on work, a policy reference) beside them.

## Live test run, December 2026

The skill was run end to end on a live company with an open security incident, a spokesperson angle on AI agents in trading, and corporate news waiting on the incident's close. It ran in a work folder outside the repo, so no client material is stored here. What the run showed, and what changed.

The risk scan missed the most damaging piece because its date was a month without a day. `brief.py` now treats a month-only date as inside the window when the month overlaps it, and lists negative coverage that has no usable date in the risk scan. With an open issue the brief no longer says nothing changes the timing; it says the issue sets it.

A milestone with no date yet (services restored, in this case) was dropped from the brief. It now appears under moments waiting on the client, with its prepared line.

Two of four article scrapes were redirected to unrelated stories on paywalled sites. The existing redirect guard blanked them correctly, and the bylines came from search snippets, recorded as to confirm.

One target's piece was a syndicated copy and another outlet's Chinese edition was machine translated from English. `extract_meta.py` now returns `syndicated_from` and `machine_translated`, and the research reference says to pitch the original desk and not to count a translated edition as a desk that writes in that language. It also reads the `og:article:author` key, which one publisher uses.

No reporter writing originally in Chinese on the topic was found. `build_pack.py` now states in the plan when a pitch language has no target, so the gap goes to the client instead of a pitch being drafted for no one.

The Oxford comma check flagged a comma that opened a relative clause. It now skips commas followed by which, who, where, when and similar words.

Section 11 of `tests/run_cases.sh` covers each change with anonymised fixtures.

## The case for each target, December 2026

Review of the live run found "why it fits the reporter" too thin: one sentence resting on one piece. Each proactive target now carries a `fit_case` in five parts (beat shown by two pieces from the last six months or an author page, the reporter's interest read across their coverage, the live news cycle and the question it leaves open, the gap the pitch fills, and anything else that bears on it). `tracker.py check` fails a proactive target without it, `score.py` holds its fit at 3 until it is complete, a news peg older than 60 days is flagged, and prior coverage of the company by the same reporter is added automatically. The case is printed in the plan, the spreadsheet, under each pitch and in the briefing book, and the pitch guidance now draws the opening from it. On the live run, two of three targets reached a full case after a second round of searches; the third stayed capped because only one piece in the window could be found, which is the intended result.
