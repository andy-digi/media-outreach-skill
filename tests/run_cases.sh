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
echo "WORKDIR=$W"
