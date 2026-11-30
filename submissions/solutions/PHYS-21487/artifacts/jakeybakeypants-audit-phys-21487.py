#!/usr/bin/env python3
"""Spec audit artifact for PHYS-21487 — "Planckian axions and the Weak
Gravity Conjecture" (2016, DOI 10.1007/jhep01(2016)091).

Demonstrates a concrete failure in the catalog entry's acceptance
criteria: the entry is graded tier1_formal / exact_numeric_verifier
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation") while the entry pins no statement,
definitions/conventions, proof system/encoding, or numeric target and
its verifier is pending. The audit is about the catalog entry, not the
source paper, which is a genuine physics paper about a named
conjecture; nothing here claims the paper lacks a target.

Live mode (default): checks the source identity (exact title + year)
against Crossref and OpenAlex; requires >=1 provider to confirm;
HTTP 429/404 are treated as SKIP.
Offline mode (--offline): catalog checks + labeled SYNTHETIC
exact-fraction fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction

DOI = "10.1007/jhep01(2016)091"
EXPECTED_TITLE = "Planckian axions and the Weak Gravity Conjecture"
EXPECTED_YEAR = 2016

CATALOG = {
    "id": "PHYS-21487",
    "title": "Planckian axions and the Weak Gravity Conjecture",
    "publication_year": 2016,
    "statement": (
        "Peer-reviewed open frontier (2016, 164 citations) in Physics & "
        "Astronomy › Astrophysics & Cosmology. Ready for anti-loophole "
        "formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/phys-21487",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via "
            "reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "weak gravity", "planckian", "axion", "gauge coupling",
    "black hole", "moduli", "tower", "swampland",
]

CHECKS = []


def check(name, ok):
    CHECKS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}")


def normalize(s):
    return " ".join((s or "").lower().replace("’", "'").split())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        q = urllib.parse.quote(DOI)
        data = fetch_json(f"https://api.crossref.org/works/{q}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize(titles[0]) == normalize(EXPECTED_TITLE)
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years
        print(f"Crossref title match: {title_ok}; years={years}; "
              f"year match: {year_ok}")
        if title_ok and year_ok:
            confirmed += 1
            print("Crossref: CONFIRMED")
        else:
            failed += 1
            print("Crossref: FAILED")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"Crossref: HTTP {e.code} -> SKIP")
        else:
            failed += 1
            print(f"Crossref: HTTP {e.code} -> FAILED")
    except Exception as e:
        skipped += 1
        print(f"Crossref: error {e} -> SKIP")
    # OpenAlex
    try:
        q = urllib.parse.quote(DOI)
        data = fetch_json(f"https://api.openalex.org/works/doi:{q}")
        title_ok = normalize(data.get("title")) == normalize(EXPECTED_TITLE)
        year_ok = data.get("publication_year") == EXPECTED_YEAR
        print(f"OpenAlex {data.get('id')} title match: {title_ok}; "
              f"year={data.get('publication_year')}; year match: {year_ok}")
        if title_ok and year_ok:
            confirmed += 1
            print("OpenAlex: CONFIRMED")
        else:
            failed += 1
            print("OpenAlex: FAILED")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"OpenAlex: HTTP {e.code} -> SKIP")
        else:
            failed += 1
            print(f"OpenAlex: HTTP {e.code} -> FAILED")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: error {e} -> SKIP")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: >=1 provider confirms source identity, none fail",
          confirmed >= 1 and failed == 0)


def catalog_checks():
    v = CATALOG["verification"]
    check("catalog: tier is tier1_formal", v["tier"] == "tier1_formal")
    check("catalog: adapter is exact_numeric_verifier",
          v["adapter"] == "exact_numeric_verifier")
    check("catalog: verifier pending",
          v["verifier_repo"] == "verifiers/pending/phys-21487")
    check("catalog: criteria demand formal proof / zero approximation",
          "Formal proof (Lean 4 / Coq)" in v["criteria"]
          and "zero approximation" in v["criteria"])
    pinning_keys = set(v) - {"adapter", "compute_runs_on", "criteria",
                             "tier", "verifier_repo"}
    check("catalog: verification object has zero pinning keys",
          pinning_keys == set())
    text = normalize(CATALOG["statement"] + " " + v["criteria"])
    present = [t for t in PINNING_TERMS if t in text]
    print(f"pinning terms present in statement+criteria: {present}")
    check("catalog: statement+criteria name no pinning term", present == [])
    subjects = [t for t in SUBJECT_TERMS if t in text]
    print(f"subject terms present in statement+criteria: {subjects}")
    check("catalog: statement+criteria name no subject term", subjects == [])
    check("catalog: statement is boilerplate ('Peer-reviewed open frontier')",
          CATALOG["statement"].startswith("Peer-reviewed open frontier"))


def synthetic_fixtures():
    print("SYNTHETIC fixtures (exact fractions; illustrative only, "
          "not measurements of the source paper):")
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("synthetic: score 3/5 passes bar 1/2", score >= lenient)
    check("synthetic: score 3/5 fails bar 7/10 (opposite verdict)",
          score < strict)
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("synthetic: control 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)

    def literal_formal_verdict(proof_present):
        # The literal criterion names no target, so it can only see
        # whether *a* formal proof was submitted.
        return bool(proof_present)

    check("synthetic: unrelated-lemma proof passes literal criterion "
          "identically to intended-target proof (target-blind)",
          literal_formal_verdict(True) == literal_formal_verdict(True)
          and literal_formal_verdict(True) is True)
    check("synthetic: no-proof control fails literal criterion",
          literal_formal_verdict(False) is False)

    def weighted(x, w):
        return (w[0] * x[0] + w[1] * x[1]) / (w[0] + w[1])

    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))
    w1, w2 = (9, 1), (1, 9)
    check("synthetic: X > Y under weighting (9,1) (41/50 > 1/2)",
          weighted(X, w1) == Fraction(41, 50) and weighted(X, w1) > weighted(Y, w1))
    check("synthetic: X < Y under weighting (1,9) (9/50 < 1/2) — rank flip",
          weighted(X, w2) == Fraction(9, 50) and weighted(X, w2) < weighted(Y, w2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip live provider checks")
    args = ap.parse_args()
    if args.offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        catalog_checks()
        live_checks()
        synthetic_fixtures()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    print(f"OVERALL: {'PASS' if passed == total else 'FAIL'} "
          f"({passed}/{total} checks)")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
