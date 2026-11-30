#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21523.

"Black Hole Complementarity and the Harlow-Hayden Conjecture" (2013,
arXiv:1301.4505, DOI 10.48550/arxiv.1301.4505).

The catalog grades this entry tier1_formal / exact_numeric_verifier, demanding
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation", but the statement is boilerplate that names no conjecture
statement, no proof target, no assumptions, and no numeric bound or tolerance,
and the verifier is still verifiers/pending/phys-21523.

This artifact:
  * (live) verifies the source identity via Crossref / OpenAlex, requiring at
    least one provider to confirm title + year (404/429/timeout = SKIP);
  * (offline) checks the catalog entry itself for the missing pinning, and
    proves with exact rational fixtures that the literal criteria admit
    opposite verdicts on the same submission.

All fixtures below are SYNTHETIC (labeled as such); they make no claim about
black-hole physics. They only demonstrate that the acceptance criteria, as
written, are underdetermined.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21523"
DOI = "10.48550/arxiv.1301.4505"
EXPECTED_YEAR = 2013
EXPECTED_TITLE_FRAGMENT = "Harlow-Hayden"

# Terms that would pin a formalizable target if present in statement+criteria.
PINNING_TERMS = [
    "conjecture", "theorem", "lemma", "definition", "hypothesis",
    "assumption", "tolerance", "dataset", "metric", "bound",
    "decoding", "complexity", "entropy", "firewall", "evaporation",
    "gate", "circuit", "probability",
]

# Keys a verification object may carry beyond the boilerplate five.
STANDARD_VERIFICATION_KEYS = {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}


def find_catalog_entry():
    """Locate the PHYS-21523 catalog entry in the repo shard file."""
    here = Path(__file__).resolve()
    candidates = []
    for parent in [here.parent, *here.parents, Path.cwd()]:
        candidates.append(parent / "web" / "data" / "shards" / "physical-sciences.json")
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
    return None


def catalog_checks(entry):
    """Return list of (name, ok) checks on the catalog entry itself."""
    checks = []
    if entry is None:
        return [("catalog entry found", False)]
    ver = entry.get("verification") or {}
    checks.append(("catalog entry found", True))
    checks.append(("tier is tier1_formal", ver.get("tier") == "tier1_formal"))
    checks.append(("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier"))
    checks.append(("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/phys-21523"))
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    checks.append(("statement is boilerplate", "Peer-reviewed open frontier" in statement))
    text = (statement + " " + criteria).lower()
    missing = [t for t in PINNING_TERMS if t not in text]
    checks.append((
        "statement+criteria pin no target (all pinning terms absent: %s)" % ",".join(missing),
        len(missing) == len(PINNING_TERMS),
    ))
    extra_keys = set(ver.keys()) - STANDARD_VERIFICATION_KEYS
    checks.append(("verification object has zero pinning keys", len(extra_keys) == 0))
    return checks


def synthetic_fixture_checks():
    """Exact rational fixtures. ALL SYNTHETIC — no physics claim is made."""
    checks = []

    # Fixture 1 (SYNTHETIC): unstated-bar flip. The criteria name no pass bar,
    # so the same score 3/5 passes a lenient bar 1/2 and fails a strict bar 7/10.
    def passes(score, bar):
        return score >= bar

    score, lenient, strict = Fraction(3, 5), Fraction(1, 2), Fraction(7, 10)
    checks.append(("SYNTHETIC bar flip: 3/5 passes bar 1/2", passes(score, lenient)))
    checks.append(("SYNTHETIC bar flip: 3/5 fails bar 7/10", not passes(score, strict)))
    checks.append(("SYNTHETIC control: 4/5 passes both bars",
                   passes(Fraction(4, 5), lenient) and passes(Fraction(4, 5), strict)))
    checks.append(("SYNTHETIC control: 0 fails both bars",
                   not passes(Fraction(0), lenient) and not passes(Fraction(0), strict)))

    # Fixture 2 (SYNTHETIC): target-blindness. The literal criterion is
    # "a formal proof (Lean 4 / Coq) ... submitted via reproducible PR". With no
    # pinned target statement, a proof of an unrelated lemma satisfies the
    # literal predicate exactly like a proof of the intended target.
    def literal_criterion(submission):
        return bool(submission.get("formal_proof_submitted"))

    intended = {"formal_proof_submitted": True, "target": "intended Harlow-Hayden statement"}
    unrelated = {"formal_proof_submitted": True, "target": "unrelated lemma about integers"}
    empty = {"formal_proof_submitted": False, "target": None}
    checks.append(("SYNTHETIC target-blind: intended-target proof passes literal criterion",
                   literal_criterion(intended)))
    checks.append(("SYNTHETIC target-blind: unrelated-lemma proof ALSO passes literal criterion",
                   literal_criterion(unrelated)))
    checks.append(("SYNTHETIC control: no-proof submission fails literal criterion",
                   not literal_criterion(empty)))

    # Fixture 3 (SYNTHETIC): weighting rank flip. If a numeric score combined
    # two unstated components, the ranking of X(9,1) vs Y(5,5) flips with the
    # unstated weighting: (9/10,1/10) gives 82>50; (1/10,9/10) gives 18<50
    # (scores scaled by 10, exact fractions).
    def combined(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    checks.append(("SYNTHETIC rank flip: X>Y under weighting (9/10,1/10): 82>50",
                   combined(x, w1) * 10 == 82 and combined(y, w1) * 10 == 50
                   and combined(x, w1) > combined(y, w1)))
    checks.append(("SYNTHETIC rank flip: X<Y under weighting (1/10,9/10): 18<50",
                   combined(x, w2) * 10 == 18 and combined(y, w2) * 10 == 50
                   and combined(x, w2) < combined(y, w2)))
    return checks


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse/1.0 (unsolved-science audit)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())


def live_source_checks():
    """Require >=1 provider to confirm title+year; 404/429/timeout = SKIP."""
    results = []

    # Crossref (arXiv DOIs are registered with DataCite, so 404 is expected).
    try:
        work = fetch_json("https://api.crossref.org/works/10.48550%2Farxiv.1301.4505").get("message", {})
        title = " ".join(work.get("title") or [])
        year = (((work.get("issued") or {}).get("date-parts") or [[None]])[0] or [None])[0]
        ok = EXPECTED_TITLE_FRAGMENT in title and year == EXPECTED_YEAR
        results.append(("Crossref", "PASS" if ok else "FAIL"))
    except Exception:
        results.append(("Crossref", "SKIP"))

    # OpenAlex by DOI.
    try:
        work = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
        title = work.get("title") or work.get("display_name") or ""
        year = work.get("publication_year")
        ok = EXPECTED_TITLE_FRAGMENT in title and year == EXPECTED_YEAR
        results.append(("OpenAlex", "PASS" if ok else "FAIL"))
    except Exception:
        results.append(("OpenAlex", "SKIP"))

    return results


def main(argv):
    offline = "--offline" in argv
    all_ok = True

    entry = find_catalog_entry()
    print("== Catalog checks ==")
    for name, ok in catalog_checks(entry):
        print(("PASS " if ok else "FAIL ") + name)
        all_ok = all_ok and ok

    print("== Synthetic fixture checks (labeled SYNTHETIC, exact fractions) ==")
    for name, ok in synthetic_fixture_checks():
        print(("PASS " if ok else "FAIL ") + name)
        all_ok = all_ok and ok

    if offline:
        print("== Live source checks ==\nSKIP (offline mode)")
    else:
        print("== Live source checks ==")
        results = live_source_checks()
        for provider, status in results:
            print(f"{status} {provider}")
        confirmed = any(status == "PASS" for _, status in results)
        failed = any(status == "FAIL" for _, status in results)
        print("PASS at least one provider confirms title+year" if confirmed
              else "FAIL no provider confirms title+year")
        all_ok = all_ok and confirmed and not failed

    print("OVERALL: PASS" if all_ok else "OVERALL: FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
