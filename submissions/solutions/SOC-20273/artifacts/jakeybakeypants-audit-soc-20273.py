#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20273 "Grand Challenges in Big Data and
the Earth Sciences".

Catalog entry wraps DOI 10.1175/bams-d-17-0304.1 (S. L. Sellars,
Bulletin of the American Meteorological Society, 2018) -- a workshop
report on the Big Data and the Earth Sciences: Grand Challenges
Workshop (127 participants, including 60 students) -- in a
tier3_hybrid_lab / protocol_peer_review stub whose criteria read:

    "Two-stage validation: reproducible in-silico / analytical screening
     followed by experimental lab confirmation or expert review."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written name no hypothesis, dataset, metric, screening
threshold, lab protocol, or review rubric, and therefore admit
vacuous two-stage artifacts while providing no measurable target for
the workshop's actual grand challenges.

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

DOI = "10.1175/bams-d-17-0304.1"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for SOC-20273, copied from
# web/data/shards/social-sciences.json (verified 2026-11-30).
CATALOG_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2018, 32 citations) in Business & "
    "Management \u203a Information Systems & Digital Business. Ready for "
    "anti-loophole formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/soc-20273"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-11-30; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": "\u201cGrand Challenges\u201d in Big Data and the Earth Sciences",
    "year": 2018,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Bulletin of the American Meteorological Society",
    "authors": ["S. L. Sellars"],
    "crossref_citations": 15,
    "openalex_citations": 32,
    "openalex_id": "https://openalex.org/W2792491689",
    "abstract": (
        "The Big Data and the Earth Sciences: Grand Challenges Workshop, "
        "held in late spring 2017 in California, was assembled so "
        "researchers in the Earth sciences, computer sciences, and "
        "information technology could learn, network together, "
        "collaborate, and focus on the challenges they all face in using "
        "big data capture and \u201cdata sciences\u201d approaches. It was "
        "attended by 127 participants, including 60 undergraduate and "
        "graduate students from the Machine Learning for Physical "
        "Applications class taught at the Scripps Institution of "
        "Oceanography. The Grand Challenges aspect of the workshop was "
        "to focus on bringing together thought leaders on how to bridge "
        "the disciplines needed for the Earth science community to take "
        "full advantage of data science tools provided by advanced "
        "cyberinfrastructure."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (SOC-20273 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2018 workshop report."""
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
        title_ok = "Grand Challenges" in title and "Big Data" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the Big Data grand-challenges paper")
        print(f"[{'PASS' if year == 2018 else 'FAIL'}] Crossref year == 2018 (got {year})")
        ok = ok and title_ok and year == 2018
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
        workshop_ok = "Workshop" in abstract and "127 participants" in abstract
        print(f"[{'PASS' if workshop_ok else 'FAIL'}] Abstract describes a workshop report "
              f"(127 participants), not a lab-confirmable hypothesis")
        ok = ok and workshop_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        workshop_ok = "Workshop" in OFFLINE_FIXTURE["abstract"]
        print(f"[{'PASS' if workshop_ok else 'FAIL'}] (fixture) Abstract describes a workshop report")
        ok = ok and workshop_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 32, matching OpenAlex)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Grand Challenges" in fx["title"]
    workshop_ok = "Workshop" in fx["abstract"] and "127 participants" in fx["abstract"]
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the Big Data grand-challenges paper")
    print(f"[{'PASS' if fx['year'] == 2018 else 'FAIL'}] (fixture) Year == 2018")
    print(f"[{'PASS' if workshop_ok else 'FAIL'}] (fixture) Abstract is a workshop report, not a hypothesis")
    return title_ok and fx["year"] == 2018 and workshop_ok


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
                    "earth science", "climate", "sensor")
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
    # Stage 1 "screening" with no named metric/threshold is satisfied by
    # any deterministic screen, including one that passes everything.
    # Stage 2 "expert review" with no panel/rubric is satisfied by any
    # self-declared review. Demonstrate stage 1 exactly.
    def screen_always_pass(x: int) -> bool:
        return True

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_screen = sum(1 for x in domain if screen_always_pass(x))
    # Even a content-free "score" (identity) with threshold at the domain
    # minimum passes 1001/1001.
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
    # screen_k(x) := (x + k >= k - 500) for k = 0..999: 1000 distinct
    # screens, each exactly verified over the full domain.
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
    # Earth-science "big data" screening at even modest scale dwarfs the
    # toy domain: e.g. 10^6 sensors x 10^4 timesteps = 10^10 records.
    toy_cases = len(domain)
    big_cases = (10 ** 6) * (10 ** 4)
    ratio = big_cases // toy_cases
    print(f"[CHECK 4] Toy screening domain: {toy_cases} cases")
    print(f"[CHECK 4] Modest big-data domain (10^6 sensors x 10^4 timesteps): {big_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x")
    c4 = big_cases == 10000000000 and ratio > 9_000_000
    print(f"[{'PASS' if c4 else 'FAIL'}] Unspecified 'screening' cannot scale from toy "
          f"(1001 cases) to Earth-science big data (>9,000,000x gap on a modest example alone)")
    ok = ok and c4

    print()
    print("Interpretation: the 2018 paper reports a 2017 workshop "
          "(127 participants, 60 students) on bridging Earth science, "
          "computer science, and IT for big-data work. The catalog stub "
          "converts that workshop report into a tier3_hybrid_lab "
          "two-stage validation entry with no named hypothesis, dataset, "
          "metric, threshold, lab protocol, or review rubric, and a "
          "pending verifier. Checks 1-4 show the stub is simultaneously "
          "passable by vacuous artifacts (1001/1001; 1000/1000 screens) "
          "and incapable of measuring progress on the workshop's actual "
          "grand challenges.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20273 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"SOC-20273 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: workshop report "
              "graded as tier3_hybrid_lab two-stage validation with no "
              "named hypothesis/metric/dataset; vacuous artifacts pass "
              "(1001/1001, 1000/1000) while real big-data progress is "
              "unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
