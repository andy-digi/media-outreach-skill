# Researching the situation and the targets

All research is dated to the run date and every finding carries a link. A finding with no source does not go in the tracker.

## Step 1. The situation brief

Start from what the user shared. Then search, in this order, and record each result in the tracker.

1. The company's own newsroom, press releases on wire services (PR Newswire, Business Wire, GlobeNewswire), and its official social accounts for the last 12 months. Record funding, launches, client names, volumes and leadership as facts with their source and date.
2. Coverage in the last 90 days, negative included. Search the company name with and without its product names, then with "hack", "breach", "lawsuit", "regulator", "fine", "outage", "layoffs" and "investigation". Read each piece in full before tagging its tone. A piece is negative if it reports harm, risk or criticism of the company, whatever its headline.
3. The regulator and policy context in the company's market (for Singapore, MAS, IMDA, PDPC; for Hong Kong, SFC and HKMA). Recent consultations, guidelines and speeches are often the best second fact for a pitch.
4. The company's positioning as it describes itself, and any difference between that and how the role, the brief or the user describes it. Record the difference as a client question.

5. A peer and competitor check. Name three to five peers and check what each has and has not announced on the same subject, with links. Record the result as a fact with `"kind": "peer_check"`, for example "Of three named peers checked on 3 March, none had announced similar cover". A gap a peer cannot claim is often the sharpest news point, and no pitch may say first, only or ahead of peers without this fact.
6. Public moments ahead. Budgets, consultations and their closing dates, national strategies, parliamentary sittings, awareness days and months, industry conferences, and results seasons in the next four months. Record each as a hook with its date, why it matters to the story and its source. An ask tied to a public decision travels further than an ask on its own.
7. Key messages. Three or four, each proved by facts in the tracker (`proof`). They stay fixed across markets and desks; the emphasis changes by desk. They are what step 7 measures.
8. The spokesperson's standing. Search the named spokesperson's past interviews, quotes, bylines, talks and public posts from the last two years. Record the topics where they already have standing, so the pitch offers them on those topics. If no spokesperson is named, list the role the story needs (a senior voice who can answer follow-up questions on eligibility, numbers or method) as a client question.
9. Voices from inside the story. A finding becomes real for a reader when one person shows what it means. Ask the client, or search the client's own published case studies and testimonials, for customers, users, staff or beneficiaries who could speak. Record each as a voice with the story they can tell, the formats they would do (on camera, photographed, named, pseudonym), consent status and whether the client has vetted them. Never approach a person directly and never find people through private channels.

If any coverage reports an incident still under review, set `open_issue` true and draft a holding line from the company's or outlets' own words. Proactive pitches are then marked hold.

Tag any coverage likely to turn into a media query for the client with `"query_risk"` and one line on why. The brief lists these together so the client can prepare lines before the call comes.

## Step 2. Angles

Propose three angles, each resting on at least two facts from the tracker. For each, record the best-fit audience, the timing and the risk. One angle should carry the brand, one should give business or markets desks figures, and any angle touching an open issue is marked risk and left for leadership. An angle that recasts the subject for a different desk often works better than the obvious one. Data on a sensitive subject can become a work or lifestyle story, and a product story can become a story about the people who use it. Record which desk each angle is written for. Then stop and ask the user to pick two or three, unless the run is unattended, in which case pick the two lowest-risk angles and say so.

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
- Beat. Confirm it from at least two pieces in the last six months, or the reporter's author page on the outlet's site. Record the second piece in `other_pieces` if found.
- Language of publication.
- The angle it fits and why, in one sentence that names what the piece argued (`fit_reason`), and a fit score of 1 to 5.
- Audience reason and score of 1 to 5. Does this outlet reach the people the company needs to reach (institutional traders, retail investors, policymakers, developers)?
- Mode. Proactive for a feature or commentary pitch. Reactive for a reporter who covered an open issue; they receive the resolution statement first and never a feature pitch before it. Monitor for a source whose angle depends on a leadership decision.
- Contact source. Only "client media list", "media database", "published desk" or the outlet's official contact page. Never a personal email found elsewhere, never a guessed address pattern, never a private social account.

Desks, formats and tiers. Record each target's format (print, online, tv, radio, podcast, newsletter, video) and tier (tier1 for national and major regional titles, trade for an industry's own press, vertical for a sector's specialist titles, regional, community). Credibility with a specialist audience is won in its trade and vertical titles, one sector at a time, so a story for specialists needs those titles on the list, not only tier one. A story for the general public in Singapore needs broadcast and radio desks and the Chinese-language desks (Lianhe Zaobao, Shin Min, 8world, Channel 8, Channel U, Chinese radio) alongside English print. Chinese-language desks will often run a report or paper as a story of its own, where English desks use it inside a wider piece, so pitch them separately.

What to offer. Record what each target is offered (interview, exclusive, data, voice, review_unit, event_access, byline, briefing, statement). An exclusive goes to one outlet per angle. Tier one titles in the same category get an equal first look at the same time, never one before another without an exclusive agreed. A broadcast desk needs a spokesperson on camera, a person from the story and a location. A print feature needs people with their own photographs. A reviewer needs the product before the event.

Pre-briefing. For a launch or a paper, list two or three reporters to meet before the announcement, so they arrive on the day with the story formed, and sound out specialist correspondents while a paper is still being written so it carries the finding they need.

Reporters move. If the latest piece found is older than six months, look for a newer byline at the same outlet or elsewhere before keeping the target. Recency is scored automatically.

## Outlets to search by market

These are starting points. Search for the reporter, not the outlet.

Singapore, English. The Business Times, The Straits Times, CNA, The Edge Singapore, Tech in Asia, DealStreetAsia, e27, Fintech News Singapore, TNGlobal, Business Insider (Asia).
Singapore and region, Chinese. Lianhe Zaobao, Zaobao finance desk, and for Greater China audiences, Caixin, Wall Street CN (华尔街见闻), PANews and Odaily for crypto.
Regional and global finance. Bloomberg, Reuters, Financial Times, Nikkei Asia, South China Morning Post.
Crypto and digital assets. CoinDesk, The Block, Blockworks, Blockhead, DL News, Decrypt, Forkast.
AI and technology. Tech in Asia, Rest of World, The Information, and the technology desks of the outlets above.

## Creators and industry voices

Search podcasts and channels by topic and market, then read the show's own description and two recent episode titles. Record the host if named on the page, the audience the show describes, the recency of the last episode, and why the company's angle suits it. Prefer professional audiences for regulated products, and read `references/compliance.md` before adding any creator. Industry voices (founders, analysts, academics) are recorded as type "voice" and offered as joint commentary, not pitched as media.

## Client questions

Every gap becomes a question for the client in the tracker. These include unconfirmed mechanisms, launch dates, the spokesperson, positioning differences, the status of any open issue, a spokesperson's Chinese name, and compliance on creator activity.

## Reactive runs

For a decision made during a running news event, or an inbound media query, research runs in hours. Find the reporters who have covered the event in the last 72 hours across print, online, broadcast and radio in each language, read their pieces, run the peer check, and confirm who at the client answers follow-up questions. Every pitch is written as the next development in the reporter's own story. Accuracy on any detail that affects customers (eligibility, dates, amounts) is checked with the client before the first pitch, because a wrong line reaches customers within hours.

## Events and restricted access

For an event, a site visit or a roundtable, confirm the date with the speakers and the venue, and any security or accreditation rules, before the first invitation. Build invitations around who each guest will meet. Prepare a briefing book for each specialist speaker. After the event, record each attendee's interest and the follow-up planned, and send the client a recap the next day.
