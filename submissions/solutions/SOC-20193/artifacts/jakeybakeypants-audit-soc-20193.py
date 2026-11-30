#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20193.

Live mode (default): verify the source identity of DOI 10.1038/s41559-017-0070
("Grand challenges for the study of cultural evolution", 2017) via Crossref and
OpenAlex. A provider CONFIRMs on exact normalized title match + year 2017.
HTTP 429/404 count as SKIP. Overall PASS requires >=1 CONFIRMED and 0 FAILED.

Offline mode (--offline): catalog checks against the shard record plus labeled
SYNTHETIC exact-fraction fixtures proving the tier3 criteria admit opposite
verdicts under unstated bars, under the lab-vs-expert-review disjunction, and
under unstated stage weightings. All fixtures are synthetic demonstrations of
the specification gap; no empirical claim is made.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1038/s41559-017-0070"
EXPECTED_TITLE = "Grand challenges for the study of cultural evolution"
EXPECTED_YEAR = 2017
PROBLEM_ID = "SOC-20193"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def norm_title(s):
    return " ".join(s.lower().replace("-", " ").split())


# ---------------------------------------------------------------- live mode

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(url).get("message", {})
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"{type(e).__name__}: {e}"
    titles = msg.get("title") or []
    subtitles = msg.get("subtitle") or []
    full = " ".join(titles + subtitles)
    years = []
    for key in ("issued", "published", "published-online", "published-print", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and dp[0][0]:
            years.append(dp[0][0])
    title_ok = norm_title(full) == norm_title(EXPECTED_TITLE)
    year_ok = EXPECTED_YEAR in years
    if title_ok and year_ok:
        return "CONFIRMED", f"title match, years={years}"
    return "FAIL", f"title={full!r} years={years}"


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        w = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"{type(e).__name__}: {e}"
    title = w.get("display_name") or w.get("title") or ""
    year = w.get("publication_year")
    if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
        return "CONFIRMED", f"{w.get('id')} title match, year={year}"
    return "FAIL", f"title={title!r} year={year}"


def run_live():
    outcomes = []
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        outcomes.append(status)
        print(f"{status}  {name}: {detail}")
    confirmed = outcomes.count("CONFIRMED")
    skipped = outcomes.count("SKIP")
    failed = outcomes.count("FAIL")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


# ---------------------------------------------------------------- offline mode

def catalog_record():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


def run_offline():
    rec = catalog_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog: id matches", rec.get("id") == PROBLEM_ID)
    check("catalog: tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", ver.get("tier", ""))
    check("catalog: adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", ver.get("adapter", ""))
    check("catalog: verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20193", ver.get("verifier_repo", ""))
    check("catalog: criteria demand two-stage validation",
          "two-stage validation" in criteria.lower() and "experimental lab confirmation or expert review" in criteria.lower())
    check("catalog: statement is boilerplate (no paper-specific claim)",
          "peer-reviewed open frontier" in statement.lower() and "ready for anti-loophole formalization" in statement.lower())
    pinning_keys = set(ver.keys()) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("catalog: verification object has zero pinning keys", pinning_keys == set(), f"extra={sorted(pinning_keys)}")
    pinning_terms = ["hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
                     "protocol", "sample size", "assay", "control group", "effect size",
                     "tolerance", "stage weighting", "baseline", "seed", "endpoint",
                     "significance", "intervention", "outcome measure", "measurement",
                     "population", "cultural evolution"]
    present = [t for t in pinning_terms if t in text]
    check("catalog: statement+criteria name no pinning terms", present == [], f"present={present}")
    check("catalog: entry flags community audit needed", rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog: source DOI matches", src == f"https://doi.org/{DOI}", src)
    check("catalog: publication year 2017", rec.get("publication_year") == EXPECTED_YEAR)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    print("--- SYNTHETIC fixtures (exact fractions; demonstration only) ---")

    def two_stage(screen, lab, bar_screen, bar_lab):
        return screen >= bar_screen and lab >= bar_lab

    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s, l, Fraction(4, 5), Fraction(3, 4))
    check("synthetic: stage scores (7/10,3/5) pass lenient bars (1/2,1/2)", lenient is True)
    check("synthetic: same scores fail strict bars (4/5,3/4) -> opposite verdict", strict is False)
    check("synthetic: control (9/10,9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("synthetic: control (0,0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Disjunction: screening=1, lab=0, expert=1
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("synthetic: expert-only submission passes OR-reading of disjunction", or_reading is True)
    check("synthetic: expert-only submission fails lab-required reading -> opposite verdict", lab_required is False)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5)
    def weighted(stage1, stage2, w1, w2):
        return w1 * stage1 + w2 * stage2

    x_a = weighted(Fraction(9), Fraction(1), Fraction(9), Fraction(1))   # 82
    y_a = weighted(Fraction(5), Fraction(5), Fraction(9), Fraction(1))   # 50
    x_b = weighted(Fraction(9), Fraction(1), Fraction(1), Fraction(9))   # 18
    y_b = weighted(Fraction(5), Fraction(5), Fraction(1), Fraction(9))   # 50
    check("synthetic: weighting (9,1) ranks X>Y (82>50)", x_a > y_a)
    check("synthetic: weighting (1,9) ranks X<Y (18<50) -> rank flip", x_b < y_b)

    passed = sum(1 for _, ok, _ in results if ok)
    ok = passed == len(results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(results)} checks)")
    return 0 if ok else 1


def main():
    if "--offline" in sys.argv[1:]:
        return run_offline()
    return run_live()


if __name__ == "__main__":
    sys.exit(main())
