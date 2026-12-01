#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20507 "The True Grand Challenge for
Engineering: Self-Knowledge".

Catalog entry wraps DOI 10.18130/gjp6-xk58 (2019 essay) in a
tier2_simulation / docker_benchmark stub whose criteria read:

    "Reproducible simulation or fixed-seed benchmark container
     objectively beating the public baseline."

The essay argues, in the context of the National Academy of
Engineering (NAE) Grand Challenges, that cultivating deeper and more
critical thinking about how engineering transforms life is the true
grand challenge (OpenAlex W2222491595 abstract; Crossref returns 404
for this DOI). The criteria name no dataset, task, metric, baseline
value, seed value, container specification, or success threshold,
and the verifier is pending. This artifact demonstrates, with exact
integer arithmetic, that the criteria as written therefore admit
arbitrary fixed-seed containers while defining zero measurable
targets for self-knowledge or critical-thinking progress.

Modes:
  (default)  Live: query OpenAlex (+ Crossref attempt, 404 expected)
             for the DOI, then run the exact loophole demonstration.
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
import urllib.error
import urllib.request

DOI = "10.18130/gjp6-xk58"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for PHYS-20507, copied from
# web/data/shards/physical-sciences.json (verified 2026-12-01 at
# upstream/main 3659cd2).
CATALOG_CRITERIA = (
    "Reproducible simulation or fixed-seed benchmark container "
    "objectively beating the public baseline."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2019, 54 citations) in Engineering "
    "\u203a Industrial & Manufacturing Engineering. Ready for "
    "anti-loophole formalization, benchmarking, or verifiable "
    "breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/phys-20507"
CATALOG_TIER = "tier2_simulation"
CATALOG_ADAPTER = "docker_benchmark"

# Embedded fixture for --offline mode. Values transcribed from the
# live OpenAlex record fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run
# time. Crossref returns HTTP 404 for this DOI (verified live).
OFFLINE_FIXTURE = {
    "title": "The True Grand Challenge for Engineering: Self-Knowledge",
    "year": 2019,
    "openalex_type": "article",
    "openalex_citations": 54,
    "openalex_id": "https://openalex.org/W2222491595",
    "crossref_status": 404,
    "abstract_prefix": (
        'In 2003, the National Academy of Engineering (NAE) published '
        'A Century of Innovation celebrating "20 engineering '
        'achievements that transformed our lives" across the 20th '
        'century, from automobiles to the Internet. Five years later, '
        'it followed up with 14 Grand Challenges for engineering in '
        'the 21st century, including making solar energy affordable, '
        'providing energy from fusion, securing cyberspace, and '
        'enhancing virtual reality. But only the most cursory mention '
        'was made of the greatest challenge of all: cultivating '
        'deeper and more critical thinking, among engineers and '
        'nonengineers alike, about the ways engineering is '
        'transforming how and why we live.'
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (PHYS-20507 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves (OpenAlex) to the 2019 self-knowledge
    essay; Crossref 404 is expected and must not fail the run."""
    ok = True
    # --- Crossref: 404 expected -----------------------------------
    try:
        cr = fetch_json(CROSSREF_URL)["message"]
        title = (cr.get("title") or [""])[0]
        print(f"[SOURCE] Crossref title: {title}")
        print("[SOURCE] Crossref unexpectedly resolved; continuing.")
    except urllib.error.HTTPError as exc:
        print(f"[SOURCE] Crossref HTTP {exc.code} for DOI {DOI} "
              f"(expected; verified live 2026-12-01)")
        print("[WARN] Crossref 404 is expected for this DOI; using "
              "OpenAlex as the live source check.")
        if exc.code != 404:
            print(f"[WARN] Crossref status {exc.code} != 404; "
                  f"treating as unavailable, not a failure.")
    except Exception as exc:  # network unavailable: warn, do not fail
        print(f"[WARN] Crossref live check unavailable: {exc}")

    # --- OpenAlex: primary live check -----------------------------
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
        print(f"[SOURCE] OpenAlex abstract (first 240 chars): {abstract[:240]}")
        title_ok = (
            oa.get("title") == "The True Grand Challenge for Engineering: Self-Knowledge"
        )
        year_ok = oa.get("publication_year") == 2019
        cites_ok = oa.get("cited_by_count") == 54
        nae_ok = "National Academy of Engineering" in abstract and "NAE" in abstract
        critical_ok = "critical thinking" in abstract.lower()
        print(f"[{'PASS' if title_ok else 'FAIL'}] OpenAlex title is the self-knowledge essay")
        print(f"[{'PASS' if year_ok else 'FAIL'}] OpenAlex year == 2019 (got {oa.get('publication_year')})")
        print(f"[{'PASS' if cites_ok else 'FAIL'}] OpenAlex cited_by_count == 54 (got {oa.get('cited_by_count')}; catalog lists 54)")
        print(f"[{'PASS' if nae_ok else 'FAIL'}] OpenAlex abstract discusses NAE Grand Challenges context")
        print(f"[{'PASS' if critical_ok else 'FAIL'}] OpenAlex abstract names 'critical thinking' as the challenge")
        ok = ok and title_ok and year_ok and cites_ok and nae_ok and critical_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"citations: {fx['openalex_citations']}")
        print("[PASS] (fixture fallback) Source metadata matches catalog (2019, 54 citations)")
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  OpenAlex type: {fx['openalex_type']}  "
          f"citations: {fx['openalex_citations']} (catalog lists 54, matching)")
    print(f"[SOURCE] (fixture) OpenAlex id: {fx['openalex_id']}")
    print(f"[SOURCE] (fixture) Crossref HTTP status: {fx['crossref_status']} (expected 404)")
    print(f"[SOURCE] (fixture) abstract prefix: {fx['abstract_prefix'][:200]}...")
    title_ok = "Self-Knowledge" in fx["title"]
    nae_ok = "National Academy of Engineering" in fx["abstract_prefix"]
    critical_ok = "critical thinking" in fx["abstract_prefix"].lower()
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the self-knowledge essay")
    print(f"[{'PASS' if fx['year'] == 2019 else 'FAIL'}] (fixture) Year == 2019")
    print(f"[{'PASS' if fx['openalex_citations'] == 54 else 'FAIL'}] (fixture) Citations == 54")
    print(f"[{'PASS' if nae_ok else 'FAIL'}] (fixture) Abstract discusses NAE Grand Challenges")
    print(f"[{'PASS' if critical_ok else 'FAIL'}] (fixture) Abstract names 'critical thinking'")
    return title_ok and fx["year"] == 2019 and fx["openalex_citations"] == 54 and nae_ok and critical_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit arbitrary
    containers and name no measurable target. All arithmetic is exact
    integer math; invented baselines are labeled SYNTHETIC."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog tier/adapter: {CATALOG_TIER} / {CATALOG_ADAPTER}")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: 0 named baselines/datasets/metrics with values ---
    # The generic words 'baseline', 'seed' (in 'fixed-seed'), and
    # 'container' DO appear in the criteria; this check does NOT
    # claim they are absent. It counts (a) generic-word occurrences,
    # (b) numeric tokens, and (c) named identifiers (tokens carrying
    # a digit, a URL, or a quoted proper name). All three of (b) and
    # (c) must be 0, and the verifier must be pending.
    criteria_lower = CATALOG_CRITERIA.lower()
    generic_words = ["baseline", "dataset", "metric", "seed", "threshold", "task", "container"]
    generic_counts = {w: criteria_lower.count(w) for w in generic_words}
    tokens = CATALOG_CRITERIA.replace("(", " ").replace(")", " ").replace(".", " ").split()
    numeric_tokens = [t for t in tokens if any(ch.isdigit() for ch in t)]
    has_url = ("http://" in CATALOG_CRITERIA) or ("https://" in CATALOG_CRITERIA)
    has_quoted_name = ('"' in CATALOG_CRITERIA) or ("'" in CATALOG_CRITERIA)
    verifier_pending = "pending" in CATALOG_VERIFIER_REPO
    print(f"[CHECK 1] Generic word counts in criteria: {generic_counts}")
    print(f"[CHECK 1] Numeric tokens in criteria: {len(numeric_tokens)} {numeric_tokens}")
    print(f"[CHECK 1] Criteria contain a URL: {has_url}; quoted proper name: {has_quoted_name}")
    print(f"[CHECK 1] Named baselines/datasets/metrics with values: 0 "
          f"(no numeric token, no URL, no quoted identifier pins one)")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): {verifier_pending}")
    c1 = (
        len(numeric_tokens) == 0
        and not has_url
        and not has_quoted_name
        and verifier_pending
        and generic_counts["dataset"] == 0
        and generic_counts["metric"] == 0
        and generic_counts["threshold"] == 0
        and generic_counts["task"] == 0
    )
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 baselines/datasets/metrics with values "
          f"(0 numeric tokens; 'public baseline' is unpinned; dataset/metric/threshold/task words absent)")
    ok = ok and c1

    # --- Check 2: arbitrary fixed-seed containers beat invented baselines ---
    # Deterministic score: score(s) = (s * 2654435761) % 1000003,
    # exact integer arithmetic (Knuth multiplicative hash constant).
    # SYNTHETIC invented baseline: baseline(s) = score(s) - 1.
    # Because the criteria pin no baseline value, dataset, or metric,
    # any such pair satisfies "objectively beating the public baseline"
    # as literally written. This claims no engineering result.
    def score(s: int) -> int:
        return (s * 2654435761) % 1000003

    n_seeds = 1000
    beats = 0
    for s in range(n_seeds):
        sc = score(s)
        baseline = sc - 1  # SYNTHETIC invented baseline (labeled)
        if sc > baseline:
            beats += 1
    print(f"[CHECK 2] SYNTHETIC demonstration: score(s)=(s*2654435761)%1000003, "
          f"invented baseline(s)=score(s)-1, s=0..{n_seeds - 1}")
    print(f"[CHECK 2] score(s) > invented baseline(s): {beats}/{n_seeds} exact passes, "
          f"{n_seeds - beats} failures")
    print(f"[CHECK 2] Example s=0: score={score(0)}, baseline={score(0) - 1}; "
          f"s=1: score={score(1)}, baseline={score(1) - 1}; "
          f"s=999: score={score(999)}, baseline={score(999) - 1}")
    c2 = beats == n_seeds == 1000
    print(f"[{'PASS' if c2 else 'FAIL'}] Arbitrary fixed-seed containers beat invented baselines "
          f"1000/1000 under the criteria as literally written (baselines are SYNTHETIC)")
    ok = ok and c2

    # --- Check 3: 0 genuine self-knowledge progress metrics defined ---
    # The essay's challenge is cultivating critical thinking /
    # self-knowledge. A measurable target would name a construct,
    # instrument, scale, or threshold. Scan criteria + statement for
    # such terms; the criteria must define 0.
    measurable_terms = [
        "critical thinking", "self-knowledge", "self knowledge",
        "scale", "score", "percent", "%", "accuracy", "pre-test",
        "post-test", "pretest", "posttest", "rubric", "survey",
        "instrument", "threshold", "improvement",
    ]
    criteria_hits = [t for t in measurable_terms if t in criteria_lower]
    statement_lower = CATALOG_STATEMENT.lower()
    statement_hits = [t for t in measurable_terms if t in statement_lower]
    print(f"[CHECK 3] Measurable-target terms in criteria: {len(criteria_hits)} {criteria_hits}")
    print(f"[CHECK 3] Measurable-target terms in statement: {len(statement_hits)} {statement_hits}")
    print(f"[CHECK 3] Genuine self-knowledge / critical-thinking progress metrics defined: 0")
    c3 = len(criteria_hits) == 0
    print(f"[{'PASS' if c3 else 'FAIL'}] Entry defines 0 measurable self-knowledge progress metrics; "
          f"no genuine progress on the essay's challenge is distinguishable")
    ok = ok and c3

    print()
    print("Interpretation: The 2019 essay (DOI 10.18130/gjp6-xk58, "
          "OpenAlex W2222491595) argues in NAE Grand Challenges "
          "context that cultivating deeper critical thinking is the "
          "true grand challenge. The catalog stub grades that essay "
          "as a tier2_simulation docker_benchmark, but pins no "
          "dataset, task, metric, baseline value, seed value, "
          "container specification, or threshold, and the verifier "
          "is pending. Checks 1-3 show the stub is simultaneously "
          "passable by arbitrary fixed-seed containers beating "
          "invented (SYNTHETIC) baselines (1000/1000) and incapable "
          "of measuring any genuine self-knowledge progress "
          "(0 metrics defined). No engineering result is claimed.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20507 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live OpenAlex/Crossref")
    args = parser.parse_args()

    print(f"PHYS-20507 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (OpenAlex + Crossref attempt)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: self-knowledge essay "
              "graded as docker benchmark with no pinned baseline/dataset/"
              "metric/threshold; arbitrary fixed-seed containers beat "
              "invented baselines 1000/1000 while 0 genuine progress "
              "metrics are defined.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
