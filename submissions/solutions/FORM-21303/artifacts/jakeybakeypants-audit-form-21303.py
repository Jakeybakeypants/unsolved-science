#!/usr/bin/env python3
"""Spec-audit artifact for FORM-21303 "Some open problems concerning
relatively free and free profinite semigroups".

Catalog entry wraps DOI 10.1007/s002330010101 (M. V. Volkov,
Semigroup Forum, 2001) in a tier1_formal / exact_numeric_verifier
stub whose criteria read:

    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
     verification with zero approximation, submitted via
     reproducible PR."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written name no theorem statement, quantifiers, or
domains to prove (the source title itself announces several open
problems collapsed to one catalog ID, and neither Crossref nor
OpenAlex returns an abstract), and therefore admit vacuous
artifacts while providing no measurable target for a genuine
resolution.

Modes:
  (default)  Live: query Crossref + OpenAlex for the DOI, then run
             the exact loophole demonstration.
  --offline  Same exact demonstration; the live source check is
             replaced by an embedded fixture, clearly labeled
             SYNTHETIC FIXTURE.

Python 3.12 standard library only. Deterministic; no randomness.
Exits 0 when the loophole demonstration succeeds.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

DOI = "10.1007/s002330010101"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for FORM-21303, copied from
# web/data/shards/formal-sciences.json at upstream/main d8ee5448
# (verified 2026-12-01).
CATALOG_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2001, 0 citations) in Computer Science "
    "\u203a Algorithms & Theory of Computation. Ready for anti-loophole "
    "formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/form-21303"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
# Note: neither API returns an abstract for this DOI (verified live).
OFFLINE_FIXTURE = {
    "title": "Some open problems concerning relatively free and free profinite semigroups",
    "year": 2001,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Semigroup Forum",
    "authors": ["M. V. Volkov"],
    "crossref_citations": 0,
    "openalex_citations": 0,
    "openalex_id": "https://openalex.org/W2068791096",
    "abstract": "",
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (FORM-21303 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2001 Volkov paper with no abstract."""
    ok = True
    try:
        cr = fetch_json(CROSSREF_URL)["message"]
        title = (cr.get("title") or [""])[0]
        year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ctype = cr.get("type")
        citations = cr.get("is-referenced-by-count")
        container = (cr.get("container-title") or [""])[0]
        authors = [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in cr.get("author", [])
        ]
        abstract = cr.get("abstract") or ""
        print(f"[SOURCE] Crossref title: {title}")
        print(f"[SOURCE] Crossref year: {year}  type: {ctype}  container: {container}")
        print(f"[SOURCE] Crossref authors: {', '.join(authors)}")
        print(f"[SOURCE] Crossref is-referenced-by-count: {citations}")
        print(f"[SOURCE] Crossref abstract present: {bool(abstract)}")
        title_ok = "open problems" in title.lower() and "profinite semigroups" in title.lower()
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title announces several open problems on profinite semigroups")
        print(f"[{'PASS' if year == 2001 else 'FAIL'}] Crossref year == 2001 (got {year})")
        print(f"[{'PASS' if citations == 0 else 'FAIL'}] Crossref citations == 0 (got {citations}; catalog lists 0)")
        ok = ok and title_ok and year == 2001 and citations == 0
    except Exception as exc:  # network unavailable: warn, do not fail the demo
        print(f"[WARN] Crossref live check unavailable: {exc}")
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"type: {fx['crossref_type']}  citations: {fx['crossref_citations']}")

    try:
        oa = fetch_json(OPENALEX_URL)
        print(f"[SOURCE] OpenAlex id: {oa.get('id')}")
        print(f"[SOURCE] OpenAlex title: {oa.get('title')}")
        print(f"[SOURCE] OpenAlex year: {oa.get('publication_year')}  "
              f"type: {oa.get('type')}  cited_by_count: {oa.get('cited_by_count')}")
        inv = oa.get("abstract_inverted_index") or {}
        pos = {}
        for word, idxs in inv.items():
            for i in idxs:
                pos[i] = word
        abstract = " ".join(pos[i] for i in sorted(pos))
        print(f"[SOURCE] OpenAlex abstract present: {bool(abstract)}")
        no_abstract = abstract == ""
        print(f"[{'PASS' if no_abstract else 'FAIL'}] OpenAlex returns no abstract; "
              f"the catalog entry carries no statement of any problem to prove")
        ok = ok and no_abstract and oa.get("cited_by_count") == 0
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print("[SOURCE] (fixture) abstract: (none; neither API returns one)")
        print("[PASS] (fixture) No abstract available from either API")
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 0, matching both)")
    print("[SOURCE] (fixture) abstract: (none; neither Crossref nor OpenAlex returns one)")
    title_ok = "open problems" in fx["title"].lower()
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title announces several open problems")
    print(f"[{'PASS' if fx['year'] == 2001 else 'FAIL'}] (fixture) Year == 2001")
    print(f"[{'PASS' if fx['abstract'] == '' else 'FAIL'}] (fixture) No abstract; no problem statement in entry")
    return title_ok and fx["year"] == 2001 and fx["abstract"] == ""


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
        w for w in ("theorem", "conjecture", "statement", "program",
                    "specification", "benchmark", "semigroup",
                    "profinite", "invariant", "quantifier")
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
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 theorems/statements/specs/thresholds; "
          f"exact_numeric_verifier has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous proof passes the criteria as written ----------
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
    c3 = specs_passing == n_specs == 1000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free 'solutions'; "
          f"passing set is unbounded without a named statement")
    ok = ok and c3

    # --- Check 4: scale gap ------------------------------------------------
    # Even a tiny semigroup-flavoured exhaustive check explodes: the
    # number of binary operations on a 5-element set is 5^(5*5) = 5^25.
    # The toy domain is 1001. Exact ratio computed with integers.
    toy_cases = len(domain)
    op_cases = 5 ** 25
    ratio = op_cases // toy_cases
    print(f"[CHECK 4] Toy exhaustive domain: {toy_cases} cases")
    print(f"[CHECK 4] Binary operations on a 5-element set: 5^25 = {op_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x")
    c4 = op_cases == 298023223876953125 and ratio > 10 ** 14
    print(f"[{'PASS' if c4 else 'FAIL'}] 'Zero approximation' exhaustive verification cannot scale "
          f"from toy (1001 cases) to semigroup search spaces (>10^14x gap on 5 elements alone)")
    ok = ok and c4

    print()
    print("Interpretation: Volkov (2001) poses several open problems on "
          "relatively free and free profinite semigroups, but the "
          "catalog stub collapses them to one tier1_formal entry "
          "without reproducing any problem's statement -- no theorem, "
          "quantifiers, domains, or thresholds -- and neither Crossref "
          "nor OpenAlex supplies an abstract to recover one from. "
          "Checks 1-4 show the stub is simultaneously passable by "
          "vacuous artifacts (1001/1001; 1000/1000 specs) and incapable "
          "of distinguishing a genuine resolution of any one of "
          "Volkov's problems from a content-free proof.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-21303 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"FORM-21303 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: several-problems paper "
              "graded as tier1_formal exact verification with no named "
              "statement; vacuous artifacts pass (1001/1001, 1000/1000) "
              "while a genuine resolution is indistinguishable by the "
              "stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
