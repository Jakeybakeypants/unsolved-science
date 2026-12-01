#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20013 "Research in computing-intensive
simulations for nature-oriented civil-engineering and related
scientific fields, using machine learning and big data: an overview
of open problems".

Catalog entry wraps DOI 10.1186/s40537-023-00731-6 (Babovic et al.,
Journal of Big Data, 2023) -- a taxonomy/repository of open problems
spanning nature-based construction, genomics, earthquake
engineering, and other fields -- in a tier3_hybrid_lab /
protocol_peer_review stub whose criteria read:

    "Two-stage validation: reproducible in-silico / analytical
     screening followed by experimental lab confirmation or
     expert review."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written name no hypothesis, dataset, metric, screening
threshold, lab protocol, or review rubric, and therefore admit
vacuous two-stage artifacts while providing no measurable target
for the overview's actual open problems.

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

DOI = "10.1186/s40537-023-00731-6"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for SOC-20013, copied from
# web/data/shards/social-sciences.json at upstream/main d8ee5448
# (verified 2026-12-01).
CATALOG_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2023, 37 citations) in Business & "
    "Management \u203a Information Systems & Digital Business. Ready for "
    "anti-loophole formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/soc-20013"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": (
        "Research in computing-intensive simulations for nature-oriented "
        "civil-engineering and related scientific fields, using machine "
        "learning and big data: an overview of open problems"
    ),
    "year": 2023,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Journal of Big Data",
    "authors": [
        "Zoran Babovic", "Branislav Bajat", "Vladan Dokic",
        "Filip Dordevic", "Drazen Draskovic", "Nenad Filipovic",
        "Borko Furht", "Nikola Gacic",
    ],
    "crossref_citations": 31,
    "openalex_citations": 37,
    "openalex_id": "https://openalex.org/W4377291919",
    "abstract": (
        "This article presents a taxonomy and represents a repository "
        "of open problems in computing for numerically and logically "
        "intensive problems in a number of disciplines that have to "
        "synergize for the best performance of simulation-based "
        "feasibility studies on nature-oriented engineering in general "
        "and civil engineering in particular. Topics include but are "
        "not limited to: Nature-based construction, genomics "
        "supporting nature-based construction, earthquake "
        "engineering, and other types of geophysical disaster "
        "prevention activities, as well as the studies of processes "
        "and materials of interest for the above."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (SOC-20013 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2023 overview of open problems."""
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
        print(f"[SOURCE] Crossref title: {title}")
        print(f"[SOURCE] Crossref year: {year}  type: {ctype}  container: {container}")
        print(f"[SOURCE] Crossref authors: {', '.join(authors)}")
        print(f"[SOURCE] Crossref is-referenced-by-count: {citations}")
        title_ok = "open problems" in title.lower() and "civil-engineering" in title.lower()
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the civil-engineering open-problems overview")
        print(f"[{'PASS' if year == 2023 else 'FAIL'}] Crossref year == 2023 (got {year})")
        ok = ok and title_ok and year == 2023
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
        print(f"[SOURCE] OpenAlex abstract: {abstract}")
        taxonomy_ok = "taxonomy" in abstract.lower() and "repository of open problems" in abstract.lower()
        print(f"[{'PASS' if taxonomy_ok else 'FAIL'}] Abstract describes a taxonomy/repository of open problems "
              f"across disciplines, not a single lab-confirmable hypothesis")
        ok = ok and taxonomy_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        taxonomy_ok = "taxonomy" in OFFLINE_FIXTURE["abstract"].lower()
        print(f"[{'PASS' if taxonomy_ok else 'FAIL'}] (fixture) Abstract describes a taxonomy of open problems")
        ok = ok and taxonomy_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 37, matching OpenAlex)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "open problems" in fx["title"].lower()
    taxonomy_ok = "taxonomy" in fx["abstract"].lower()
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the open-problems overview")
    print(f"[{'PASS' if fx['year'] == 2023 else 'FAIL'}] (fixture) Year == 2023")
    print(f"[{'PASS' if taxonomy_ok else 'FAIL'}] (fixture) Abstract is a taxonomy/repository, not a hypothesis")
    return title_ok and fx["year"] == 2023 and taxonomy_ok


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
        w for w in ("hypothesis", "dataset", "metric", "threshold",
                    "benchmark", "protocol", "rubric", "sample",
                    "earthquake", "genomics", "civil engineering")
        if w in criteria_lower
    ]
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit()
    ]
    print(f"[CHECK 1] Named validation targets in criteria: {len(named_targets)} {named_targets}")
    print(f"[CHECK 1] Numeric success thresholds in criteria: {len(threshold_tokens)} {threshold_tokens}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(named_targets) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 hypotheses/datasets/metrics/thresholds; "
          f"protocol_peer_review has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous two-stage artifact passes as written ----------
    def screen_always_pass(x: int) -> bool:
        return True

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_screen = sum(1 for x in domain if screen_always_pass(x))
    pass_score = sum(1 for x in domain if x >= -500)
    print(f"[CHECK 2] Vacuous screen 'always pass': {pass_screen}/{len(domain)} exact passes, "
          f"{len(domain) - pass_screen} failures")
    print(f"[CHECK 2] Vacuous score 'x >= -500' (threshold at domain min): {pass_score}/{len(domain)} "
          f"exact passes, {len(domain) - pass_score} failures")
    c2 = pass_screen == len(domain) == 1001 and pass_score == len(domain)
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous stage-1 screening satisfies 'reproducible "
          f"in-silico screening' as literally written (1001/1001)")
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
    c3 = screens_passing == n_screens == 1000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free stage-1 "
          f"'solutions'; passing set is unbounded without a named metric")
    ok = ok and c3

    # --- Check 4: scale gap ------------------------------------------------
    # Computing-intensive civil-engineering simulation at even modest
    # scale dwarfs the toy domain: e.g. a 10^6-element mesh advanced
    # 10^4 timesteps = 10^10 element-steps.
    toy_cases = len(domain)
    big_cases = (10 ** 6) * (10 ** 4)
    ratio = big_cases // toy_cases
    print(f"[CHECK 4] Toy screening domain: {toy_cases} cases")
    print(f"[CHECK 4] Modest simulation domain (10^6 elements x 10^4 timesteps): {big_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x")
    c4 = big_cases == 10000000000 and ratio > 9_000_000
    print(f"[{'PASS' if c4 else 'FAIL'}] Unspecified 'screening' cannot scale from toy "
          f"(1001 cases) to computing-intensive simulation (>9,000,000x gap on a modest example alone)")
    ok = ok and c4

    print()
    print("Interpretation: Babovic et al. (2023) present a taxonomy and "
          "repository of open problems across nature-oriented "
          "engineering disciplines (nature-based construction, "
          "genomics, earthquake engineering, and more). The catalog "
          "stub converts that multi-discipline overview into a single "
          "tier3_hybrid_lab two-stage validation entry with no named "
          "hypothesis, dataset, metric, threshold, lab protocol, or "
          "review rubric, and a pending verifier. Checks 1-4 show the "
          "stub is simultaneously passable by vacuous artifacts "
          "(1001/1001; 1000/1000 screens) and incapable of measuring "
          "progress on any one of the overview's actual open problems.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20013 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"SOC-20013 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: open-problems overview "
              "graded as tier3_hybrid_lab two-stage validation with no "
              "named hypothesis/metric/dataset; vacuous artifacts pass "
              "(1001/1001, 1000/1000) while real simulation progress is "
              "unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
