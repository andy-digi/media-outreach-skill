# Researching the situation and the targets

All research is dated to the run date and every finding carries a link. A finding with no source does not go in the tracker.

## Step 1. The situation brief

Start from what the user shared and settle the type of outreach, because it decides what the research has to find. A cycle can be more than one type.

| Type | Use for | What the research must find |
|---|---|---|
| spokesperson | Commentary, thought leadership, an expert placed on a story angle | The news agenda on the topic now, who is writing it, the spokesperson's standing, and what they can say that no one quoted so far has said |
| human | People features, customer, staff, patient or beneficiary stories | People inside the story who can speak, with consent, the evidence behind their experience, and the feature, lifestyle and broadcast desks that run people stories |
| corporate | Results, milestones, funding, partnerships, appointments, sustainability or community work | The numbers and what they compare with, peer announcements, business and trade desks, and the timing (results season, embargo) |
| launch | A product, service or programme launch, reviews | Competitor claims and the gap, reviewers and trade titles, and how the product reaches journalists before the launch |
| data | A survey, report, index or research paper | The finding that overturns an assumption, the desk it belongs to (often not the obvious one), people inside the data, and correspondents to sound out before release |
| event | A launch event, briefing, roundtable, site visit, conference | Access and accreditation rules, who each guest will meet, speakers to prepare, and the news the event can carry |
| reactive | A decision during a running news event, or an inbound query | Reporters who covered the event in the last 72 hours, the peer check, and who answers follow-ups |
| issue | A complaint, incident, regulatory matter or leadership change | The facts that can be shared, the holding line, the issue protocol, and who has already reported |

Then search, in this order, and record each result in the tracker. Steps 1 to 4 run for every type; 5 to 9 run as the type needs.

1. The company's own newsroom, press releases on wire services (PR Newswire, Business Wire, GlobeNewswire), and its official social accounts for the last 12 months. Record launches, results, funding, partnerships, appointments, programmes, client names and leadership as facts with their source and date.
2. Coverage of the company and of the topic in the last 90 days. Search the company name with and without its product names, then the topic of the story without the company name, to find who is writing on it now and what they argued. Read each piece in full and tag its tone (positive, neutral or negative). Most cycles are about what the company wants to say, so this is where angles and targets come from.
3. A short risk scan before anything is pitched, for every type. Search the company name with "complaint", "lawsuit", "regulator", "fine", "breach", "outage", "layoffs" and "investigation" over the last 12 months. A piece is negative if it reports harm, risk or criticism of the company, whatever its headline. Most scans find nothing; when one finds a live matter, it changes the timing and the holding line, so it is never skipped.
4. The context the story sits in. Regulator and policy moves (for Singapore, MAS, IMDA, PDPC, MOH, MOM; for Hong Kong, SFC and HKMA), industry data, and what the company's market is debating. These are often the best second fact for a pitch. Record any difference between how the company describes itself and how the brief describes it as a client question.
5. A peer and competitor check. Name three to five peers and check what each has and has not announced on the same subject, with links. Record the result as a fact with `"kind": "peer_check"`, for example "Of three named peers checked on 3 March, none had announced a similar programme". A gap a peer cannot claim is often the sharpest news point, and no pitch may say first, only or ahead of peers without this fact. Required for corporate, launch and reactive work.
6. Public moments ahead. Budgets, consultations and their closing dates, national strategies, parliamentary sittings, awareness days and months, industry conferences, and results seasons in the next four months. Record each as a hook with its date, why it matters to the story and its source. An ask tied to a public moment travels further than an ask on its own.
7. Key messages. Three or four, each proved by facts in the tracker (`proof`). They stay fixed across markets and desks; the emphasis changes by desk. They are what step 7 measures.
8. The spokesperson's standing. Search the named spokesperson's past interviews, quotes, bylines, talks and public posts from the last two years. Record the topics where they already have standing and the views they have already put on record, so the pitch offers them on those topics and with a point of view no one quoted so far has made. If no spokesperson is named, list the role the story needs as a client question. Required for spokesperson work.
For several spokespeople, record standing per person (`"person"` and `"topics"` on each standing fact) and give each topic one owner, so their voices do not overlap; `tracker.py check` flags a topic claimed by two people. A programme that runs for months pairs a senior leader for the company's point of view with a specialist for the technical detail, and starts with whoever already speaks publicly.

9. Voices from inside the story. A finding becomes real for a reader when one person shows what it means. Ask the client, or search the client's own published case studies and testimonials, for customers, users, staff or beneficiaries who could speak. Record each as a voice with the story they can tell, the formats they would do (on camera, photographed, named, pseudonym), consent status and whether the client has vetted them. Never approach a person directly and never find people through private channels. Required for human work, and worth looking for in every type.

Several markets. Where the cycle spans markets, record each target's `market` and research each market's desks and languages separately. The key messages stay fixed; record the emphasis each market should lead with on the message (`emphasis` by market), so the strongest claim in one market does not have to lead in another. A message that one market's journalists find weak is reported back before the campaign is fixed, not after.

Scenarios to prepare. From the coverage, the public moments and the client's sector, list two or three news events likely in the next few months that the client would want to respond to (a disruption, a policy change, a peer's announcement). Record each as a hook with `"kind": "scenario"`, the peer check to run when it happens, and a `prepared_line` agreed with the client, so a reactive run starts from a ready template.

If the risk scan or any coverage shows an incident still under review, set `open_issue` true and draft a holding line from the company's or outlets' own words. Proactive pitches are then marked hold until the client lifts it.

Tag any coverage likely to turn into a media query for the client with `"query_risk"` and one line on why. The brief lists these together so the client can prepare lines before the call comes.

## Step 2. Angles

Propose three angles, each resting on at least two facts from the tracker. For each, record the best-fit audience, the timing and the risk. Spread them where the facts allow, for example one that carries the brand or the spokesperson's view, one that gives business desks figures, and one led by a person. Any angle touching an open issue is marked risk and left for leadership. An angle that recasts the subject for a different desk often works better than the obvious one. Data on a sensitive subject can become a work or lifestyle story, and a product story can become a story about the people who use it. Record which desk each angle is written for. Then stop and ask the user to pick two or three, unless the run is unattended, in which case pick the two lowest-risk angles and say so.

## Step 3. Finding journalists in detail

For each picked angle, find five to ten journalists, then cut to the strongest five to eight overall.

Search patterns that work.
- `site:OUTLET-DOMAIN TOPIC` for each outlet on the list below, with a recent time filter (past six months).
- The topic plus "reporter", "correspondent" or "columnist" and the market name.
- The regulator's latest paper or speech, then who covered it. Reporters who covered the regulator are the best fit for a policy-linked angle.
- The company's own past coverage. A reporter who has interviewed the company before is a warm contact and is recorded as such.
- Competitors' recent coverage, to find who covers the category.

For every candidate, read the article page into `WORKDIR/pages/` by the first route in `references/tools.md` that works, and run `scripts/extract_meta.py` on it. Record from the page.
- Name as printed in the byline, outlet, and the article's title, date and link.
- Whether the byline was confirmed on the page (`byline_confirmed`). A redirected, paywalled or bylineless page is recorded as "byline to confirm", never guessed.
- Whether the piece is a copy. `syndicated_from` names the first publisher of a syndicated piece; the reporter works for that desk, so record the outlet as the original one and pitch there. `machine_translated` marks a machine-translated edition (a Chinese edition of an English wire, for example); its byline belongs to the original reporter, so it is no evidence that a desk covers the topic in that language. Find a reporter who writes in the language before counting the outlet as a target for it.
- Beat. Confirm it from at least two pieces in the last six months, or the reporter's author page on the outlet's site. Record the second piece in `other_pieces` if found, and both in `fit_case.beat`.
- Language of publication.
- The angle it fits, a fit score of 1 to 5, and the case for it (`fit_case`), summed up in one sentence (`fit_reason`). The case is set out below. A proactive target without the full case fails `tracker.py check`, and `score.py` holds its fit at 3 or below.
- Audience reason and score of 1 to 5. Does this outlet reach the people the company needs to reach (institutional traders, retail investors, policymakers, developers)?
- Mode. Proactive for a feature or commentary pitch. Reactive for a reporter who covered an open issue; they receive the resolution statement first and never a feature pitch before it. Monitor for a source whose angle depends on a leadership decision.
- Contact source. Only "client media list", "media database", "published desk" or the outlet's official contact page. Never a personal email found elsewhere, never a guessed address pattern, never a private social account.

## The case for each target

"Why this reporter" is the part of a pitch plan a client and a reporter both test, so it rests on evidence, in five parts, recorded as `fit_case` on the target.

Beat (`beat`). What the reporter covers, stated from the pieces read, with at least two pieces from the last six months (title, link, date) or their author page. One piece shows a story they wrote, two show a beat.

Interest (`interest`). What their coverage keeps returning to, read across those pieces. The question they keep asking, the stance they take, whose view they keep quoting, the kind of example they reach for. "Writes about MAS" is a beat; "keeps asking who is liable when an AI agent acts outside its mandate, and quotes banks more than users" is an interest. Read the pieces, not the headlines, and quote no more than a short phrase.

News cycle (`news_cycle`). The story that makes this pitch timely now, with its date and source (a link, or a coverage or hook id in the tracker), and the question it leaves open that the angle answers (`next_question`). Look in three places. What this reporter filed in the last two weeks; what their desk and its competitors are running on the topic; and scheduled moments ahead (a consultation closing, an event, results, a ruling). A news peg older than 60 days fails the check. A feature with no peg is marked `evergreen` with the reason it still lands now (a season, an anniversary, a trend the reporter has written about twice).

Gap (`gap`). What their coverage has not yet had that the pitch supplies, and why the client is the one to supply it. The operating view after a run of regulator quotes, local data where they have used global figures, a person affected where they have quoted only institutions, a Chinese-language voice for a desk that has had only English sources.

Also (`other`). Anything else that bears on the pitch. The section and format they file for and its length, their publishing rhythm or deadline, events they cover in person, past contact through the client's media list, a move to a new outlet, and what they will ask first. `fit_case.py` adds one line itself when the reporter has covered the company before, with the tone, from the tracker's coverage; a negative piece means the pitch opens by acknowledging it and the briefing prepares the answer.

The fit score follows from the case. 5 needs a beat shown by two pieces, an interest the angle speaks to directly, a live news peg, and a gap only the client can fill. 4 when one of those is partial. 3 or below when the angle only sits near the beat. The pitch's first lines draw on the news cycle and the interest, as `references/pitch-writing.md` sets out.

Example of a complete case, as recorded.

```json
"fit_case": {
  "beat": {"summary": "Central bank rules on payments and AI in finance",
           "pieces": [{"title": "...", "url": "...", "date": "2026-11-19"}, {"title": "...", "url": "...", "date": "2026-10-02"}]},
  "interest": "Keeps returning to who answers for an automated decision; quotes regulators and banks, rarely the firms running the tools",
  "news_cycle": {"story": "Regulator proposes identity checks for AI agents", "date": "2026-11-19", "source": "C3",
                 "next_question": "What happens before an agent reaches a bank, on accounts users link themselves"},
  "gap": "No operator who has run agents through an incident has been quoted in their coverage",
  "other": ["Files for the print business section, around 800 words", "Consultation closes [date], a natural follow-up"]
}
```

Desks, formats and tiers. Record each target's format (print, online, tv, radio, podcast, newsletter, video) and tier (tier1 for national and major regional titles, trade for an industry's own press, vertical for a sector's specialist titles, regional, community). Credibility with a specialist audience is won in its trade and vertical titles, one sector at a time, so a story for specialists needs those titles on the list, not only tier one. A story for the general public in Singapore needs broadcast and radio desks and the Chinese-language desks (Lianhe Zaobao, Shin Min, 8world, Channel 8, Channel U, Chinese radio) alongside English print. Chinese-language desks will often run a report or paper as a story of its own, where English desks use it inside a wider piece, so pitch them separately.

What to offer. Record what each target is offered (interview, exclusive, data, voice, review_unit, event_access, byline, briefing, statement). An exclusive goes to one outlet per angle. Tier one titles in the same category get an equal first look at the same time, never one before another without an exclusive agreed. A broadcast desk needs a spokesperson on camera, a person from the story and a location. A print feature needs people with their own photographs. A reviewer needs the product before the event.

Pre-briefing. For a launch or a paper, list two or three reporters to meet before the announcement, so they arrive on the day with the story formed, and sound out specialist correspondents while a paper is still being written so it carries the finding they need.

Reporters move. If the latest piece found is older than six months, look for a newer byline at the same outlet or elsewhere before keeping the target. Recency is scored automatically.

## Outlets to search, by desk

These are starting points for Singapore and the region. Search for the reporter and the desk, not the outlet, and check the outlet's current desks before relying on this list.

News, English. The Straits Times, CNA, TODAY, Mothership, The Independent Singapore.
News, other languages. Lianhe Zaobao, Shin Min Daily News and 8world (Chinese), Berita Harian (Malay), Tamil Murasu (Tamil).
Broadcast and radio. Mediacorp Channel 5, Channel 8, Channel U, CNA, Suria and Vasantham; CNA938, Money FM 89.3, ONE FM 91.3, Kiss92, Capital 958 and Love 972.
Business and markets. The Business Times, The Edge Singapore, Bloomberg, Reuters, Financial Times, Nikkei Asia, South China Morning Post, DealStreetAsia.
Features, lifestyle and people stories. The Straits Times Life and Sunday features, CNA Lifestyle and CNA Insider, The Peak, Her World, Female, Men's Folio, The Smart Local, Honeycombers.
Health, education and social issues. The Straits Times health and education desks, CNA TODAY, Mothership, and the community and family desks of the Chinese and Malay titles.
Technology and startups. Tech in Asia, e27, TNGlobal, DealStreetAsia, Rest of World, and the technology desks of the outlets above.
Opinion and commentary. The Straits Times Opinion, CNA Commentary, The Business Times Opinion, Lianhe Zaobao 言论, and regional op-ed pages for spokesperson work.
Trade and vertical titles. Find these per sector by searching the sector and "magazine", "news" or "journal", for example insurance, banking and fintech, retail, property, logistics, healthcare, HR, marketing, and digital assets.

## Creators and industry voices

Search podcasts and channels by topic and market, then read the show's own description and two recent episode titles. Record the host if named on the page, the audience the show describes, the recency of the last episode, and why the company's angle suits it. Prefer professional audiences for regulated products, and read `references/compliance.md` before adding any creator. Industry voices (founders, analysts, academics) are recorded as type "voice" and offered as joint commentary, not pitched as media.

## Client questions

Every gap becomes a question for the client in the tracker. These include unconfirmed mechanisms, launch dates, the spokesperson, positioning differences, the status of any open issue, a spokesperson's Chinese name, and compliance on creator activity.

## Reactive runs

For a decision made during a running news event, or an inbound media query, research runs in hours. Find the reporters who have covered the event in the last 72 hours across print, online, broadcast and radio in each language, read their pieces, run the peer check, and confirm who at the client answers follow-up questions. Every pitch is written as the next development in the reporter's own story. Accuracy on any detail that affects customers (eligibility, dates, amounts) is checked with the client before the first pitch, because a wrong line reaches customers within hours.

## Events and restricted access

For an event, a site visit or a roundtable, confirm the date with the speakers and the venue, and any security or accreditation rules, before the first invitation. Build invitations around who each guest will meet. Prepare a briefing book for each specialist speaker. After the event, record each attendee's interest and the follow-up planned, and send the client a recap the next day.
