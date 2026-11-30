#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20004.

Live mode (default): verify source identity for DOI 10.1016/j.learninstruc.2022.101664
via Crossref and OpenAlex (title + year). Require >=1 provider to confirm;
HTTP 429/404 count as SKIP.

--offline mode: catalog checks against web/data/shards/social-sciences.json plus
labeled SYNTHETIC exact-fraction fixtures proving opposite verdicts under the
catalog entry's unstated bars / disjunction reading / stage weighting.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import json
import sys
import urllib.request
import urllib.error
import urllib.parse
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.learninstruc.2022.101664"
EXPECTED_TITLE = "Research on situated motivation and emotion: Progress and open problems"
EXPECTED_YEAR = 2022
PROBLEM_ID = "SOC-20004"

ROOT = Path(__file__).resolve().parents[4]
SHARD = ROOT / "web" / "data" / "shards" / "social-sciences.json"

checks = 0
failures = 0


def check(name, ok, detail=""):
    global checks, failures
    checks += 1
    if ok:
        print(f"PASS {name}" + (f" {detail}" if detail else ""))
    else:
        failures += 1
        print(f"FAIL {name}" + (f" {detail}" if detail else ""))


def load_record():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    check("catalog: record exists", rec is not None)
    if rec is None:
        return
    check("catalog: status open", rec.get("status") == "open", f"status={rec.get('status')}")
    check("catalog: title matches", rec.get("title") == EXPECTED_TITLE)
    check("catalog: year matches", rec.get("publication_year") == EXPECTED_YEAR,
          f"year={rec.get('publication_year')}")
    v = rec.get("verification") or {}
    check("catalog: tier tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", f"tier={v.get('tier')}")
    check("catalog: adapter protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    check("catalog: verifier pending",
          v.get("verifier_repo") == "verifiers/pending/soc-20004", f"verifier={v.get('verifier_repo')}")
    criteria = v.get("criteria") or ""
    check("catalog: criteria is two-stage lab text",
          criteria == "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.")
    pinning_keys = {"hypothesis", "claim", "metric", "dataset", "threshold", "pass_bar",
                    "protocol", "sample_size", "effect_size", "tolerance", "baseline",
                    "endpoint", "significance", "intervention", "outcome_measure",
                    "measurement", "population", "stage_weighting"}
    present_keys = set(v.keys()) & pinning_keys
    check("catalog: verification object has zero pinning keys", present_keys == set(),
          f"keys={sorted(v.keys())}")
    statement = rec.get("statement") or ""
    check("catalog: statement is boilerplate", statement.startswith("Peer-reviewed open frontier"))
    text = (statement + " " + criteria).lower()
    terms = ["hypothesis", "claim", "metric", "dataset", "threshold", "pass bar", "protocol",
             "sample size", "effect size", "tolerance", "baseline", "endpoint", "significance",
             "intervention", "outcome measure", "measurement", "population", "weighting",
             "motivation", "emotion", "situated"]
    present = [t for t in terms if t in text]
    check("catalog: statement+criteria name no pinning/subject terms", present == [], f"present={present}")
    check("catalog: entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog: source DOI matches", src == f"https://doi.org/{DOI}", f"src={src}")


def synthetic_fixtures():
    # All fixtures below are SYNTHETIC (labeled): exact fractions invented to
    # show that the catalog criteria, which state no bars, admit opposite verdicts.
    print("SYNTHETIC fixtures (invented exact fractions, not paper data):")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    s = (Fraction(7, 10), Fraction(3, 5))
    check("synthetic: (7/10,3/5) passes lenient bars", two_stage(s, lenient) is True)
    check("synthetic: (7/10,3/5) fails strict bars", two_stage(s, strict) is False)
    c_hi = (Fraction(9, 10), Fraction(9, 10))
    c_lo = (Fraction(0), Fraction(0))
    check("synthetic: control (9/10,9/10) passes both", two_stage(c_hi, lenient) and two_stage(c_hi, strict))
    check("synthetic: control (0,0) fails both", not two_stage(c_lo, lenient) and not two_stage(c_lo, strict))

    # Expert-only submission: screening=1, lab=0, expert=1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_reading = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("synthetic: expert-only passes OR-reading", or_reading is True)
    check("synthetic: expert-only fails lab-required reading", lab_reading is False)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5) on a 0-10 synthetic scale.
    def weighted(x, y, w):
        return w[0] * x + w[1] * y

    x = (9, 1)
    y = (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    check("synthetic: X>Y under weights (9,1)", weighted(*x, w1) == 82 and weighted(*y, w1) == 50)
    check("synthetic: X<Y under weights (1,9)", weighted(*x, w2) == 18 and weighted(*y, w2) == 50)


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "jakeybakeypants-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    skipped = 0
    # Crossref
    try:
        enc = urllib.parse.quote(DOI, safe="")
        data = http_json(f"https://api.crossref.org/works/{enc}")
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        subtitles = msg.get("subtitle") or []
        full = (titles[0] if titles else "") + (": " + subtitles[0] if subtitles else "")
        years = []
        for key in ("published", "published-print", "published-online", "created", "issued"):
            dp = ((msg.get(key) or {}).get("date-parts") or [[None]])[0][0]
            if dp:
                years.append(dp)
        title_ok = (full.strip().lower() == EXPECTED_TITLE.lower()) or (titles and titles[0].strip().lower() == EXPECTED_TITLE.lower())
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED crossref title+year years={years}")
        else:
            print(f"SKIP crossref title_ok={title_ok} years={years}")
            skipped += 1
    except urllib.error.HTTPError as e:
        print(f"SKIP crossref HTTP {e.code}")
        skipped += 1
    except Exception as e:
        print(f"SKIP crossref error {e}")
        skipped += 1
    # OpenAlex
    try:
        data = http_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        if title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"CONFIRMED openalex title+year work={data.get('id')}")
        else:
            print(f"SKIP openalex title={title!r} year={year}")
            skipped += 1
    except urllib.error.HTTPError as e:
        print(f"SKIP openalex HTTP {e.code}")
        skipped += 1
    except Exception as e:
        print(f"SKIP openalex error {e}")
        skipped += 1
    check("live: >=1 provider confirms title+year", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped}")


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    synthetic_fixtures()
    if offline:
        print("offline mode: live source check skipped")
    else:
        live_checks()
    if failures == 0:
        print(f"OVERALL: PASS ({checks}/{checks} checks)")
        return 0
    print(f"OVERALL: FAIL ({failures} failures of {checks} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
