#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20455 (Unsolved Science).

Demonstrates that the catalog entry for SOC-20455 grades a magazine
commentary article ("The Cyber Grand Challenge and the Future of
Cyber-Autonomy.", 2018, OpenAlex W2907556139, no DOI) as
tier3_hybrid_lab requiring two-stage lab confirmation, while naming
no hypothesis, metric, dataset, threshold, pass bar, or protocol.
The verifier is pending, so opposite verdicts are possible under
different unstated readings of the criteria.

Live mode:  confirms the source identity via OpenAlex (required,
            since the catalog records no DOI) and Crossref title
            search (second provider). Requires >=1 provider to
            confirm exact title + year 2018.
Offline:    catalog-record checks plus labeled SYNTHETIC
            exact-fraction fixtures proving opposite verdicts.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20455"
EXPECTED_TITLE = "The Cyber Grand Challenge and the Future of Cyber-Autonomy."
EXPECTED_YEAR = 2018
OPENALEX_WORK = "W2907556139"
OPENALEX_API = f"https://api.openalex.org/works/{OPENALEX_WORK}"
SHARD = Path("web/data/shards/social-sciences.json")

results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def http_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (unsolved-science audit)"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def norm_title(t):
    return " ".join((t or "").lower().strip().rstrip(".").split())


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # --- OpenAlex (primary; catalog has no DOI) ---
    try:
        d = http_json(OPENALEX_API)
        title_ok = norm_title(d.get("title")) == norm_title(EXPECTED_TITLE)
        year_ok = d.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED: OpenAlex {OPENALEX_WORK} exact title match, "
                  f"year {d.get('publication_year')}, doi={d.get('doi')}")
        else:
            failed += 1
            print(f"FAIL: OpenAlex title={d.get('title')!r} year={d.get('publication_year')}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP: OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"FAIL: OpenAlex HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"SKIP: OpenAlex error {e!r}")

    # --- Crossref title search (second provider; no DOI on record) ---
    try:
        q = urllib.parse.urlencode(
            {"query.bibliographic": EXPECTED_TITLE, "rows": "5"}
        )
        d = http_json(f"https://api.crossref.org/works?{q}")
        items = (d.get("message") or {}).get("items") or []
        hit = None
        for it in items:
            titles = it.get("title") or []
            if titles and norm_title(titles[0]) == norm_title(EXPECTED_TITLE):
                years = []
                for key in ("published", "published-print", "published-online",
                            "issued", "created"):
                    parts = ((it.get(key) or {}).get("date-parts") or [[]])[0]
                    if parts:
                        years.append(parts[0])
                hit = years
                break
        if hit is not None and EXPECTED_YEAR in hit:
            confirmed += 1
            print(f"CONFIRMED: Crossref title search exact match, years={hit}")
        elif hit is not None:
            failed += 1
            print(f"FAIL: Crossref title match but years={hit} (expected {EXPECTED_YEAR})")
        else:
            # No Crossref record (magazine article, no DOI): not a failure
            # of the catalog identity if OpenAlex confirmed.
            skipped += 1
            print("SKIP: Crossref has no exact-title record (no DOI on record)")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP: Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"FAIL: Crossref HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP: Crossref error {e!r}")

    ok = confirmed >= 1 and failed == 0
    check(f"live source check (confirmed={confirmed}, skipped={skipped}, failed={failed})", ok)
    return ok


def offline_checks():
    # ---- Catalog-record checks ----
    data = json.load(open(SHARD))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record present", rec is not None)
    if rec is None:
        return False

    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
          str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20455",
          str(ver.get("verifier_repo")))
    check("verification object has zero pinning keys",
          set(ver) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          str(sorted(ver)))

    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()
    check("statement is boilerplate template",
          statement.startswith("Peer-reviewed open frontier"))
    check("entry flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    check("catalog source is OpenAlex with no DOI",
          (rec.get("sources") or [{}])[0].get("url", "").endswith(OPENALEX_WORK))

    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
        "sample size", "assay", "control group", "effect size", "tolerance",
        "stage weighting", "baseline", "seed", "endpoint", "significance",
        "score", "accuracy", "replication",
    ]
    # Note: the boilerplate word "benchmarking" in the statement template
    # names no benchmark, dataset, or baseline, so it pins nothing and is
    # deliberately not treated as a pinning term.
    # "protocol" appears only inside the adapter name, not in statement/criteria.
    absent = [t for t in pinning_terms if t not in text]
    check("statement+criteria name no pinning term",
          len(absent) == len(pinning_terms),
          f"present={[t for t in pinning_terms if t in text]}")

    subject_terms = ["cyber", "autonomy", "grand challenge"]
    check("statement+criteria name no subject terms",
          all(t not in text for t in subject_terms))

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("--- SYNTHETIC fixtures (exact fractions; illustrative, not measurements) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC candidate (7/10,3/5) passes lenient bars", two_stage(cand, lenient))
    check("SYNTHETIC candidate (7/10,3/5) fails strict bars (opposite verdict)",
          not two_stage(cand, strict))

    high = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage(high, lenient) and two_stage(high, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    # Disjunction: "lab confirmation OR expert review"
    expert_only = {"screening": Fraction(1), "lab": Fraction(0), "expert": Fraction(1)}

    def or_reading(s):
        return s["screening"] >= Fraction(1, 2) and (
            s["lab"] >= Fraction(1, 2) or s["expert"] >= Fraction(1, 2))

    def lab_required(s):
        return s["screening"] >= Fraction(1, 2) and s["lab"] >= Fraction(1, 2)

    check("SYNTHETIC expert-only submission passes OR-reading", or_reading(expert_only))
    check("SYNTHETIC expert-only submission fails lab-required reading (opposite verdict)",
          not lab_required(expert_only))

    # Stage-weighting rank flip
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w1 = (Fraction(9), Fraction(1))
    w2 = (Fraction(1), Fraction(9))
    check("SYNTHETIC weighting (9,1): X=82 > Y=50",
          weighted(x, w1) == 82 and weighted(y, w1) == 50 and weighted(x, w1) > weighted(y, w1))
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)",
          weighted(x, w2) == 18 and weighted(y, w2) == 50 and weighted(x, w2) < weighted(y, w2))

    return all(ok for _, ok in results)


def main():
    offline = "--offline" in sys.argv[1:]
    ok = offline_checks() if offline else live_checks()
    n = len(results)
    passed = sum(1 for _, o in results if o)
    if ok and passed == n:
        print(f"OVERALL: PASS ({passed}/{n} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
