#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22018 (Unsolved Science).

FORM-22018 catalogs "Disproving the Peres conjecture by showing Bell
nonlocality from bound entanglement" (2014, DOI 10.1038/ncomms6297) as a
tier1_formal / exact_numeric_verifier problem demanding a formal proof,
but the entry's statement and criteria name no formalizable target
(no conjecture statement, theorem, state, bound, tolerance, dataset, or
encoding) and the verifier is still pending. This artifact:

  * live mode (default): verifies the source identity (title + year)
    against Crossref and OpenAlex; requires >=1 provider to confirm,
    treats HTTP 429/404/network errors as SKIP for that provider.
  * --offline mode: checks the catalog record itself, then runs labeled
    SYNTHETIC exact-fraction fixtures proving that the criteria as
    written give opposite verdicts under unstated bars/weights and are
    target-blind.

It makes NO claim about the Peres conjecture or Bell nonlocality physics;
it audits only the catalog entry's acceptance criteria.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on
success; exit 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1038/ncomms6297"
EXPECTED_YEAR = 2014
TITLE_MARKERS = ("peres conjecture", "bell nonlocality", "bound entanglement")
PROBLEM_ID = "FORM-22018"
SHARD_REL = Path("web/data/shards/formal-sciences.json")

PINNING_KEYS = {
    "theorem", "conjecture", "statement", "target", "tolerance", "dataset",
    "metric", "bound", "encoding", "proof_system", "hypothesis",
    "definitions", "assumptions", "state", "inequality",
}
PINNING_TERMS = (
    "peres", "conjecture", "theorem", "lemma", "definition", "hypothesis",
    "assumption", "bell", "nonlocality", "entanglement", "quantum",
    "separable", "ppt", "partial transpose", "density", "tolerance",
    "dataset", "metric", "bound", "inequality", "encoding", "refutation",
)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_ok(title):
    t = (title or "").lower()
    return all(m in t for m in TITLE_MARKERS)


def live_check():
    results = []

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title = titles[0] if titles else ""
        year = None
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        ok = title_ok(title) and year == EXPECTED_YEAR
        results.append(("crossref", "PASS" if ok else "FAIL",
                        f"title={title!r} year={year}"))
    except urllib.error.HTTPError as e:
        results.append(("crossref", "SKIP" if e.code in (429, 404) else "FAIL",
                        f"HTTP {e.code}"))
    except Exception as e:  # network errors etc.
        results.append(("crossref", "SKIP", f"{type(e).__name__}: {e}"))

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = title_ok(title) and year == EXPECTED_YEAR
        results.append(("openalex", "PASS" if ok else "FAIL",
                        f"id={data.get('id')} title={title!r} year={year}"))
    except urllib.error.HTTPError as e:
        results.append(("openalex", "SKIP" if e.code in (429, 404) else "FAIL",
                        f"HTTP {e.code}"))
    except Exception as e:
        results.append(("openalex", "SKIP", f"{type(e).__name__}: {e}"))

    confirmed = 0
    failed = 0
    for name, status, detail in results:
        print(f"[live] {name}: {status} ({detail})")
        if status == "PASS":
            confirmed += 1
        elif status == "FAIL":
            failed += 1
    ok = confirmed >= 1 and failed == 0
    print(f"[live] providers confirming: {confirmed}, failing: {failed}")
    return ok


def find_shard():
    candidates = [Path.cwd() / SHARD_REL]
    here = Path(__file__).resolve()
    # artifacts/ -> FORM-22018/ -> solutions/ -> submissions/ -> repo root
    candidates.append(here.parents[4] / SHARD_REL)
    for c in candidates:
        if c.exists():
            return c
    return None


def catalog_checks():
    shard = find_shard()
    if shard is None:
        print("[offline] catalog: FAIL (shard not found)")
        return False
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        print("[offline] catalog: FAIL (FORM-22018 not in shard)")
        return False

    checks = []
    ver = rec.get("verification") or {}
    checks.append(("tier is tier1_formal", ver.get("tier") == "tier1_formal"))
    checks.append(("adapter is exact_numeric_verifier",
                   ver.get("adapter") == "exact_numeric_verifier"))
    checks.append(("verifier pending",
                   ver.get("verifier_repo") == "verifiers/pending/form-22018"))
    checks.append(("verification object has zero pinning keys",
                   not (set(ver.keys()) & PINNING_KEYS)))
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    checks.append(("statement is boilerplate",
                   "Peer-reviewed open frontier" in statement))
    blob = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in blob]
    checks.append(("statement+criteria name no pinning term", not present))
    checks.append(("status is open", rec.get("status") == "open"))
    checks.append(("source DOI matches",
                   any(DOI in (s.get("url") or "")
                       for s in rec.get("sources") or [])))
    checks.append(("publication_year is 2014",
                   rec.get("publication_year") == EXPECTED_YEAR))

    ok = True
    for name, passed in checks:
        print(f"[offline] catalog: {'PASS' if passed else 'FAIL'} - {name}")
        ok = ok and passed
    if present:
        print(f"[offline] catalog: pinning terms found: {present}")
    return ok


def synthetic_fixtures():
    """Labeled SYNTHETIC fixtures: exact fractions, no physics claim."""
    ok = True

    # Fixture 1: same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    lenient_bar, strict_bar = Fraction(1, 2), Fraction(7, 10)
    passes_lenient = score >= lenient_bar
    passes_strict = score >= strict_bar
    control_high = Fraction(4, 5)
    control_zero = Fraction(0)
    f1 = (passes_lenient and not passes_strict
          and control_high >= lenient_bar and control_high >= strict_bar
          and not (control_zero >= lenient_bar)
          and not (control_zero >= strict_bar))
    print(f"[offline] SYNTHETIC bar-flip: score 3/5 passes 1/2={passes_lenient}, "
          f"passes 7/10={passes_strict}; controls 4/5 passes both, 0 fails both "
          f"-> {'PASS' if f1 else 'FAIL'}")
    ok = ok and f1

    # Fixture 2: target-blindness of the literal criterion. The criteria
    # demand "a formal proof" but name no target statement, so a proof of
    # an unrelated lemma satisfies the literal text exactly like a proof
    # of the intended target would.
    def literal_criterion(proof_present):
        return bool(proof_present)

    def intended_criterion(proof_present, proof_of_target):
        return bool(proof_present and proof_of_target)

    unrelated = (literal_criterion(True)
                 and not intended_criterion(True, False))
    intended = (literal_criterion(True)
                and intended_criterion(True, True))
    no_proof = (not literal_criterion(False)
                and not intended_criterion(False, False))
    f2 = unrelated and intended and no_proof
    print(f"[offline] SYNTHETIC target-blind: unrelated-lemma proof passes "
          f"literal criterion={unrelated}; intended-target proof passes "
          f"both={intended}; no-proof control fails both={no_proof} "
          f"-> {'PASS' if f2 else 'FAIL'}")
    ok = ok and f2

    # Fixture 3: rank flip under two unstated stage weightings.
    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))

    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]

    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    x_a, y_a = weighted(x, w_a), weighted(y, w_a)   # 82/10 vs 50/10
    x_b, y_b = weighted(x, w_b), weighted(y, w_b)   # 18/10 vs 50/10
    f3 = x_a > y_a and x_b < y_b
    print(f"[offline] SYNTHETIC rank-flip: weights (9,1)/10 give X={x_a} > "
          f"Y={y_a}; weights (1,9)/10 give X={x_b} < Y={y_b} "
          f"-> {'PASS' if f3 else 'FAIL'}")
    ok = ok and f3

    return ok


def main(argv):
    if "--offline" in argv:
        ok = catalog_checks() and synthetic_fixtures()
    else:
        ok = live_check()
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
