#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20221 (Unsolved Science).

Demonstrates, from the catalog record itself, that SOC-20221 is graded
tier3_hybrid_lab ("Two-stage validation: reproducible in-silico /
analytical screening followed by experimental lab confirmation or expert
review") while the entry pins no hypothesis, metric, dataset, threshold,
pass bar, or protocol, and its verifier is still pending. Under the
literal criteria, identical submissions receive opposite verdicts
depending on unstated bars, the lab-vs-expert-review disjunction, and
stage weighting.

Modes:
  (default)  live: verify the source's identity via the OpenAlex works
             endpoint (W2140732510) and Crossref if a DOI exists.
  --offline  catalog checks + labeled SYNTHETIC exact-fraction fixtures.

Python 3.12 standard library only. No claim is made about the source
paper's subject matter; all fixtures are synthetic and labeled as such.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20221"
OPENALEX_ID = "W2140732510"
EXPECTED_TITLE = "Silver Bullets, Grand Challenges and the New Philanthropy"
EXPECTED_YEAR = 2009
SHARD = Path("web/data/shards/social-sciences.json")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    combined = (statement + " " + criteria).lower()

    check("catalog: tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("catalog: adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("catalog: verifier is pending", v.get("verifier_repo") == "verifiers/pending/soc-20221", str(v.get("verifier_repo")))
    check(
        "catalog: verification object has zero pinning keys",
        set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(v.keys())}",
    )
    check(
        "catalog: criteria demand two-stage validation with lab-or-expert-review disjunction",
        "two-stage validation" in criteria.lower() and "lab confirmation or expert review" in criteria.lower(),
        criteria,
    )
    check(
        "catalog: statement is boilerplate",
        "peer-reviewed open frontier" in statement.lower() and "ready for anti-loophole formalization" in statement.lower(),
        statement,
    )
    pinning_terms = [
        "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group", "effect size",
        "tolerance", "stage weighting", "baseline", "seed", "endpoint",
        "significance", "intervention", "outcome measure", "measurement",
        "population",
    ]
    present = [t for t in pinning_terms if t in combined]
    check("catalog: statement+criteria name no pinning terms", present == [], f"present={present}")
    subject_terms = ["philanthropy", "silver bullets", "grand challenges", "new philanthropy"]
    present_subject = [t for t in subject_terms if t in combined]
    check("catalog: statement+criteria name no subject terms", present_subject == [], f"present={present_subject}")
    check("catalog: entry flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog: source is OpenAlex W2140732510 with no DOI", src == "https://openalex.org/W2140732510", src)


def synthetic_fixtures():
    # All fixtures below are SYNTHETIC exact fractions, invented to test
    # the literal acceptance criteria. They are not measurements of the
    # source paper or of any real submission.
    print("--- SYNTHETIC fixtures (labeled synthetic; not real data) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    flip = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)", two_stage(flip, lenient))
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4) -- opposite verdict", not two_stage(flip, strict))
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets", two_stage((Fraction(9, 10), Fraction(9, 10)), lenient) and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC: control (0, 0) fails both bar sets", not two_stage((Fraction(0), Fraction(0)), lenient) and not two_stage((Fraction(0), Fraction(0)), strict))

    # Expert-only submission: screening 1, lab 0, expert 1.
    or_reading = Fraction(1) >= Fraction(1, 2) and (Fraction(0) >= Fraction(1, 2) or Fraction(1) >= Fraction(1, 2))
    lab_required = Fraction(1) >= Fraction(1, 2) and Fraction(0) >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission passes OR-reading of 'lab or expert review'", or_reading)
    check("SYNTHETIC: same submission fails lab-required reading -- opposite verdict", not lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(scores, weights):
        return (scores[0] * weights[0] + scores[1] * weights[1]) / (weights[0] + weights[1])

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    x_w1 = weighted(x, (Fraction(9), Fraction(1)))
    y_w1 = weighted(y, (Fraction(9), Fraction(1)))
    x_w2 = weighted(x, (Fraction(1), Fraction(9)))
    y_w2 = weighted(y, (Fraction(1), Fraction(9)))
    check("SYNTHETIC: weighting (9,1) ranks X above Y (41/5 > 5)", x_w1 == Fraction(41, 5) and y_w1 == Fraction(5) and x_w1 > y_w1)
    check("SYNTHETIC: weighting (1,9) ranks X below Y (9/5 < 5) -- rank flip", x_w2 == Fraction(9, 5) and y_w2 == Fraction(5) and x_w2 < y_w2)


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            work = json.load(resp)
        title = (work.get("title") or "").strip()
        year = work.get("publication_year")
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        check("live: OpenAlex title+year match", ok, f"title={title!r} year={year}")
        if ok:
            confirmed += 1
        else:
            failed += 1
        doi = work.get("doi")
        if not doi:
            print("[SKIP] live: Crossref -- work has no DOI")
            skipped += 1
        else:
            doi_id = doi.replace("https://doi.org/", "")
            cr_url = f"https://api.crossref.org/works/{doi_id}"
            try:
                with urllib.request.urlopen(cr_url, timeout=30) as resp:
                    msg = json.load(resp).get("message", {})
                titles = msg.get("title") or []
                cr_ok = bool(titles) and titles[0].strip() == EXPECTED_TITLE
                check("live: Crossref title match", cr_ok, f"title={titles[0] if titles else None!r}")
                if cr_ok:
                    confirmed += 1
                else:
                    failed += 1
            except urllib.error.HTTPError as e:
                if e.code in (404, 429):
                    print(f"[SKIP] live: Crossref HTTP {e.code}")
                    skipped += 1
                else:
                    check("live: Crossref reachable", False, f"HTTP {e.code}")
                    failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] live: OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            check("live: OpenAlex reachable", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:  # network errors are treated as skips, never as passes
        print(f"[SKIP] live: OpenAlex error {e}")
        skipped += 1

    check("live: at least one provider confirmed the source", confirmed >= 1, f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: no provider contradicted the source", failed == 0, f"failed={failed}")


def main():
    offline = "--offline" in sys.argv
    rec = load_record()
    if rec is None:
        print(f"FAIL: {PROBLEM_ID} not found in {SHARD}")
        return 1
    catalog_checks(rec)
    synthetic_fixtures()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    ok_all = passed == total
    print(f"OVERALL: {'PASS' if ok_all else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
