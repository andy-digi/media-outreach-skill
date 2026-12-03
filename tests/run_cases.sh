#!/usr/bin/env bash
# Tests the parts added from the case-study review, on an anonymised reactive fixture.
# Run from the repo root. Each block says what it expects.
set -u
S=skill/media-outreach/scripts
F=tests/fixtures/reactive_insurer.json
W=$(mktemp -d)/reactive
py() { python3 -c "import json,sys;d=json.load(open('$F'));json.dump(d$1,sys.stdout,ensure_ascii=False)"; }
python3 $S/tracker.py init $W --company "Example Insurer" --situation "Extended travel cover during a running news event" --languages en,zh --market SG --run-date 2026-03-09 --mode reactive >/dev/null
py "['facts'][:1]" > $W/_f0.json; python3 $S/tracker.py add $W facts --file $W/_f0.json >/dev/null
echo "== 1. reactive run without a peer check (expect a refusal)"
python3 $S/tracker.py check $W | grep -i "peer check"
py "['facts']" > $W/_f.json; python3 $S/tracker.py add $W facts --file $W/_f.json >/dev/null
for sec in coverage angles messages voices hooks targets pitches results; do py "['$sec']" > $W/_$sec.json; python3 $S/tracker.py add $W $sec --file $W/_$sec.json >/dev/null; done
python3 $S/tracker.py pick $W A1 >/dev/null
echo "== 2. two exclusives on one angle, and a voice without consent (expect both refused)"
python3 $S/tracker.py check $W | grep -E "exclusive|voice"
echo "== 3. fix both and check again (expect a pass)"
python3 - "$W" <<'PY'
import json, sys, os
p = os.path.join(sys.argv[1], "outreach.json"); d = json.load(open(p))
for t in d["targets"]:
    if t["id"] == "T4": t["offer"] = ["interview"]
for v in d["voices"]:
    v["consent"], v["client_vetted"] = "yes", True
json.dump(d, open(p, "w"), ensure_ascii=False)
PY
python3 $S/tracker.py check $W
echo "== 4. copy check (expect P2 refused for first, leading and best; P1 only placeholders)"
python3 $S/lint_copy.py --workdir $W
echo "== 5. brief shows peer check, likely query and public moment"
python3 $S/brief.py $W | sed -n '/## Peer check/,/## Facts/p;/## Likely/,/## Key/p;/## Public moments/,$p'
echo "== 6. score, pack and evaluation"
python3 $S/score.py $W
python3 $S/build_pack.py $W
python3 $S/evaluate.py $W

echo "== 7. byline reading (expect: two confirmed from metadata, one from page text, redirect and bylineless pages blank)"
python3 $S/extract_meta.py tests/fixtures/pages/* | python3 -c "import json,sys;[print(r['file'].split('/')[-1],'|',r['author'] or '(blank)','|',r['date'] or '(blank)','|','confirmed' if r['byline_confirmed'] else 'to confirm') for r in json.load(sys.stdin)]"
echo "== 8. browser route (expect: snippet confirmed, redirect blank)"
python3 $S/fetch_page.py --from-browser tests/fixtures/browser/snippet-output.json --requested https://example-news.sg/2025/05/08/ceo-qa --outdir $W/pages >/dev/null
python3 $S/fetch_page.py --from-browser tests/fixtures/browser/redirected.json --requested https://example-news.sg/the-story-asked-for --outdir $W/pages >/dev/null
python3 $S/extract_meta.py $W/pages/*.json | python3 -c "import json,sys;[print(r['url'][-30:],'|',r['author'] or '(blank)','|','confirmed' if r['byline_confirmed'] else 'to confirm') for r in json.load(sys.stdin)]"
echo "== 9. planned spokesperson and human story cycle (expect a pass, a balanced brief and a clean risk scan)"
F2=tests/fixtures/planned_spokesperson_human.json
W2=$(mktemp -d)/planned
python3 $S/tracker.py init $W2 --company "Example Foundation" --situation "Place the Head of Programmes on return to work, with a participant's story" --market SG --run-date 2026-12-03 --type spokesperson,human >/dev/null
for sec in facts coverage angles messages voices hooks targets pitches; do python3 -c "import json,sys;json.dump(json.load(open('$F2'))['$sec'],sys.stdout,ensure_ascii=False)" > $W2/_$sec.json; python3 $S/tracker.py add $W2 $sec --file $W2/_$sec.json >/dev/null; done
python3 $S/tracker.py check $W2
python3 $S/brief.py $W2 | sed -n '3,9p;/## Risk scan/,/^$/p' | sed '/^$/d' | head -12
python3 $S/lint_copy.py --workdir $W2
echo "== 10. refinements from the second case-study pass, on the planned cycle"
python3 $S/tracker.py add $W2 facts --json '{"text":"The Head of Research has spoken on hiring data in 2026.","source":"https://example-news.sg/2026/06/02/hiring","date":"2026-06-02","kind":"standing","person":"Head of Research","topics":["Return to work"]}' >/dev/null
python3 -c "
import json,sys; p='$W2/outreach.json'; d=json.load(open(p))
for f in d['facts']:
    if f.get('kind')=='standing' and 'person' not in f: f['person']='Head of Programmes'; f['topics']=['Return to work']
json.dump(d,open(p,'w'),ensure_ascii=False)"
python3 $S/tracker.py add $W2 hooks --json '{"name":"A large employer announces layoffs","date":"2027-02-01","relevance":"Reporters will ask how returning staff are protected","source":"scenario","kind":"scenario"}' >/dev/null
python3 $S/tracker.py add $W2 targets --json '{"type":"journalist","name":"Example Reporter E","outlet":"Example Harian","beat":"Workplace","language":"id","market":"ID","format":"online","tier":"regional","offer":["interview"],"recent_piece":{"title":"Kembali bekerja setelah sakit","url":"https://example-harian.id/2026/11/20/kembali-bekerja","date":"2026-11-20"},"byline_confirmed":true,"angle":"A1","mode":"proactive","fit":4,"fit_reason":"Wrote on returning to work","audience":3,"audience_reason":"Indonesian workplace readers","contact_source":"published desk"}' >/dev/null
python3 $S/tracker.py add $W2 pitches --json '{"target_id":"T2","language":"id","subject":"Bulan pertama kembali bekerja","body":"Yth. [nama],\n\nIsi pitch.\n\nSam","status":"sent"}' >/dev/null
python3 $S/tracker.py add $W2 queries --json '{"outlet":"The Straits Times","reporter":"Example Reporter D","asked":"How many participants stayed in their jobs after six months?","deadline":"2026-12-04T17:00","status":"approved","can_confirm":["120 people supported since January"],"cannot_share":["Individual outcomes, to protect participants"],"response":"Example Foundation has supported 120 people since January. It does not publish individual outcomes."}' >/dev/null
echo "-- expect four refusals: shared topic, scenario with no line, Indonesian pitch with no native check, approved query with no approver"
python3 $S/tracker.py check $W2 | grep -E "claimed by|scenario|native_checked|approver"
python3 -c "
import json; p='$W2/outreach.json'; d=json.load(open(p))
for f in d['facts']:
    if f.get('person')=='Head of Research': f['topics']=['Hiring data']
for h in d['hooks']:
    if h.get('kind')=='scenario': h['prepared_line']='[Line agreed with the client on protecting returning staff]'
for p_ in d['pitches']:
    if p_['language']=='id': p_['native_checked']=True
for q in d['queries']: q['approver']='Head of Communications'
for t in d['targets']:
    if t['id']=='T1':
        t['interview']={'date':'2026-12-10 15:00','format':'print interview','spokesperson':'Head of Programmes','location':'Example Foundation office'}
        t['likely_questions']=[{'q':'How many people stay in work after a year?','answer':'[Not published. Offer the 120 supported and the first-month finding.]','fact_ids':['F1','F2']}]
        t['reporter_notes']='Her piece argues employers want to help but lack a playbook.'
d['languages']=['en','id']
d['outcomes']=[{'date':'2027-01-20','what':'The programme was cited in a consultation response','source':'https://www.example.gov.sg/consultation/response'}]
d['results']=[{'target_id':'T1','outlet':'The Straits Times','url':'https://www.straitstimes.com/example/first-month','date':'2026-12-15','language':'en','format':'print','tier':'tier1','tone':'positive','messages_carried':['M1'],'amplified_by':'reporter on LinkedIn'}]
json.dump(d,open(p,'w'),ensure_ascii=False)"
echo "-- after fixes, expect a pass"
python3 $S/tracker.py check $W2
python3 $S/score.py $W2 | tail -2
python3 $S/tracker.py follow $W2 P1 --note "Reporter asked for the participant's photograph" --next 2026-12-05 >/dev/null
echo "-- due by 5 December (expect the query deadline and the follow-up)"
python3 $S/tracker.py due $W2 --date 2026-12-05
python3 $S/briefing.py $W2 --target T1
python3 $S/briefing.py $W2 --query Q1
python3 $S/evaluate.py $W2 | sed -n '/## Outcomes/,/## For/p' | sed '/^$/d'
echo "WORKDIR=$W"

echo "== 11. refinements from a live test run"
echo "-- month-only coverage dates count inside the window, and an open issue sets the timing"
W11=$(mktemp -d)/live
python3 $S/tracker.py init $W11 --company "Test Co" --situation "Test" --type issue --run-date 2026-12-03 >/dev/null
python3 $S/tracker.py add $W11 coverage --json '{"title":"Platform admits security gap","outlet":"Trade Site","url":"https://trade.example/a","date":"2026-11","tone":"negative"}' >/dev/null
python3 $S/tracker.py set $W11 open_issue --json true >/dev/null
python3 $S/brief.py $W11 >/dev/null; sed -n "/Risk scan/,+5p" $W11/brief.md
echo "-- syndicated and machine-translated pages are flagged"
python3 $S/extract_meta.py tests/fixtures/pages/syndicated.json tests/fixtures/pages/machine_translated.json | grep -E 'syndicated_from|machine_translated|"author"'
echo "-- a comma before a relative clause is not a missing Oxford comma"
python3 $S/lint_copy.py --text "after the incident, in which two exchanges and the platform acted."

echo "== 12. the case for each target"
W12=$(mktemp -d)/case
python3 $S/tracker.py init $W12 --company "Test Co" --situation "Test" --type spokesperson --run-date 2026-12-03 >/dev/null
python3 $S/tracker.py add $W12 facts --json '{"text":"Standing fact","source":"x","kind":"standing","person":"CEO","topics":["t"]}' >/dev/null
python3 $S/tracker.py add $W12 angles --json '{"title":"A","rests_on":["F1"],"best_fit":"x","timing":"now"}' >/dev/null
python3 $S/tracker.py add $W12 targets --json '{"type":"journalist","name":"Reporter A","outlet":"Paper","beat":"x","language":"en","recent_piece":{"title":"t","url":"https://paper.example/1","date":"2026-11-20"},"angle":"A1","mode":"proactive","contact_source":"published desk","fit":5,"fit_reason":"r","audience":4,"audience_reason":"r"}' >/dev/null
echo "-- thin case: check lists what is missing and fit is capped"
python3 $S/tracker.py check $W12 | head -2
python3 $S/score.py $W12 | sed -n 2,3p
python3 $S/tracker.py add $W12 targets --json '{"name":"Reporter A","outlet":"Paper","fit_case":{"beat":{"summary":"Regulation","pieces":[{"title":"t1","url":"u1","date":"2026-11-20"},{"title":"t2","url":"u2","date":"2026-10-01"}]},"interest":"Who is liable","news_cycle":{"story":"Rule proposed","date":"2026-11-19","source":"C1","next_question":"Who enforces it"},"gap":"No operator quoted"}}' >/dev/null
echo "-- full case: check passes and fit is not capped"
python3 $S/tracker.py check $W12
python3 $S/score.py $W12 | sed -n 2p
echo "-- stale news peg is caught"
python3 $S/tracker.py add $W12 targets --json '{"name":"Reporter A","outlet":"Paper","fit_case":{"beat":{"summary":"Regulation","pieces":[{"title":"t1","url":"u1","date":"2026-11-20"},{"title":"t2","url":"u2","date":"2026-10-01"}]},"interest":"Who is liable","news_cycle":{"story":"Old rule","date":"2026-08-01","source":"C1","next_question":"q"},"gap":"g"}}' >/dev/null
python3 $S/tracker.py check $W12 | head -1
