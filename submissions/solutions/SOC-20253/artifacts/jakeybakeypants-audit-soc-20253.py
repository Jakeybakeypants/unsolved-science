#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20253 "The grand challenges facing
environmental citizen science".

Catalog entry wraps DOI 10.3389/fenvs.2022.1019628 (Fritz, See & Grey,
Frontiers in Environmental Science, 2022) in a tier1_formal /
exact_numeric_verifier stub whose criteria read:

    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
     with zero approximation, submitted via reproducible PR."

The source paper is a definitional / research-agenda paper: per its
OpenAlex abstract it discusses what citizen science is and is not --
whether it should include only active or deliberate contributions or
also passive or involuntary participation (e.g. crowdsourced social
media data), and whether it should only be voluntary or can also
include payments. The catalog entry pins none of these definitions,
and names no theorem, dataset, metric, or threshold. This artifact
demonstrates, with exact integer arithmetic, that the criteria as
written therefore admit vacuous artifacts while providing no
measurable target, and that "exact verification with zero
approximation" cannot even decide membership in "citizen science"
without a pinned definition.

Modes:
  (default)  Live: query Crossref + OpenAlex for the DOI, then run the
             exact loophole demonstration.
  --offline  Same exact demonstration; the live source check is replaced
             by an embedded fixture, clearly labeled SYNTHETIC FIXTURE.

The 1000 participation records used in Check 3 are a SYNTHETIC FIXTURE
in BOTH modes: deterministic modular-rule records generated in code,
illustrative only, not real data.

Python 3.12 standard library only. Deterministic; no randomness.
Exits 0 when the loophole demonstration succeeds.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

DOI = "10.3389/fenvs.2022.1019628"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for SOC-20253, copied from
# web/data/shards/social-sciences.json (verified 2026-12-01).
CATALOG_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2022, 39 citations) in Geography "
    "\u203a Geographic Information Science. Ready for anti-loophole "
    "formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/soc-20253"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
# Crossref returns no abstract for this DOI (verified live); the
# OpenAlex abstract beginning below is transcribed verbatim.
OFFLINE_FIXTURE = {
    "title": "The grand challenges facing environmental citizen science",
    "year": 2022,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Frontiers in Environmental Science",
    "author_surnames": ["Fritz", "See", "Grey"],
    "crossref_citations": 19,
    "openalex_citations": 39,
    "openalex_id": "https://openalex.org/W4297907231",
    "abstract_begin": (
        "Citizen science is becoming increasingly popular as a way of "
        "engaging citizens in environmental monitoring. There has been "
        "a wide discussion around what citizen science is and is not. "
        "For example, should it include only active or deliberate "
        "contributions by participants, or can it also include passive "
        "or involuntary citizen participation, e.g., where crowdsourced "
        "data on social media are analyzed for a specific scientific "
        "purpose? Should it only be voluntary, or can it also include "
        "payments?"
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (SOC-20253 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _abstract_keywords_ok(abstract: str) -> bool:
    low = abstract.lower()
    return all(w in low for w in ("active", "passive", "voluntary"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2022 Fritz/See/Grey paper whose
    OpenAlex abstract poses the active/passive and voluntary/paid
    definitional questions."""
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
        print(f"[SOURCE] Crossref is-referenced-by-count: {citations} "
              f"(catalog lists 39, the OpenAlex count; Crossref counted 19 on 2026-12-01)")
        print(f"[SOURCE] Crossref abstract present: {bool(abstract)}")
        title_ok = "grand challenges" in title.lower() and "citizen science" in title.lower()
        surnames = {a.get("family", "") for a in cr.get("author", [])}
        authors_ok = {"Fritz", "See", "Grey"} <= surnames
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the environmental citizen science grand-challenges paper")
        print(f"[{'PASS' if year == 2022 else 'FAIL'}] Crossref year == 2022 (got {year})")
        print(f"[{'PASS' if authors_ok else 'FAIL'}] Crossref authors include Fritz, See, Grey (got {sorted(surnames)})")
        ok = ok and title_ok and year == 2022 and authors_ok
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
        print(f"[SOURCE] OpenAlex abstract begins: {abstract[:200]}...")
        kw_ok = _abstract_keywords_ok(abstract)
        print(f"[{'PASS' if kw_ok else 'FAIL'}] OpenAlex abstract poses the active/passive and "
              f"voluntary/paid definitional questions (source is a definitional/research-agenda paper)")
        ok = ok and kw_ok and oa.get("publication_year") == 2022
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        fx = OFFLINE_FIXTURE
        kw_ok = _abstract_keywords_ok(fx["abstract_begin"])
        print(f"[SOURCE] (fixture) abstract begins: {fx['abstract_begin'][:200]}...")
        print(f"[{'PASS' if kw_ok else 'FAIL'}] (fixture) Abstract poses active/passive and voluntary/paid questions")
        ok = ok and kw_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) author surnames: {', '.join(fx['author_surnames'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 39, matching OpenAlex)")
    print("[SOURCE] (fixture) Crossref abstract: (none; Crossref returns no abstract for this DOI)")
    print(f"[SOURCE] (fixture) OpenAlex abstract begins: {fx['abstract_begin'][:200]}...")
    title_ok = "grand challenges" in fx["title"].lower() and "citizen science" in fx["title"].lower()
    kw_ok = _abstract_keywords_ok(fx["abstract_begin"])
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the environmental citizen science grand-challenges paper")
    print(f"[{'PASS' if fx['year'] == 2022 else 'FAIL'}] (fixture) Year == 2022")
    print(f"[{'PASS' if kw_ok else 'FAIL'}] (fixture) Abstract poses active/passive and voluntary/paid definitional questions")
    return title_ok and fx["year"] == 2022 and kw_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous artifacts,
    name no measurable target, and cannot decide citizen-science membership
    without a pinned definition. All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria name zero concrete targets ---------------------
    criteria_lower = CATALOG_CRITERIA.lower()
    named_targets = [
        w for w in ("theorem", "conjecture", "statement", "definition",
                    "citizen science", "dataset", "benchmark", "metric",
                    "threshold", "participation", "volunteer")
        if w in criteria_lower
    ]
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit() and tok != "4"
    ]
    print(f"[CHECK 1] Named definitions/theorems/datasets/metrics in criteria: "
          f"{len(named_targets)} {named_targets}")
    print(f"[CHECK 1] Numeric success thresholds in criteria: {len(threshold_tokens)} {threshold_tokens}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(named_targets) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 citizen-science definitions/theorems/"
          f"datasets/thresholds; exact_numeric_verifier has nothing to execute")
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

    # --- Check 3: definitional ambiguity on a SYNTHETIC FIXTURE -----------
    # SYNTHETIC FIXTURE (both modes): 1000 synthetic participation records
    # generated by fixed modular rules. Illustrative only, NOT real data.
    #   active    := (i % 2 == 0)
    #   voluntary := (i % 3 != 0)
    #   paid      := (i % 5 == 0)
    # Definition A (restrictive): citizen science = active AND voluntary.
    # Definition B (inclusive):   citizen science = any participation
    #   record, including passive and/or paid participation.
    # Both definitions are defensible readings of the source paper's open
    # definitional questions; the catalog entry pins neither.
    print("[CHECK 3] SYNTHETIC FIXTURE: 1000 synthetic participation records "
          "(deterministic modular rules; illustrative, not real data)")
    print("[CHECK 3] Rules: active=(i%2==0), voluntary=(i%3!=0), paid=(i%5==0), i=0..999")
    records = [
        {"i": i, "active": (i % 2 == 0), "voluntary": (i % 3 != 0), "paid": (i % 5 == 0)}
        for i in range(1000)
    ]
    n_active = sum(1 for r in records if r["active"])
    n_voluntary = sum(1 for r in records if r["voluntary"])
    n_paid = sum(1 for r in records if r["paid"])
    count_a = sum(1 for r in records if r["active"] and r["voluntary"])
    count_b = len(records)  # inclusive: every participation record counts
    diff = count_b - count_a
    print(f"[CHECK 3] Synthetic record marginals: active={n_active}, voluntary={n_voluntary}, paid={n_paid}")
    print(f"[CHECK 3] Definition A (active AND voluntary only): {count_a}/1000 count as citizen science")
    print(f"[CHECK 3] Definition B (any participation incl. passive/paid): {count_b}/1000 count as citizen science")
    print(f"[CHECK 3] Exact difference B - A = {count_b} - {count_a} = {diff}")
    c3 = count_a == 333 and count_b == 1000 and diff == 667 and diff != 0
    print(f"[{'PASS' if c3 else 'FAIL'}] Two defensible definitions differ by exactly {diff} of 1000 "
          f"records; 'exact verification with zero approximation' cannot decide membership "
          f"without a pinned definition")
    ok = ok and c3

    # --- Check 4: arbitrarily many distinct vacuous specs all pass --------
    n_specs = 1000
    sample = list(range(-50, 51))  # 101 inputs per spec, exact
    specs_passing = 0
    for k in range(n_specs):
        if all((x + k - k) == x for x in sample):
            specs_passing += 1
    total_checks = n_specs * len(sample)
    print(f"[CHECK 4] Distinct vacuous specs spec_k(x):=(x+k-k==x), k=0..{n_specs - 1}: "
          f"{specs_passing}/{n_specs} pass exactly ({total_checks} exact integer checks, 0 failures)")
    c4 = specs_passing == n_specs == 1000
    print(f"[{'PASS' if c4 else 'FAIL'}] Criteria admit >=1000 distinct content-free 'solutions'; "
          f"passing set is unbounded without a named statement")
    ok = ok and c4

    print()
    print("Interpretation: Fritz, See & Grey (2022) is a definitional / "
          "research-agenda paper whose abstract explicitly leaves open "
          "whether citizen science includes passive/involuntary and "
          "paid participation. The catalog stub pins no definition, "
          "theorem, dataset, metric, or threshold, and its verifier is "
          "pending. Checks 1-4 show the stub is simultaneously passable "
          "by vacuous artifacts (1001/1001; 1000/1000 specs) and unable "
          "to decide even basic membership: on the 1000-record synthetic "
          "fixture, Definition A counts 333 records as citizen science "
          "while Definition B counts 1000, an exact difference of 667. "
          "No citizen-science result is claimed by this audit.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20253 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"SOC-20253 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: definitional/research-agenda "
              "paper graded as tier1_formal exact verification with no pinned "
              "definition, dataset, metric, or threshold; vacuous artifacts pass "
              "(1001/1001, 1000/1000) and two defensible definitions differ by "
              "exactly 667 of 1000 synthetic records (333 vs 1000).")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
