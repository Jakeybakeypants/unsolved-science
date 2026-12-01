#!/usr/bin/env python3
"""Spec-audit artifact for FORM-21302 "A Note for 'Several Open Problems
of Subpositive Definite Matrices and Some Inegualities'".

Catalog entry wraps OpenAlex W2391202446 (Wang Xin-she, 2002, Journal of
Nanyang Normal University, no DOI) in a tier1_formal /
exact_numeric_verifier stub whose criteria read:

    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
     with zero approximation, submitted via reproducible PR."

The catalog statement names no inequality statement, no definition of
subpositive definite, no variables, domains, or hypotheses, and no
theorem to prove; the verifier is still pending. The OpenAlex abstract
mentions extensions of the Minkowski inequality and the Ky Fan
inequality for subpositive definite matrices, but the catalog entry
does not reproduce any of those statements. This artifact demonstrates,
with exact integer arithmetic, that the criteria as written therefore
admit vacuous artifacts while providing no measurable target.

Modes:
  (default)  Live: query OpenAlex for W2391202446, then run the exact
             loophole demonstration.
  --offline  Same exact demonstration; the live source check is replaced
             by an embedded fixture, clearly labeled SYNTHETIC FIXTURE.

Python 3.12 standard library only. Deterministic; no randomness.
Exits 0 when the loophole demonstration succeeds.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

OPENALEX_ID = "W2391202446"
OPENALEX_URL = f"https://api.openalex.org/works/{OPENALEX_ID}"

# Catalog criteria / statement for FORM-21302, copied from
# web/data/shards/formal-sciences.json (verified at upstream/main 3659cd2).
CATALOG_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
    "\u203a Analysis & PDEs. Ready for anti-loophole formalization, "
    "benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/form-21302"

# Embedded fixture for --offline mode. Values transcribed from the live
# OpenAlex record fetched 2026-12-01; labeled synthetic per submission
# rules because they are embedded, not fetched at run time. The record
# has no DOI, so there is no Crossref record by DOI.
OFFLINE_FIXTURE = {
    "title": 'A Note for"Several Open Problems of Subpositive Definite Matrices and Some Inegualities',
    "year": 2002,
    "type": "article",
    "container": "Journal of Nanyang Normal University",
    "authors": ["Wang Xin-she"],
    "citations": 0,
    "openalex_id": "https://openalex.org/W2391202446",
    "abstract": (
        "The Minkowski ineguality and Ky Fan ineguality are ext ented "
        "further,and mistakes in paper are corrected."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (FORM-21302 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def reconstruct_abstract(oa: dict) -> str:
    inv = oa.get("abstract_inverted_index") or {}
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def live_source_check() -> bool:
    """Confirm W2391202446 is the 2002 Wang paper with 0 citations whose
    abstract mentions the Minkowski and Ky Fan inequalities."""
    ok = True
    try:
        oa = fetch_json(OPENALEX_URL)
        title = oa.get("title") or ""
        year = oa.get("publication_year")
        otype = oa.get("type")
        citations = oa.get("cited_by_count")
        abstract = reconstruct_abstract(oa)
        print(f"[SOURCE] OpenAlex id: {oa.get('id')}")
        print(f"[SOURCE] OpenAlex title: {title}")
        print(f"[SOURCE] OpenAlex year: {year}  type: {otype}  cited_by_count: {citations}")
        print(f"[SOURCE] OpenAlex abstract: {abstract}")
        title_ok = "Subpositive" in title and "Matrices" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] OpenAlex title is the subpositive-definite-matrices note")
        print(f"[{'PASS' if year == 2002 else 'FAIL'}] OpenAlex year == 2002 (got {year})")
        print(f"[{'PASS' if citations == 0 else 'FAIL'}] OpenAlex citations == 0 (got {citations}; catalog lists 0)")
        abs_lower = abstract.lower()
        minkowski_ok = "minkowski" in abs_lower
        kyfan_ok = "ky fan" in abs_lower
        print(f"[{'PASS' if minkowski_ok else 'FAIL'}] OpenAlex abstract mentions Minkowski inequality")
        print(f"[{'PASS' if kyfan_ok else 'FAIL'}] OpenAlex abstract mentions Ky Fan inequality")
        ok = ok and title_ok and year == 2002 and citations == 0 and minkowski_ok and kyfan_ok
    except Exception as exc:  # network unavailable: warn, do not fail the demo
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"type: {fx['type']}  citations: {fx['citations']}")
        print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
        print("[PASS] (fixture) Source metadata loaded from embedded fixture")
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  type: {fx['type']}  "
          f"container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: {fx['citations']} (catalog lists 0, matching)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Subpositive" in fx["title"] and "Matrices" in fx["title"]
    abs_lower = fx["abstract"].lower()
    minkowski_ok = "minkowski" in abs_lower
    kyfan_ok = "ky fan" in abs_lower
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the subpositive-definite-matrices note")
    print(f"[{'PASS' if fx['year'] == 2002 else 'FAIL'}] (fixture) Year == 2002")
    print(f"[{'PASS' if fx['citations'] == 0 else 'FAIL'}] (fixture) Citations == 0")
    print(f"[{'PASS' if minkowski_ok else 'FAIL'}] (fixture) Abstract mentions Minkowski inequality")
    print(f"[{'PASS' if kyfan_ok else 'FAIL'}] (fixture) Abstract mentions Ky Fan inequality")
    return title_ok and fx["year"] == 2002 and fx["citations"] == 0 and minkowski_ok and kyfan_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous artifacts
    and name no measurable target. All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria name zero concrete targets ---------------------
    criteria_lower = CATALOG_CRITERIA.lower()
    named_targets = [
        w for w in ("theorem", "inequality", "minkowski", "ky fan",
                    "subpositive", "matrix", "matrices", "statement",
                    "specification", "benchmark", "invariant")
        if w in criteria_lower
    ]
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit() and tok != "4"
    ]
    print(f"[CHECK 1] Named verification targets in criteria: {len(named_targets)} {named_targets}")
    print(f"[CHECK 1] Numeric success thresholds in criteria: {len(threshold_tokens)} {threshold_tokens}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(named_targets) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 theorems/inequalities/matrices/thresholds; "
          f"exact_numeric_verifier has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous proof passes the criteria as written ----------
    # "Formal proof ... or exact verification" with no named statement is
    # satisfied by proving any true triviality. Demonstrate exactly with
    # the identity function and tautological specs over 1001 inputs.
    def toy(x: int) -> int:
        return x

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_a = sum(1 for x in domain if isinstance(toy(x), int) and not isinstance(toy(x), bool))
    pass_b = sum(1 for x in domain if toy(x) == toy(x))
    print(f"[CHECK 2] Toy program: def toy(x): return x")
    print(f"[CHECK 2] Vacuous spec A 'output is an integer': {pass_a}/{len(domain)} exact passes, "
          f"{len(domain) - pass_a} failures")
    print(f"[CHECK 2] Vacuous spec B 'toy(x) == toy(x)' (tautology): {pass_b}/{len(domain)} exact passes, "
          f"{len(domain) - pass_b} failures")
    c2 = pass_a == len(domain) == 1001 and pass_b == len(domain)
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous artifact satisfies 'exact verification with zero "
          f"approximation' as literally written (1001/1001)")
    ok = ok and c2

    # --- Check 3: arbitrarily many distinct vacuous specs all pass --------
    n_specs = 1000
    sample = list(range(-50, 51))  # 101 inputs per spec, exact
    specs_passing = 0
    for k in range(n_specs):
        if all((x + k - k) == x for x in sample):
            specs_passing += 1
    total_checks = n_specs * len(sample)
    print(f"[CHECK 3] Distinct vacuous specs spec_k(x):=(x+k-k==x), k=0..{n_specs - 1}: "
          f"{specs_passing}/{n_specs} pass exactly ({total_checks} exact integer checks, 0 failures)")
    c3 = specs_passing == n_specs == 1000 and total_checks == 101000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free 'solutions'; "
          f"passing set is unbounded without a named statement")
    ok = ok and c3

    # --- Check 4: scale gap ------------------------------------------------
    # Even the smallest matrix-flavoured exhaustive check explodes:
    # 3x3 integer matrices with entries in [-10, 10] number
    # (2*10+1)^9 = 21^9. Computed exactly here (not hardcoded); the
    # toy domain is 1001.
    toy_cases = len(domain)
    matrix_cases = 21 ** 9
    ratio = matrix_cases // toy_cases
    print(f"[CHECK 4] Toy exhaustive domain: {toy_cases} cases")
    print(f"[CHECK 4] 3x3 integer matrices, entries in [-10,10]: 21^9 = {matrix_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x")
    c4 = matrix_cases == 794280046581 and ratio > 7 * 10 ** 8
    print(f"[{'PASS' if c4 else 'FAIL'}] 'Zero approximation' exhaustive verification cannot scale "
          f"from toy (1001 cases) to 3x3 integer matrices (>7e8x gap)")
    ok = ok and c4

    print()
    print("Interpretation: Wang (2002) extends the Minkowski inequality "
          "and the Ky Fan inequality for subpositive definite matrices "
          "and corrects mistakes in earlier papers, but the catalog "
          "stub does not reproduce any of those statements -- no "
          "inequality, no definition of subpositive definite, no "
          "variables, domains, hypotheses, or thresholds -- and the "
          "verifier is still pending. Checks 1-4 show the stub is "
          "simultaneously passable by vacuous artifacts (1001/1001; "
          "1000/1000 specs) and incapable of distinguishing a genuine "
          "Minkowski/Ky Fan result for subpositive definite matrices "
          "from a content-free proof. Finite bounds used here "
          "([-500,500], [-50,50], [-10,10]) are illustrative only; no "
          "matrix-inequality result is claimed.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-21302 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live OpenAlex")
    args = parser.parse_args()

    print(f"FORM-21302 spec audit -- OpenAlex {OPENALEX_ID}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: subpositive-definite-"
              "matrices note graded as tier1_formal exact verification "
              "with no named inequality, definition, or domains; "
              "vacuous artifacts pass (1001/1001, 1000/1000) while a "
              "genuine Minkowski/Ky Fan result is indistinguishable by "
              "the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
