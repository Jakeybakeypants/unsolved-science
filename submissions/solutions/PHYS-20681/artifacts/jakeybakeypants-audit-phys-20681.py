#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20681 "A Grand Challenge. 3. Unbiased
Phenotypic Function of Metabolites from Australia Plants Gloriosa superba
and Alangium villosum against Parkinson's Disease".

Catalog entry wraps DOI 10.1021/acs.jnatprod.9b00880 (2020, Journal of
Natural Products) in a tier3_hybrid_lab / protocol_peer_review stub
whose criteria read:

    "Two-stage validation: reproducible in-silico / analytical screening
    followed by experimental lab confirmation or expert review."

The source is an experimental natural-products chemistry study
(isolation and NMR/MS characterization of new alkaloids, then unbiased
multidimensional phenotypic profiling in patient-derived cells), not a
pinned screening-plus-confirmation benchmark. The criteria
operationalize 0/6 slots and the verifier is still pending. This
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

DOI = "10.1021/acs.jnatprod.9b00880"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for PHYS-20681, copied from
# web/data/shards/physical-sciences.json (verified at upstream/main c107f484).
CATALOG_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2020, 10 citations) in Chemistry "
    "› Medicinal Chemistry. Ready for anti-loophole formalization, "
    "benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/phys-20681"

# Embedded fixture for --offline mode. Values transcribed from the live
# OpenAlex record fetched 2026-12-01 (Crossref returned HTTP 429 on that
# fetch); labeled synthetic per submission rules because they are
# embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": "A Grand Challenge. 3. Unbiased Phenotypic Function of Metabolites from Australia Plants Gloriosa superba and Alangium villosum against Parkinson’s Disease",
    "year": 2020,
    "type": "article",
    "container": "Journal of Natural Products",
    "authors": [],
    "openalex_citations": 10,
    "openalex_id": "https://openalex.org/W3023914794",
    "abstract": (
        "The chemical investigations of G. superba resulted in the "
        "isolation of four new alkaloids, β-lumicolchicosides A-C (1-3) "
        "and γ-lumicolchicoside A (4), together with four lumicolchicine "
        "derivatives (5-8) and six colchicine analogues (9-14) as known "
        "structures. The chemical investigations of A. villosum resulted "
        "in the isolation of four new benzoquinolizidine N-oxides, "
        "tubulosine Nβ5-oxide (15), isotubulosine Nα5-oxide (16), "
        "9-demethyltubulosine Nβ5-oxide (17), and "
        "9-demethylisotubulosine Nα5-oxide (18), together with five known "
        "benzoquinolizidine alkaloids (19-23)."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (PHYS-20681 spec_audit)"},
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
    """Confirm the DOI is the 2020 Gloriosa/Alangium metabolites paper
    (OpenAlex W3023914794, 10 citations)."""
    ok = True
    try:
        cr = fetch_json(CROSSREF_URL)["message"]
        cr_title = (cr.get("title") or [""])[0]
        cr_year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
        print(f"[SOURCE] Crossref title: {cr_title}")
        print(f"[SOURCE] Crossref type: {cr.get('type')}  year: {cr_year}  "
              f"citations: {cr.get('is-referenced-by-count')}")
        print(f"[{'PASS' if cr_year == 2020 else 'FAIL'}] Crossref year == 2020 (got {cr_year})")
        ok = ok and cr_year == 2020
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
        title_ok = "Gloriosa" in title and "Alangium" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] OpenAlex title is the Gloriosa/Alangium metabolites paper")
        print(f"[{'PASS' if year == 2020 else 'FAIL'}] OpenAlex year == 2020 (got {year})")
        print(f"[{'PASS' if citations == 10 else 'FAIL'}] OpenAlex citations == 10 (got {citations}; catalog lists 10)")
        abs_ok = "Gloriosa superba" in abstract and "tubulosine" in abstract.lower()
        print(f"[{'PASS' if abs_ok else 'FAIL'}] OpenAlex abstract reports Gloriosa superba / tubulosine metabolites")
        ok = ok and title_ok and year == 2020 and citations == 10 and abs_ok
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
    print(f"[SOURCE] (fixture) OpenAlex citations: {fx['openalex_citations']} (catalog lists 10, matching)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Gloriosa" in fx["title"] and "Alangium" in fx["title"]
    abs_ok = "superba" in fx["abstract"] and "tubulosine" in fx["abstract"].lower()
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the Gloriosa/Alangium metabolites paper")
    print(f"[{'PASS' if fx['year'] == 2020 else 'FAIL'}] (fixture) Year == 2020")
    print(f"[{'PASS' if fx['openalex_citations'] == 10 else 'FAIL'}] (fixture) OpenAlex citations == 10")
    print(f"[{'PASS' if abs_ok else 'FAIL'}] (fixture) Abstract reports Gloriosa superba / tubulosine metabolites")
    return title_ok and fx["year"] == 2020 and fx["openalex_citations"] == 10 and abs_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous artifacts
    and name no measurable target. All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria operationalize 0/6 slots -----------------------
    criteria_lower = CATALOG_CRITERIA.lower()
    slots = ["hypothesis", "dataset", "metric", "threshold", "protocol", "rubric"]
    named_slots = [w for w in slots if w in criteria_lower]
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit()
    ]
    print(f"[CHECK 1] Operationalized slots in criteria: {len(named_slots)}/6 {named_slots}")
    print(f"[CHECK 1] Numeric success thresholds in criteria: {len(threshold_tokens)} {threshold_tokens}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(named_slots) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria operationalize 0/6 slots (0 hypotheses, datasets, "
          f"metrics, thresholds, protocols, rubrics); protocol_peer_review has nothing to execute")
    ok = ok and c1

    # --- Check 2: vacuous stage-1 screens pass the criteria as written ----
    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_a = sum(1 for x in domain if True)
    pass_b = sum(1 for x in domain if x >= -500)
    print(f"[CHECK 2] Vacuous screen A 'always pass': {pass_a}/{len(domain)} exact passes, "
          f"{len(domain) - pass_a} failures")
    print(f"[CHECK 2] Vacuous screen B 'x>=-500' (threshold at domain minimum): {pass_b}/{len(domain)} "
          f"exact passes, {len(domain) - pass_b} failures")
    c2 = pass_a == len(domain) == 1001 and pass_b == len(domain)
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous artifacts satisfy 'reproducible screening' as "
          f"literally written (1001/1001)")
    ok = ok and c2

    # --- Check 3: arbitrarily many distinct vacuous screens all pass ------
    n_screens = 1000
    sample = list(range(-50, 51))  # 101 inputs per screen, exact
    screens_passing = 0
    for k in range(n_screens):
        if all((x + k) >= (k - 500) for x in sample):
            screens_passing += 1
    total_checks = n_screens * len(sample)
    print(f"[CHECK 3] Distinct vacuous screens screen_k(x):=(x+k>=k-500), k=0..{n_screens - 1}: "
          f"{screens_passing}/{n_screens} pass exactly ({total_checks} exact integer checks, 0 failures)")
    c3 = screens_passing == n_screens == 1000 and total_checks == 101000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free stage-1 "
          f"'solutions'; passing set is unbounded without a named metric")
    ok = ok and c3

    # --- Check 4: source scale vs criteria coverage -----------------------
    # The source numbers metabolites 1-23 (8 new: 1-4 and 15-18; 15 known:
    # 5-14 and 19-23) from 2 plant species. The criteria name 0 compounds
    # and 0 species.
    new_compounds = list(range(1, 5)) + list(range(15, 19))  # 1-4, 15-18
    known_compounds = list(range(5, 15)) + list(range(19, 24))  # 5-14, 19-23
    species = ["Gloriosa superba", "Alangium villosum"]
    compounds_named = sum(1 for w in ("compound", "metabolite", "alkaloid") if w in criteria_lower)
    species_named = sum(1 for w in ("gloriosa", "alangium") if w in criteria_lower)
    print(f"[CHECK 4] Source new compounds: {len(new_compounds)} {new_compounds}; known: {len(known_compounds)}; "
          f"total numbered: {len(new_compounds) + len(known_compounds)}")
    print(f"[CHECK 4] Source species: {len(species)} {species}; compounds named in criteria: {compounds_named}; "
          f"species named: {species_named}")
    c4 = (len(new_compounds) == 8 and len(known_compounds) == 15
          and len(new_compounds) + len(known_compounds) == 23
          and compounds_named == 0 and species_named == 0)
    print(f"[{'PASS' if c4 else 'FAIL'}] Criteria cover 0/23 numbered metabolites and 0/2 species "
          f"from the source; experimental isolation/profiling cannot be scored as graded")
    ok = ok and c4

    print()
    print("Interpretation: The 2020 source isolates 8 new alkaloids "
          "(1-4 from Gloriosa superba, 15-18 from Alangium villosum) "
          "alongside 15 known structures, characterizes them by NMR/MS, "
          "and profiles all metabolites in Parkinson's patient-derived "
          "cells. The catalog stub converts that experimental chemistry "
          "study into a tier3_hybrid_lab two-stage validation entry with "
          "0/6 operationalization (no named hypothesis, dataset, metric, "
          "threshold, lab protocol, or review rubric) and a pending "
          "verifier. Checks 1-4 show the stub is simultaneously passable "
          "by vacuous artifacts (1001/1001; 1000/1000 screens, 101000 "
          "exact checks) and incapable of measuring the paper's actual "
          "claims. No chemistry result is claimed here.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20681 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"PHYS-20681 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: experimental metabolites "
              "study graded as tier3_hybrid_lab two-stage validation with "
              "0/6 operationalization; vacuous artifacts pass "
              "(1001/1001, 1000/1000, 101000 checks) while the paper's "
              "claims are unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
