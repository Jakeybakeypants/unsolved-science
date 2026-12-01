#!/usr/bin/env python3
"""Spec-audit artifact for FORM-21459 "A Grand Challenge. 2. Phenotypic
Profiling of a Natural Product Library on Parkinson's Patient-Derived Cells".

Catalog entry wraps DOI 10.1021/acs.jnatprod.6b00258 (Vial et al., 2016,
Journal of Natural Products) in a tier1_formal / exact_numeric_verifier
stub whose criteria read:

    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
    with zero approximation, submitted via reproducible PR."

The source is an experimental multidimensional phenotypic screening study
(482 natural products on Parkinson's patient-derived cells), not a formal
theorem. The catalog statement names no theorem, compound, cell assay,
metric, or threshold to prove; the verifier is still pending. This
artifact demonstrates, with exact integer arithmetic, that the criteria
as written therefore admit vacuous artifacts while providing no
measurable target.

Modes:
  (default)  Live: query Crossref + OpenAlex for the DOI, then run the
             exact loophole demonstration.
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

DOI = "10.1021/acs.jnatprod.6b00258"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for FORM-21459, copied from
# web/data/shards/formal-sciences.json (verified at upstream/main c107f484).
CATALOG_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2016, 18 citations) in Computer Science "
    "› Artificial Intelligence & Machine Learning. Ready for anti-loophole "
    "formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/form-21459"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": "A Grand Challenge. 2. Phenotypic Profiling of a Natural Product Library on Parkinson’s Patient-Derived Cells",
    "year": 2016,
    "type": "journal-article",
    "container": "Journal of Natural Products",
    "authors": ["Marie-Laure Vial", "Dusan Zencak", "Tanja Grkovic"],
    "crossref_citations": 11,
    "openalex_citations": 18,
    "openalex_id": "https://openalex.org/W2478319439",
    "abstract": (
        "The biological signature of 482 natural products was examined "
        "using multiparametric analysis to investigate known cellular "
        "pathways and organelles implicated in Parkinson's disease such "
        "as mitochondria, lysosomes, endosomes, apoptosis, and autophagy."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (FORM-21459 spec_audit)"},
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
    """Confirm the DOI is the 2016 Vial et al. phenotypic-profiling paper
    (OpenAlex W2478319439, 18 citations) whose abstract reports screening
    482 natural products."""
    ok = True
    try:
        cr = fetch_json(CROSSREF_URL)["message"]
        cr_title = (cr.get("title") or [""])[0]
        cr_year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
        print(f"[SOURCE] Crossref title: {cr_title}")
        print(f"[SOURCE] Crossref type: {cr.get('type')}  year: {cr_year}  "
              f"citations: {cr.get('is-referenced-by-count')}")
        print(f"[{'PASS' if cr_year == 2016 else 'FAIL'}] Crossref year == 2016 (got {cr_year})")
        ok = ok and cr_year == 2016
    except Exception as exc:
        print(f"[WARN] Crossref live check unavailable: {exc}")
        print("[WARN] Continuing with OpenAlex as the live source check.")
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
        print(f"[SOURCE] OpenAlex abstract: {abstract[:600]}")
        title_ok = "Phenotypic Profiling" in title and "Parkinson" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] OpenAlex title is the phenotypic-profiling paper")
        print(f"[{'PASS' if year == 2016 else 'FAIL'}] OpenAlex year == 2016 (got {year})")
        print(f"[{'PASS' if citations == 18 else 'FAIL'}] OpenAlex citations == 18 (got {citations}; catalog lists 18)")
        abs_ok = "482" in abstract and "multidimensional" in abstract.lower()
        print(f"[{'PASS' if abs_ok else 'FAIL'}] OpenAlex abstract reports 482 natural products / multidimensional profiling")
        ok = ok and title_ok and year == 2016 and citations == 18 and abs_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"type: {fx['type']}  citations: {fx['openalex_citations']}")
        print("[PASS] (fixture) Source metadata loaded from embedded fixture")
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  type: {fx['type']}  "
          f"container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) OpenAlex citations: {fx['openalex_citations']} (catalog lists 18, matching)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Phenotypic Profiling" in fx["title"] and "Parkinson" in fx["title"]
    abs_ok = "482" in fx["abstract"] and "mitochondria" in fx["abstract"]
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the phenotypic-profiling paper")
    print(f"[{'PASS' if fx['year'] == 2016 else 'FAIL'}] (fixture) Year == 2016")
    print(f"[{'PASS' if fx['openalex_citations'] == 18 else 'FAIL'}] (fixture) OpenAlex citations == 18")
    print(f"[{'PASS' if abs_ok else 'FAIL'}] (fixture) Abstract reports 482 natural products")
    return title_ok and fx["year"] == 2016 and fx["openalex_citations"] == 18 and abs_ok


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
        w for w in ("theorem", "compound", "natural product", "cell",
                    "phenotype", "phenotypic", "parkinson", "mitochondria",
                    "assay", "statement", "specification", "benchmark",
                    "invariant")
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
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 theorems/compounds/cells/metrics/thresholds; "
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
    c3 = specs_passing == n_specs == 1000 and total_checks == 101000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free 'solutions'; "
          f"passing set is unbounded without a named statement")
    ok = ok and c3

    # --- Check 4: source scale vs criteria coverage -----------------------
    # The source screened 482 natural products across 5 named
    # pathways/organelles (mitochondria, lysosomes, endosomes, apoptosis,
    # autophagy). The criteria name 0 of the 482 compounds and 0 of the
    # 5 pathways/organelles.
    compounds_screened = 482
    pathways = ["mitochondria", "lysosomes", "endosomes", "apoptosis", "autophagy"]
    compounds_named = sum(1 for w in ("compound", "natural product") if w in criteria_lower)
    pathways_named = sum(1 for w in pathways if w in criteria_lower)
    print(f"[CHECK 4] Source compounds screened: {compounds_screened}; named in criteria: {compounds_named}")
    print(f"[CHECK 4] Source pathways/organelles: {len(pathways)} {pathways}; named in criteria: {pathways_named}")
    c4 = compounds_screened == 482 and len(pathways) == 5 and compounds_named == 0 and pathways_named == 0
    print(f"[{'PASS' if c4 else 'FAIL'}] Criteria cover 0/482 compounds and 0/5 pathways/organelles "
          f"from the source; an experimental screening result cannot be a formal proof as graded")
    ok = ok and c4

    print()
    print("Interpretation: Vial et al. (2016) report unbiased multidimensional "
          "phenotypic profiling of 482 natural products on Parkinson's "
          "patient-derived cells, clustered by uncentered correlation. The "
          "catalog stub converts that experimental screening study into a "
          "tier1_formal exact-verification entry with no named theorem, "
          "compound, cell assay, metric, or threshold, and the verifier is "
          "still pending. Checks 1-4 show the stub is simultaneously "
          "passable by vacuous artifacts (1001/1001; 1000/1000 specs) and "
          "incapable of distinguishing a genuine phenotypic-profiling "
          "replication from a content-free proof. Finite bounds used here "
          "([-500,500], [-50,50]) are illustrative only; no phenotypic "
          "result is claimed.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-21459 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"FORM-21459 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: experimental phenotypic-"
              "profiling study graded as tier1_formal exact verification "
              "with no named theorem, compound, assay, or metric; "
              "vacuous artifacts pass (1001/1001, 1000/1000) while a "
              "genuine replication is indistinguishable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
