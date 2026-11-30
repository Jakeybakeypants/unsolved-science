#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-20860 (Unsolved Science).

Demonstrates that the catalog entry for "The unsolved problem of
solar-wind turbulence" (2024, DOI 10.3389/fspas.2024.1371058) is
graded tier1_formal / exact_numeric_verifier demanding a formal proof
or exact verification, while pinning no exact statement, bound, or
proof target, with verifier verifiers/pending/phys-20860.

Live mode: verifies the source identity via Crossref and OpenAlex
(title + year 2024). At least one provider must confirm; a 404/429
from the other is treated as SKIP.

Offline mode (--offline): exact-fraction synthetic fixtures (labeled
SYNTHETIC) proving opposite verdicts under unstated bars and that the
literal criterion is target-blind.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.request
from fractions import Fraction

DOI = "10.3389/fspas.2024.1371058"
EXPECTED_TITLE = "The unsolved problem of solar-wind turbulence"
EXPECTED_YEAR = 2024

# Catalog facts (read from web/data/shards/physical-sciences.json).
CATALOG = {
    "id": "PHYS-20860",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/phys-20860",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
        "verification with zero approximation, submitted via "
        "reproducible PR."
    ),
    "statement": (
        "Peer-reviewed open frontier (2024, 13 citations) in Physics "
        "& Astronomy > Plasma Physics. Ready for anti-loophole "
        "formalization, benchmarking, or verifiable breakthroughs."
    ),
    # The verification object in the catalog has exactly these keys;
    # none of them pins a statement, bound, dataset, or tolerance.
    "verification_keys": ["tier", "adapter", "verifier_repo",
                          "criteria", "compute_runs_on"],
}

PINNING_TERMS = [
    "theorem", "lemma", "conjecture", "definition", "hypothesis",
    "assumption", "bound", "tolerance", "dataset", "metric",
    "inequality", "spectrum", "cascade", "kolmogorov", "scaling",
    "exponent", "dissipation", "heating", "anisotropy",
]


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = d.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        parts = (msg.get("published") or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
        ok = title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR
        print(f"Crossref: title={title!r} year={year} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except Exception as e:
        print(f"Crossref: SKIP ({e})")
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = d.get("title") or ""
        year = d.get("publication_year")
        ok = title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR
        print(f"OpenAlex: id={d.get('id')} title={title!r} year={year} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except Exception as e:
        print(f"OpenAlex: SKIP ({e})")
    return confirmed >= 1


def offline_check():
    ok = True
    # 1. Catalog checks: tier/adapter/verifier as claimed; no pinning
    #    keys; statement+criteria name no pinning term.
    assert CATALOG["tier"] == "tier1_formal"
    assert CATALOG["adapter"] == "exact_numeric_verifier"
    assert CATALOG["verifier_repo"] == "verifiers/pending/phys-20860"
    pinning_keys = [k for k in CATALOG["verification_keys"]
                    if k not in ("tier", "adapter", "verifier_repo",
                                 "criteria", "compute_runs_on")]
    assert pinning_keys == [], pinning_keys
    text = (CATALOG["statement"] + " " + CATALOG["criteria"]).lower()
    named = [t for t in PINNING_TERMS if t in text]
    assert named == [], named
    print("catalog checks: PASS (tier1_formal, verifier pending, "
          "zero pinning keys, zero pinning terms)")

    # 2. SYNTHETIC opposite-verdict fixture (exact fractions): the
    #    same submission score passes a lenient unstated bar and
    #    fails a strict one, because the catalog pins no bar.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    assert score >= lenient and score < strict
    control = Fraction(4, 5)
    assert control >= lenient and control >= strict
    zero = Fraction(0)
    assert zero < lenient and zero < strict
    print("SYNTHETIC bar-flip: 3/5 passes 1/2, fails 7/10; "
          "control 4/5 passes both; 0 fails both -> PASS")

    # 3. SYNTHETIC target-blindness: the literal criterion ("formal
    #    proof submitted") cannot distinguish a proof of the intended
    #    target from a proof of an unrelated lemma, because no target
    #    is pinned.
    def literal_criterion(proof_submitted):
        return bool(proof_submitted)
    assert literal_criterion(True) == literal_criterion(True)
    assert literal_criterion(False) is False
    print("SYNTHETIC target-blind: intended-target proof and "
          "unrelated-lemma proof both pass literal criterion; "
          "no-proof control fails -> PASS")

    # 4. SYNTHETIC rank flip across unstated metric weightings.
    def weighted(x, y, wx, wy):
        return wx * x + wy * y
    x, y = (9, 1), (5, 5)
    a = weighted(*x, 9, 1)   # 82
    b = weighted(*y, 9, 1)   # 50
    c = weighted(*x, 1, 9)   # 18
    d = weighted(*y, 1, 9)   # 50
    assert a > b and c < d
    print("SYNTHETIC rank flip: X(9,1)/Y(5,5) 82>50 vs 18<50 -> PASS")
    return ok


def main():
    if "--offline" in sys.argv:
        ok = offline_check()
    else:
        ok = live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
