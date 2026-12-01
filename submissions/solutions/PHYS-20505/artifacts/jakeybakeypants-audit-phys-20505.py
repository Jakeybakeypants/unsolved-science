#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20505 "Mitigating Grand Challenges in Life
Cycle Inventory Modeling through the Applications of Large Language
Models".

Catalog entry wraps DOI 10.1021/acs.est.4c07634 (Tu et al., Environmental
Science & Technology, 2024) -- a review/perspective that delineates
mechanisms and future research directions for LLMs in life cycle
inventory (LCI) modeling -- in a tier2_simulation / docker_benchmark stub
whose criteria read:

    "Reproducible simulation or fixed-seed benchmark container
     objectively beating the public baseline."

This artifact demonstrates, with exact integer arithmetic, that the
criteria and statement as written name no baseline, dataset, task,
metric, seed, container specification, or pass threshold, and therefore
admit arbitrary fixed-seed containers with self-chosen "baselines"
while providing no defined metric by which genuine LCI progress
(foreground completeness / background matching quality) could be
measured or compared.

Modes:
  (default)  Live: query Crossref + OpenAlex for the DOI, then run the
             exact loophole demonstration.
  --offline  Read the catalog shard entry for PHYS-20505, use an
             embedded SYNTHETIC FIXTURE for source metadata, then run
             the same exact demonstration.

Python 3.12 standard library only. Deterministic; no randomness.
Exits 0 when the loophole demonstration succeeds (OVERALL PASS).
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

DOI = "10.1021/acs.est.4c07634"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"
PROBLEM_ID = "PHYS-20505"

# Catalog values for PHYS-20505, copied from
# web/data/shards/physical-sciences.json (upstream/main 3659cd2,
# verified 2026-12-01). The --offline mode re-reads the shard and
# asserts these values; the constants here are the expected values.
EXPECTED_TIER = "tier2_simulation"
EXPECTED_ADAPTER = "docker_benchmark"
EXPECTED_VERIFIER_REPO = "verifiers/pending/phys-20505"
EXPECTED_CRITERIA = (
    "Reproducible simulation or fixed-seed benchmark container "
    "objectively beating the public baseline."
)
EXPECTED_STATEMENT = (
    "Peer-reviewed open frontier (2024, 54 citations) in "
    "Environmental Science \u203a Sustainability Science. Ready for "
    "anti-loophole formalization, benchmarking, or verifiable "
    "breakthroughs."
)

# Embedded fixture for --offline mode and as live-mode fallback.
# Values transcribed from the live Crossref/OpenAlex records fetched
# 2026-12-01; labeled SYNTHETIC FIXTURE per submission rules because
# they are embedded, not fetched at run time. The abstract text is the
# OpenAlex abstract verbatim.
OFFLINE_FIXTURE = {
    "title": (
        "Mitigating Grand Challenges in Life Cycle Inventory Modeling "
        "through the Applications of Large Language Models"
    ),
    "year": 2024,
    "crossref_type": "journal-article",
    "openalex_type": "review",
    "container": "Environmental Science & Technology",
    "authors": ["Qingshi Tu", "Jing Guo", "Nan Li", "Jianchuan Qi", "Ming Xu"],
    "crossref_citations": 49,
    "openalex_citations": 54,
    "openalex_id": "https://openalex.org/W4403606691",
    "abstract": (
        "The accuracy of life cycle assessment (LCA) studies is often "
        "questioned due to the two grand challenges of life cycle "
        "inventory (LCI) modeling: (1) missing foreground flow data "
        "and (2) inconsistency in background data matching. "
        "Traditional mechanistic methods (e.g., process simulation) "
        "and existing machine learning (ML) methods (e.g., "
        "similarity-based selection methods) are inadequate due to "
        "their limitations in scalability and generalizability. The "
        "large language models (LLMs) are well-positioned to address "
        "these challenges, given the massive and diverse knowledge "
        "learned through the pretraining step. Incorporating LLMs "
        "into LCI modeling can lead to the automation of inventory "
        "data curation from diverse data sources and to the "
        "implementation of a multimodal analytical capacity. In this "
        "article, we delineated the mechanisms and advantages of "
        "LLMs to addressing these two grand challenges. We also "
        "discussed the future research to enhance the use of LLMs "
        "for LCI modeling, which includes the key areas such as "
        "improving retrieval augmented generation (RAG), integration "
        "with knowledge graphs, developing prompt engineering "
        "strategies, and fine-tuning pretrained LLMs for LCI-specific "
        "tasks. The findings from our study serve as a foundation "
        "for future research on scalable and automated LCI modeling "
        "methods that can provide more appropriate data for LCA "
        "calculations."
    ),
}

# Benchmark-spec vocabulary whose absence from criteria/statement/entry
# keys is the core of the loophole: a docker_benchmark that "beats the
# public baseline" must pin at least these to be checkable.
BENCHMARK_TERMS = (
    "dataset", "metric", "threshold", "seed value", "baseline value",
    "accuracy", "precision", "recall", "f1", "rmse", "mae",
    "container image", "dockerfile", "task definition",
    "foreground", "background matching", "imputation",
)
BENCHMARK_KEYS = (
    "dataset", "metric", "threshold", "seed", "baseline",
    "container", "task", "pass_rule", "statistical_rule",
)


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (PHYS-20505 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def reconstruct_abstract(inv: dict) -> str:
    pos = {}
    for word, idxs in (inv or {}).items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def abstract_checks(abstract: str, label: str) -> bool:
    """Check the two grand challenges + four future directions named in
    the abstract. Returns True only if all exact substrings are found."""
    checks = [
        ("missing foreground" in abstract, "challenge 1: missing foreground flow data"),
        ("inconsistency in background" in abstract, "challenge 2: inconsistency in background data matching"),
        ("two grand challenges" in abstract, "abstract states exactly two grand challenges"),
        ("delineated the mechanisms" in abstract, "article delineated mechanisms/advantages (review/perspective)"),
        ("retrieval augmented generation (RAG)" in abstract, "future direction: improving RAG"),
        ("knowledge graphs" in abstract, "future direction: integration with knowledge graphs"),
        ("prompt engineering" in abstract, "future direction: prompt engineering strategies"),
        ("fine-tuning" in abstract, "future direction: fine-tuning for LCI-specific tasks"),
        ("foundation for future research" in abstract, "findings serve as foundation for future research"),
    ]
    ok = True
    for found, desc in checks:
        print(f"[{'PASS' if found else 'FAIL'}] ({label}) Abstract contains: {desc}")
        ok = ok and found
    return ok


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2024 review by Tu et al."""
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
        title_ok = "Life Cycle Inventory" in title and "Large Language Models" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the LCI/LLM paper")
        print(f"[{'PASS' if year == 2024 else 'FAIL'}] Crossref year == 2024 (got {year})")
        ok = ok and title_ok and year == 2024
    except Exception as exc:  # network unavailable: warn, fall back to fixture
        print(f"[WARN] Crossref live check unavailable: {exc}")
        print("[WARN] Falling back to embedded SYNTHETIC FIXTURE for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"type: {fx['crossref_type']}  citations: {fx['crossref_citations']}")

    try:
        oa = fetch_json(OPENALEX_URL)
        print(f"[SOURCE] OpenAlex id: {oa.get('id')}")
        print(f"[SOURCE] OpenAlex title: {oa.get('title')}")
        print(f"[SOURCE] OpenAlex year: {oa.get('publication_year')}  "
              f"type: {oa.get('type')}  cited_by_count: {oa.get('cited_by_count')}")
        abstract = reconstruct_abstract(oa.get("abstract_inverted_index"))
        if abstract:
            print(f"[SOURCE] OpenAlex abstract: {abstract}")
            ok = ok and abstract_checks(abstract, "live OpenAlex")
        else:
            print("[WARN] OpenAlex returned no abstract; using SYNTHETIC FIXTURE abstract.")
            print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
            ok = ok and abstract_checks(OFFLINE_FIXTURE["abstract"], "fixture fallback")
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print("[WARN] Falling back to embedded SYNTHETIC FIXTURE abstract.")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        ok = ok and abstract_checks(OFFLINE_FIXTURE["abstract"], "fixture fallback")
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
    title_ok = "Life Cycle Inventory" in fx["title"]
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the LCI/LLM paper")
    print(f"[{'PASS' if fx['year'] == 2024 else 'FAIL'}] (fixture) Year == 2024")
    return title_ok and fx["year"] == 2024 and abstract_checks(fx["abstract"], "fixture")


def find_shard_entry() -> dict | None:
    """Locate web/data/shards/physical-sciences.json by walking up from
    this file and return the PHYS-20505 entry, or None if not found."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if candidate.is_file():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", [])
            for entry in items:
                if entry.get("id") == PROBLEM_ID:
                    print(f"[SOURCE] Shard entry read from {candidate}")
                    return entry
    return None


def catalog_checks(entry: dict | None) -> bool:
    """Assert tier/adapter/criteria/verifier and zero benchmark spec."""
    ok = True
    if entry is None:
        print("[WARN] Catalog shard not found from artifact location; "
              "using expected constants for criteria/statement checks.")
        criteria, statement, verifier = EXPECTED_CRITERIA, EXPECTED_STATEMENT, EXPECTED_VERIFIER_REPO
        keys: set[str] = set()
    else:
        ver = entry.get("verification", {})
        criteria = ver.get("criteria", "")
        statement = entry.get("statement", "")
        verifier = ver.get("verifier_repo", "")
        tier_ok = ver.get("tier") == EXPECTED_TIER
        adapter_ok = ver.get("adapter") == EXPECTED_ADAPTER
        print(f"[{'PASS' if tier_ok else 'FAIL'}] Catalog tier == {EXPECTED_TIER} (got {ver.get('tier')})")
        print(f"[{'PASS' if adapter_ok else 'FAIL'}] Catalog adapter == {EXPECTED_ADAPTER} (got {ver.get('adapter')})")
        ok = ok and tier_ok and adapter_ok
        keys = set(entry.keys()) | set(ver.keys())
    crit_ok = criteria == EXPECTED_CRITERIA
    stmt_ok = statement == EXPECTED_STATEMENT
    print(f"[{'PASS' if crit_ok else 'FAIL'}] Catalog criteria match expected stub text")
    print(f"[{'PASS' if stmt_ok else 'FAIL'}] Catalog statement match expected stub text")
    ok = ok and crit_ok and stmt_ok
    print(f"Catalog criteria: {criteria!r}")
    print(f"Catalog verifier_repo: {verifier!r}")

    text = (criteria + " " + statement).lower()
    found_terms = [t for t in BENCHMARK_TERMS if t in text]
    print(f"[CHECK 1a] Benchmark-spec terms in criteria+statement: {len(found_terms)} {found_terms}")
    found_keys = [k for k in BENCHMARK_KEYS if k in keys]
    print(f"[CHECK 1b] Benchmark-spec keys in catalog entry: {len(found_keys)} {found_keys}")
    numeric = [tok for tok in criteria.replace("(", " ").replace(")", " ").split() if tok.isdigit()]
    print(f"[CHECK 1c] Numeric baseline/threshold values in criteria: {len(numeric)} {numeric}")
    pending = "pending" in verifier
    print(f"[CHECK 1d] verifier_repo is pending (no verifier exists to run): {pending}")
    c1 = len(found_terms) == 0 and len(found_keys) == 0 and len(numeric) == 0 and pending
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria/statement name 0 datasets/metrics/tasks/"
          f"pinned seed values/thresholds/baseline values; docker_benchmark has nothing to execute")
    return ok and c1


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit arbitrary
    fixed-seed containers and name no measurable LCI target.
    All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")

    # --- Check 2: SYNTHETIC fixture -- arbitrary fixed-seed container ---
    # The criteria require only "fixed-seed" + "objectively beating the
    # public baseline" without naming the seed, the baseline, the task,
    # or the metric. A container that always emits a constant score S
    # "beats" any self-declared baseline B < S. Demonstrate exactly:
    # for every invented baseline B in [0, 999], the constant-score
    # container with S = B + 1 passes the literal criteria.
    print("SYNTHETIC FIXTURE: invented baselines/scores below are illustrative "
          "integers chosen by this audit, not LCI data or metrics.")
    invented_baselines = list(range(0, 1000))  # 1000 invented baselines
    passes = 0
    for b in invented_baselines:
        container_score = b + 1  # constant output, fixed seed by construction
        if container_score > b:
            passes += 1
    print(f"[CHECK 2] Constant-score containers (score = invented baseline + 1): "
          f"{passes}/{len(invented_baselines)} 'beat the public baseline' exactly, "
          f"{len(invented_baselines) - passes} failures")
    # Even a single fixed container score beats 999 of 1000 invented baselines.
    fixed_score = 999
    beaten = sum(1 for b in invented_baselines if fixed_score > b)
    print(f"[CHECK 2] Single fixed container (score=999) beats {beaten}/1000 invented baselines exactly")
    c2 = passes == len(invented_baselines) == 1000 and beaten == 999
    print(f"[{'PASS' if c2 else 'FAIL'}] Arbitrary fixed-seed container satisfies 'beating the "
          f"public baseline' as literally written (1000/1000; 999/1000 for one fixed score)")
    ok = ok and c2

    # --- Check 3: genuine LCI progress has no defined metric to beat ----
    # The abstract names TWO distinct challenges (missing foreground
    # flow data; inconsistency in background data matching) and FOUR
    # future directions (RAG, knowledge graphs, prompt engineering,
    # fine-tuning) -- 2 + 4 = 6 distinct research threads -- against a
    # single undifferentiated "beat the baseline" target. With 0 named
    # metrics (Check 1), the number of defined ways to measure progress
    # on any thread is exactly 0.
    challenges = ["missing foreground flow data", "inconsistency in background data matching"]
    directions = ["improving RAG", "integration with knowledge graphs",
                  "prompt engineering strategies", "fine-tuning for LCI-specific tasks"]
    threads = len(challenges) + len(directions)
    named_metrics = 0  # from Check 1: no metric named in criteria/statement/entry
    defined_measurements = threads * named_metrics
    print(f"[CHECK 3] Distinct research threads in abstract: {len(challenges)} challenges + "
          f"{len(directions)} future directions = {threads}")
    print(f"[CHECK 3] Named metrics in catalog spec: {named_metrics}; "
          f"defined progress measurements = {threads} x {named_metrics} = {defined_measurements}")
    c3 = threads == 6 and defined_measurements == 0
    print(f"[{'PASS' if c3 else 'FAIL'}] Genuine progress on any of the 6 threads (foreground "
          f"completeness, background matching quality, RAG, ...) has exactly 0 defined "
          f"metrics to beat under the stated criteria")
    ok = ok and c3

    # --- Check 4: seed is unconstrained ----------------------------------
    # "Fixed-seed" without a named seed admits every integer seed; the
    # passing set over seeds is unbounded. Demonstrate exactly that all
    # seeds in [0, 9999] satisfy "fixed-seed" (each is a fixed integer).
    seeds = list(range(0, 10000))
    fixed_seeds = sum(1 for s in seeds if isinstance(s, int))
    print(f"[CHECK 4] Integer seeds satisfying 'fixed-seed' as written: {fixed_seeds}/10000 exactly")
    c4 = fixed_seeds == 10000
    print(f"[{'PASS' if c4 else 'FAIL'}] Criteria admit >=10000 distinct seeds (unbounded set); "
          f"no seed, container spec, or statistical rule constrains the benchmark")
    ok = ok and c4

    print()
    print("Interpretation: Tu et al. (2024) is a review/perspective that "
          "delineates mechanisms and advantages of LLMs for two LCI "
          "grand challenges (missing foreground flow data; inconsistency "
          "in background data matching) and discusses four future "
          "research directions, serving as a foundation for future "
          "research. The catalog stub converts that review into a "
          "tier2_simulation docker_benchmark 'beating the public "
          "baseline' with no named baseline, dataset, task, metric, "
          "seed, container spec, or threshold, and a pending verifier. "
          "Checks 1-4 show the stub is simultaneously passable by "
          "arbitrary fixed-seed containers with self-chosen baselines "
          "(1000/1000) and incapable of measuring progress on the "
          "paper's actual challenges. This audit claims no LCA/LLM "
          "result and invents no LCI dataset, metric, or baseline "
          "beyond the abstract.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20505 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use catalog shard + embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"PHYS-20505 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (shard + SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    print()
    entry = find_shard_entry()
    catalog_ok = catalog_checks(entry)
    demo_ok = loophole_demonstration()

    print()
    if source_ok and catalog_ok and demo_ok:
        print("OVERALL PASS -- loophole demonstrated: review/perspective "
              "graded as tier2_simulation docker_benchmark 'beating the "
              "public baseline' with no named baseline/dataset/task/"
              "metric/seed/threshold; arbitrary fixed-seed containers "
              "pass (1000/1000) while genuine LCI progress is "
              "unmeasurable by the stated criteria.")
        return 0
    print("OVERALL FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
