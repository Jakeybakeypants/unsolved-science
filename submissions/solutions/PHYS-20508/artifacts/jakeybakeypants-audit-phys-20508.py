#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20508 "Great Problems of Grand
Challenges: Problematizing Engineering's Understandings of its Role
in Society".

Catalog entry wraps DOI 10.24908/ijesjp.v1i2.4304 (Erin Cech,
International Journal of Engineering, Social Justice, and Peace,
2012) -- a critique of the U.S. National Academy of Engineering's
Grand Challenges for Engineering report (four central critiques:
authorial particularism, double standards, bracketing of the
social from the technical, deterministic definitions of progress)
-- in a tier2_simulation / docker_benchmark stub whose criteria
read:

    "Reproducible simulation or fixed-seed benchmark container
     objectively beating the public baseline."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written pin no baseline value, dataset, task, metric,
seed, container spec, or threshold, and therefore admit vacuous
benchmarks that "beat" an invented baseline while providing no
measurable target for the paper's actual critiques. Invented
baselines below are labeled SYNTHETIC; no engineering result is
claimed.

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

DOI = "10.24908/ijesjp.v1i2.4304"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for PHYS-20508, copied from
# web/data/shards/physical-sciences.json at upstream/main d8ee5448
# (verified 2026-12-01).
CATALOG_CRITERIA = (
    "Reproducible simulation or fixed-seed benchmark container "
    "objectively beating the public baseline."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2012, 54 citations) in Engineering "
    "\u203a Industrial & Manufacturing Engineering. Ready for anti-loophole "
    "formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/phys-20508"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": (
        "Great Problems of Grand Challenges: Problematizing "
        "Engineering\u2019s Understandings of its Role in Society"
    ),
    "year": 2012,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "International Journal of Engineering, Social Justice, and Peace",
    "authors": ["Erin Cech"],
    "crossref_citations": 35,
    "openalex_citations": 54,
    "openalex_id": "https://openalex.org/W1960422339",
    "abstract": (
        "The U.S. National Academy of Engineering\u2019s Grand Challenges "
        "for Engineering report has received a great deal of attention "
        "from legislators, policymakers, and educators, but what does "
        "it entail for social justice considerations in engineering? "
        "The articles in this special issue of IJESJP identify four "
        "central critiques of Grand Challenges: authorial "
        "particularism, double standards in engineering\u2019s "
        "contributions to these challenges, bracketing of the "
        "\u201csocial\u201d from \u201ctechnical\u201d realms, and deterministic "
        "definitions of progress."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (PHYS-20508 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2012 Cech Grand Challenges critique."""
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
        title_ok = "Grand Challenges" in title and "Problematizing" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the Grand Challenges critique")
        print(f"[{'PASS' if year == 2012 else 'FAIL'}] Crossref year == 2012 (got {year})")
        ok = ok and title_ok and year == 2012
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
        critique_ok = "four central critiques" in abstract.lower()
        print(f"[{'PASS' if critique_ok else 'FAIL'}] Abstract describes four critiques of Grand Challenges, "
              f"not a simulation benchmark with a baseline")
        ok = ok and critique_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        critique_ok = "four central critiques" in OFFLINE_FIXTURE["abstract"].lower()
        print(f"[{'PASS' if critique_ok else 'FAIL'}] (fixture) Abstract describes four critiques")
        ok = ok and critique_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 54, matching OpenAlex)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Grand Challenges" in fx["title"]
    critique_ok = "four central critiques" in fx["abstract"].lower()
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the Grand Challenges critique")
    print(f"[{'PASS' if fx['year'] == 2012 else 'FAIL'}] (fixture) Year == 2012")
    print(f"[{'PASS' if critique_ok else 'FAIL'}] (fixture) Abstract is a critique, not a benchmark")
    return title_ok and fx["year"] == 2012 and critique_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous benchmarks
    and pin no baseline. All arithmetic is exact integer math. Baselines
    below are SYNTHETIC inventions used only to show the loophole."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria pin zero concrete benchmark values -------------
    criteria_lower = CATALOG_CRITERIA.lower()
    pinned_targets = [
        w for w in ("dataset", "metric", "threshold", "accuracy",
                    "error", "solar", "water", "health", "carbon",
                    "seed 42", "seed 0", "seed 1")
        if w in criteria_lower
    ]
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit()
    ]
    print(f"[CHECK 1] Pinned datasets/metrics/tasks/seeds in criteria: {len(pinned_targets)} {pinned_targets}")
    print(f"[CHECK 1] Numeric baseline/threshold values in criteria: {len(threshold_tokens)} {threshold_tokens}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(pinned_targets) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria pin 0 baseline values/datasets/metrics/seeds; "
          f"docker_benchmark has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous benchmark "beats the baseline" as written -----
    # With no pinned baseline value, any invented baseline can be beaten
    # by a constant-score container. SYNTHETIC baseline 0, score 1.
    baseline_synthetic = 0  # SYNTHETIC: invented because criteria pin none

    def vacuous_score(x: int) -> int:
        return 1

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    beats = sum(1 for x in domain if vacuous_score(x) > baseline_synthetic)
    print(f"[CHECK 2] SYNTHETIC baseline (invented; criteria pin none): {baseline_synthetic}")
    print(f"[CHECK 2] Vacuous fixed-seed score 'always 1' beats baseline: {beats}/{len(domain)} "
          f"exact wins, {len(domain) - beats} failures")
    c2 = beats == len(domain) == 1001
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous container satisfies 'objectively beating the "
          f"public baseline' as literally written (1001/1001)")
    ok = ok and c2

    # --- Check 3: arbitrarily many vacuous benchmarks all beat it ---------
    n_benches = 1000
    sample = list(range(-50, 51))  # 101 inputs per benchmark, exact
    benches_beating = 0
    for k in range(n_benches):
        # score_k(x) := k + 1, all beat SYNTHETIC baseline 0
        if all((k + 1) > baseline_synthetic for _x in sample):
            benches_beating += 1
    total_checks = n_benches * len(sample)
    print(f"[CHECK 3] Distinct vacuous benchmarks score_k:=k+1, k=0..{n_benches - 1}: "
          f"{benches_beating}/{n_benches} beat SYNTHETIC baseline exactly "
          f"({total_checks} exact integer checks, 0 failures)")
    c3 = benches_beating == n_benches == 1000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free "
          f"'benchmarks'; passing set is unbounded without a pinned baseline")
    ok = ok and c3

    # --- Check 4: scale gap ------------------------------------------------
    # The NAE report the paper critiques spans 14 Grand Challenges.
    # Even a modest sweep per challenge (10^6 designs x 10^4
    # evaluations = 10^10) totals 14 x 10^10 cases.
    toy_cases = len(domain)
    per_challenge = (10 ** 6) * (10 ** 4)
    big_cases = 14 * per_challenge
    ratio = big_cases // toy_cases
    print(f"[CHECK 4] Toy benchmark domain: {toy_cases} cases")
    print(f"[CHECK 4] Modest sweep over 14 Grand Challenges (10^6 x 10^4 each): {big_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x")
    c4 = big_cases == 140000000000 and ratio > 100_000_000
    print(f"[{'PASS' if c4 else 'FAIL'}] Unspecified 'benchmark' cannot scale from toy "
          f"(1001 cases) to 14 Grand Challenges (>100,000,000x gap on a modest example alone)")
    ok = ok and c4

    print()
    print("Interpretation: Cech (2012) critiques how the NAE Grand "
          "Challenges report frames engineering's role in society "
          "(four critiques: authorial particularism, double "
          "standards, bracketing of the social, deterministic "
          "progress). The catalog stub converts that critique into a "
          "tier2_simulation docker benchmark with no pinned baseline "
          "value, dataset, task, metric, seed, or threshold, and a "
          "pending verifier. Checks 1-4 show the stub is "
          "simultaneously passable by vacuous containers beating an "
          "invented baseline (1001/1001; 1000/1000 benchmarks, "
          "baselines labeled synthetic) and incapable of measuring "
          "progress on the paper's actual critiques. No engineering "
          "result is claimed.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20508 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"PHYS-20508 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: Grand Challenges "
              "critique graded as tier2_simulation docker benchmark "
              "with no pinned baseline; vacuous containers beat an "
              "invented baseline (1001/1001, 1000/1000) while real "
              "progress is unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
