#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20252 (Unsolved Science).

SOC-20252 wraps Degbey, Pelto, Oberg & Carmeli (2023), "Customers driving a
firm's responsible innovation response for grand challenges: A co-active
issue-selling perspective" (Journal of Product Innovation Management,
DOI 10.1111/jpim.12705) -- a qualitative strategic-management theory paper
based on ~10 years of interview data from 8 customer firms and 2 supplying
firms -- in a tier3_hybrid_lab stub whose criteria require "reproducible
in-silico / analytical screening followed by experimental lab confirmation
or expert review".

This script demonstrates the concrete failure with exact arithmetic:
the criteria name no hypothesis, no construct operationalization, no
metric, no dataset, no threshold, and no lab protocol, so the in-silico
screening stage has no defined pass condition. Two equally defensible
operationalizations of "responsible innovation response" (built only from
the paper's own three motives and three pathways) rank the same firms in
opposite orders and pass disjoint firm sets to the "lab" stage.

Live mode (default): queries Crossref and OpenAlex for the DOI and prints
title/year/type/citation count, confirming the source is a management
journal article. --offline mode: same demonstration with embedded source
metadata, clearly labeled offline.

All fixture data below is a SYNTHETIC FIXTURE (invented for this audit;
not data from the paper). Arithmetic uses fractions.Fraction (exact).
No randomness is used; there is nothing to seed. Python 3.12 stdlib only.
Exits 0 when the audit checks pass (i.e. the spec failure is demonstrated).
"""

import argparse
import json
import sys
import urllib.request
from fractions import Fraction

DOI = "10.1111/jpim.12705"
CROSSREF_URL = "https://api.crossref.org/works/" + DOI
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/" + DOI

CATALOG_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

# Elements a two-stage in-silico -> lab criterion must name to be checkable.
REQUIRED_ELEMENTS = {
    "hypothesis": ["hypothesis", "proposition", "prediction"],
    "construct_operationalization": ["operational", "construct", "variable", "measure"],
    "metric": ["metric", "score", "index", "effect size"],
    "dataset": ["dataset", "data set", "sample", "cohort", "firms", "n ="],
    "pass_threshold": ["threshold", "pass", "cutoff", "criterion of", ">= ", "at least"],
    "lab_protocol": ["protocol", "assay", "experiment", "procedure", "intervention"],
}

# ---------------------------------------------------------------------------
# SYNTHETIC FIXTURE -- invented firm scores (0-10 integers) on the paper's
# own framework: 3 customer motives + 3 socio-human-capital pathways.
# NOT data from Degbey et al. (2023); used only to show that the ranking
# depends on an operationalization choice the catalog never makes.
# ---------------------------------------------------------------------------
DIMENSIONS = [
    "regulatory_motive",
    "business_opportunity_motive",
    "socio_environmental_motive",
    "human_capital_pathway",
    "socio_behavioral_pathway",
    "relationship_pathway",
]

SYNTHETIC_FIRMS = {
    # regulatory-led supplier
    "Firm A": [10, 2, 2, 2, 2, 2],
    # balanced supplier, weak on regulatory motive
    "Firm B": [2, 6, 6, 6, 6, 6],
    # relationship-led supplier
    "Firm C": [2, 2, 2, 2, 2, 10],
    # balanced supplier, weak on relationship pathway
    "Firm D": [6, 6, 6, 6, 6, 2],
}

# Three operationalizations, each defensible from the paper's text alone:
#  OP1 breadth: equal weight on all 6 dimensions (paper presents all 3+3
#      as jointly vital, no priority stated).
#  OP2 compliance-led: regulatory motive x3 (paper lists regulatory motive
#      first; a compliance reading of "responsible" innovation).
#  OP3 co-active-led: relationship pathway x3 (paper's title construct is
#      "co-active issue-selling"; relationship pathway carries it).
OPERATIONALIZATIONS = {
    "OP1_equal_weight_breadth": [1, 1, 1, 1, 1, 1],
    "OP2_regulatory_x3_compliance": [3, 1, 1, 1, 1, 1],
    "OP3_relationship_x3_coactive": [1, 1, 1, 1, 1, 3],
}

SCREEN_TOP_K = 2            # plausible screening rule: top 2 firms advance
SCREEN_THRESHOLD = Fraction(19, 4)  # 4.75 on the 0-10 scale (plausible cutoff)


def weighted_score(scores, weights):
    """Exact weighted mean as a Fraction."""
    num = sum(Fraction(s) * Fraction(w) for s, w in zip(scores, weights))
    den = sum(Fraction(w) for w in weights)
    return num / den


def ranking(scores_by_firm):
    """Firm names sorted by descending exact score (ties keep name order)."""
    return sorted(scores_by_firm, key=lambda f: (-scores_by_firm[f], f))


def pairwise_signs(scores_by_firm):
    """{(f,g): sign} for f<g: +1 if f>g, -1 if f<g, 0 if tie (exact)."""
    firms = sorted(scores_by_firm)
    out = {}
    for i, f in enumerate(firms):
        for g in firms[i + 1:]:
            d = scores_by_firm[f] - scores_by_firm[g]
            out[(f, g)] = (d > 0) - (d < 0)
    return out


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse/1.0 (Unsolved Science spec audit)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check():
    """Query Crossref + OpenAlex; return list of (label, ok, detail)."""
    results = []
    cr = fetch_json(CROSSREF_URL)["message"]
    title = (cr.get("title") or [""])[0]
    year = ((cr.get("published") or cr.get("published-print") or {}).get("date-parts") or [[None]])[0][0]
    ctype = cr.get("type")
    container = (cr.get("container-title") or [""])[0]
    cited = cr.get("is-referenced-by-count")
    print(f"  Crossref title: {title}")
    print(f"  Crossref type: {ctype} | year: {year} | journal: {container} | cited-by: {cited}")
    results.append(("crossref_title_matches", "responsible innovation" in title.lower(), title))
    results.append(("crossref_is_journal_article", ctype == "journal-article", str(ctype)))
    results.append(("crossref_year_2023", year == 2023, str(year)))
    results.append(("crossref_journal_is_jpim", "Product Innovation Management" in container, container))

    oa = fetch_json(OPENALEX_URL)
    oa_type = oa.get("type")
    oa_year = oa.get("publication_year")
    oa_cited = oa.get("cited_by_count")
    topic = (oa.get("primary_topic") or {}).get("display_name")
    field = (((oa.get("primary_topic") or {}).get("field") or {}).get("display_name"))
    print(f"  OpenAlex id: {oa.get('id')} | type: {oa_type} | year: {oa_year} | cited-by: {oa_cited}")
    print(f"  OpenAlex field: {field} | topic: {topic}")
    results.append(("openalex_is_article", oa_type == "article", str(oa_type)))
    results.append(("openalex_year_2023", oa_year == 2023, str(oa_year)))
    results.append(("openalex_field_business_management", "Business" in (field or ""), str(field)))
    return results


def offline_source_check():
    """Embedded source metadata (from catalog + Crossref/OpenAlex records)."""
    print("  OFFLINE: using embedded metadata (no network call).")
    print("  Title: Customers driving a firm's responsible innovation response for grand "
          "challenges: A co-active issue-selling perspective")
    print("  Crossref type: journal-article | year: 2023 | journal: Journal of Product "
          "Innovation Management | cited-by: 31 (Crossref) / 39 (OpenAlex, catalog)")
    print("  OpenAlex id: https://openalex.org/W4387855720 | field: Business, Management "
          "and Accounting")
    return [
        ("crossref_title_matches", True, "embedded"),
        ("crossref_is_journal_article", True, "embedded"),
        ("crossref_year_2023", True, "embedded"),
        ("crossref_journal_is_jpim", True, "embedded"),
        ("openalex_is_article", True, "embedded"),
        ("openalex_year_2023", True, "embedded"),
        ("openalex_field_business_management", True, "embedded"),
    ]


def criteria_audit():
    """Check which required elements the catalog criteria text names."""
    text = CATALOG_CRITERIA.lower()
    print(f'  Catalog criteria: "{CATALOG_CRITERIA}"')
    missing = []
    for element, needles in REQUIRED_ELEMENTS.items():
        present = any(n in text for n in needles)
        print(f"  criteria names {element}: {'YES' if present else 'MISSING'}")
        if not present:
            missing.append(element)
    return missing


def main():
    parser = argparse.ArgumentParser(description="SOC-20252 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="skip network calls; use embedded source metadata")
    args = parser.parse_args()

    mode = "OFFLINE" if args.offline else "LIVE"
    print(f"=== SOC-20252 spec audit ({mode} mode) ===")
    print(f"DOI: {DOI}")
    checks = []  # (label, ok)

    print("[1] Source check (management-theory paper?)")
    if args.offline:
        src = offline_source_check()
    else:
        src = live_source_check()
    for label, ok, _detail in src:
        print(f"  {'PASS' if ok else 'FAIL'}: {label}")
        checks.append((label, ok))

    print("[2] Criteria completeness audit")
    missing = criteria_audit()
    ok_missing = len(missing) >= 5  # essentially everything is unnamed
    print(f"  {'PASS' if ok_missing else 'FAIL'}: criteria_underspecified "
          f"({len(missing)}/6 required elements missing: {', '.join(missing)})")
    checks.append(("criteria_underspecified", ok_missing))

    print("[3] SYNTHETIC FIXTURE rank-reversal demonstration (exact arithmetic)")
    print("  SYNTHETIC FIXTURE: invented 0-10 firm scores; NOT paper data.")
    print("  Dimensions: " + ", ".join(DIMENSIONS))
    for firm, scores in SYNTHETIC_FIRMS.items():
        print(f"    {firm}: {scores}")

    scores_by_op = {}
    ranks_by_op = {}
    for op, weights in OPERATIONALIZATIONS.items():
        s = {f: weighted_score(v, weights) for f, v in SYNTHETIC_FIRMS.items()}
        scores_by_op[op] = s
        ranks_by_op[op] = ranking(s)
        pretty = ", ".join(f"{f}={s[f]} (~{float(s[f]):.3f})" for f in ranks_by_op[op])
        print(f"  {op} weights={weights}")
        print(f"    ranking: {' > '.join(ranks_by_op[op])}  [{pretty}]")

    signs = {op: pairwise_signs(s) for op, s in scores_by_op.items()}
    ops = list(OPERATIONALIZATIONS)
    reversals = []
    for i, op_a in enumerate(ops):
        for op_b in ops[i + 1:]:
            for pair in signs[op_a]:
                sa, sb = signs[op_a][pair], signs[op_b][pair]
                if sa != 0 and sb != 0 and sa != sb:
                    reversals.append((pair, op_a, op_b))
    for (f, g), op_a, op_b in reversals:
        print(f"  strict rank reversal: {f} vs {g} flips between {op_a} and {op_b}")
    ok_reversal = len(reversals) >= 2
    print(f"  {'PASS' if ok_reversal else 'FAIL'}: rank_reversals_exist "
          f"({len(reversals)} strict pairwise reversals across equally-valid operationalizations)")
    checks.append(("rank_reversals_exist", ok_reversal))

    # Screening pass sets: top-K and fixed-threshold rules.
    topk_sets = {op: set(r[:SCREEN_TOP_K]) for op, r in ranks_by_op.items()}
    thr_sets = {op: {f for f, v in s.items() if v >= SCREEN_THRESHOLD}
                for op, s in scores_by_op.items()}
    for op in ops:
        print(f"  {op}: top-{SCREEN_TOP_K} pass set = {sorted(topk_sets[op])}; "
              f"score>={SCREEN_THRESHOLD} pass set = {sorted(thr_sets[op])}")
    inter_topk = set.intersection(*topk_sets.values())
    inter_thr = set.intersection(*thr_sets.values())
    distinct_topk = len({tuple(sorted(s)) for s in topk_sets.values()})
    ok_passflip = (distinct_topk == len(ops)) and (len(inter_topk) == 0)
    print(f"  {'PASS' if ok_passflip else 'FAIL'}: screening_pass_set_undefined "
          f"({distinct_topk} distinct top-{SCREEN_TOP_K} pass sets; intersection across all "
          f"operationalizations = {sorted(inter_topk)}; threshold-rule intersection = "
          f"{sorted(inter_thr)})")
    checks.append(("screening_pass_set_undefined", ok_passflip))

    print("[4] Verdict")
    all_ok = all(ok for _label, ok in checks)
    for label, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}: {label}")
    if all_ok:
        print("OVERALL: PASS (spec failure demonstrated: tier3_hybrid_lab criteria name no "
              "hypothesis, operationalization, metric, dataset, or pass threshold, and "
              "specify no lab protocol beyond the phrase 'experimental lab confirmation'; "
              "the in-silico screening pass condition flips with the unspecified "
              "operationalization choice)")
        return 0
    print("OVERALL: FAIL (audit checks did not all pass; see FAIL lines above)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
