# Researching the situation and the targets

All research is dated to the run date and every finding carries a link. A finding with no source does not go in the tracker.

## Step 1. The situation brief

Start from what the user shared. Then search, in this order, and record each result in the tracker.

1. The company's own newsroom, press releases on wire services (PR Newswire, Business Wire, GlobeNewswire), and its official social accounts for the last 12 months. Record funding, launches, client names, volumes and leadership as facts with their source and date.
2. Coverage in the last 90 days, negative included. Search the company name with and without its product names, then with "hack", "breach", "lawsuit", "regulator", "fine", "outage", "layoffs" and "investigation". Read each piece in full before tagging its tone. A piece is negative if it reports harm, risk or criticism of the company, whatever its headline.
3. The regulator and policy context in the company's market (for Singapore, MAS, IMDA, PDPC; for Hong Kong, SFC and HKMA). Recent consultations, guidelines and speeches are often the best second fact for a pitch.
4. The company's positioning as it describes itself, and any difference between that and how the role, the brief or the user describes it. Record the difference as a client question.

If any coverage reports an incident still under review, set `open_issue` true and draft a holding line from the company's or outlets' own words. Proactive pitches are then marked hold.

## Step 2. Angles

Propose three angles, each resting on at least two facts from the tracker. For each, record the best-fit audience, the timing and the risk. One angle should carry the brand, one should give business or markets desks figures, and any angle touching an open issue is marked risk and left for leadership. Then stop and ask the user to pick two or three, unless the run is unattended, in which case pick the two lowest-risk angles and say so.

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
