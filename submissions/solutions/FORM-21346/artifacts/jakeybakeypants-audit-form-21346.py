#!/usr/bin/env python3
"""Spec audit artifact for FORM-21346: "BACH: Grand challenge on breast
cancer histology images" (Aresta et al., Medical Image Analysis, 2019;
DOI 10.1016/j.media.2019.05.010).

This is a specification audit only. It claims NO histology or
machine-learning result. It demonstrates one concrete failure: the catalog
grades an empirical histology-image benchmark/challenge paper as a
formal-proof / exact-verification target (tier1_formal,
exact_numeric_verifier, pending verifier) whose acceptance criteria name no
dataset version, task, split, metric, baseline, or threshold. As written, a
formal proof of an unrelated statement satisfies the criterion, while an
empirical leaderboard result cannot be "exact with zero approximation".

Modes:
  live (default): queries Crossref and OpenAlex for the DOI and checks
    bibliographic identity only (title/year agreement). It does not verify
    any full-text task detail beyond what Crossref/OpenAlex metadata and
    the catalog entry show.
  --offline: reads the catalog shard file, checks tier/adapter/criteria/
    verifier, checks that statement+criteria name no dataset/task/metric/
    split/baseline/threshold (transparent string/key checks), and runs a
    clearly labeled SYNTHETIC boolean fixture showing that an unrelated
    formal proof passes the criterion as written while an empirical score
    fails exactness and a no-evidence control fails. The synthetic fixture
    proves criterion failure only; it is not evidence about BACH results.

Run:
  python3.12 submissions/solutions/FORM-21346/artifacts/jakeybakeypants-audit-form-21346.py
  python3.12 submissions/solutions/FORM-21346/artifacts/jakeybakeypants-audit-form-21346.py --offline

Prints PASS/FAIL per check and OVERALL PASS/FAIL; exits non-zero on fail.
Python 3.12 standard library only.

Prior work credited: Guilherme Aresta, Teresa Araujo, Scotty Kwok,
Sai Saketh Chennamsetty, Mohammed Safwan, Varghese Alex, Bahram Marami,
Marcel W. Prastawa, et al., "BACH: Grand challenge on breast cancer
histology images", Medical Image Analysis (2019),
https://doi.org/10.1016/j.media.2019.05.010. This audit credits that work
and does not reproduce or extend its histology/ML results.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request

USER_AGENT = "unsolved-science-form21346-spec-audit/1.0"
DOI = "10.1016/j.media.2019.05.010"
EXPECTED_TITLE = "BACH: Grand challenge on breast cancer histology images"
EXPECTED_YEAR = 2019
PROBLEM_ID = "FORM-21346"

CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/https://doi.org/{DOI}"

# Benchmark-spec vocabulary that a well-formed benchmark specification would
# name. The audit checks that NONE of these appear in the catalog statement
# or acceptance criteria (transparent string check). "benchmarking" alone is
# deliberately NOT in this list because the boilerplate statement contains
# the word "benchmarking" without specifying any benchmark.
BENCHMARK_TERMS = (
    "dataset",
    "metric",
    "split",
    "baseline",
    "threshold",
    "accuracy",
    "f1",
    "auc",
    "leaderboard",
    "test set",
    "training set",
    "held-out",
    "held out",
)

# Keys that would indicate a benchmark specification if present on the
# catalog entry or its verification block.
BENCHMARK_KEYS = (
    "dataset",
    "task",
    "metric",
    "split",
    "baseline",
    "threshold",
    "leaderboard",
)

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    RESULTS.append((name, ok, detail))
    status = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    return ok


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_title(title: str) -> str:
    return " ".join(title.lower().split()).strip(" .")


def run_live() -> None:
    print("=== LIVE bibliographic identity check (Crossref + OpenAlex) ===")
    print(f"DOI: {DOI}")
    print("Scope: title/year agreement only. No full-text task detail is")
    print("verified beyond Crossref/OpenAlex metadata and the catalog entry.")

    try:
        cr_msg = http_get_json(CROSSREF_URL)["message"]
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("crossref_fetch", False, f"{type(exc).__name__}: {exc}")
        return
    cr_title = (cr_msg.get("title") or [""])[0]
    cr_pub = cr_msg.get("published") or cr_msg.get("issued") or {}
    cr_year = (cr_pub.get("date-parts") or [[None]])[0][0]
    cr_authors = [a.get("family", "") for a in (cr_msg.get("author") or [])][:8]
    print(f"Crossref title: {cr_title!r}")
    print(f"Crossref year: {cr_year}")
    print(f"Crossref authors (family, first 8): {cr_authors}")
    check(
        "crossref_title_matches_catalog",
        normalize_title(cr_title) == normalize_title(EXPECTED_TITLE),
        f"crossref={cr_title!r} expected={EXPECTED_TITLE!r}",
    )
    check(
        "crossref_year_matches_catalog",
        cr_year == EXPECTED_YEAR,
        f"crossref={cr_year} expected={EXPECTED_YEAR}",
    )

    try:
        oa = http_get_json(OPENALEX_URL)
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("openalex_fetch", False, f"{type(exc).__name__}: {exc}")
        return
    oa_title = oa.get("title") or oa.get("display_name") or ""
    oa_year = oa.get("publication_year")
    oa_authors = [
        a["author"]["display_name"] for a in (oa.get("authorships") or [])
    ][:8]
    print(f"OpenAlex title: {oa_title!r}")
    print(f"OpenAlex year: {oa_year}")
    print(f"OpenAlex authors (first 8): {oa_authors}")
    print(f"OpenAlex id: {oa.get('id')}")
    check(
        "openalex_title_matches_catalog",
        normalize_title(oa_title) == normalize_title(EXPECTED_TITLE),
        f"openalex={oa_title!r} expected={EXPECTED_TITLE!r}",
    )
    check(
        "openalex_year_matches_catalog",
        oa_year == EXPECTED_YEAR,
        f"openalex={oa_year} expected={EXPECTED_YEAR}",
    )
    check(
        "crossref_openalex_agree",
        normalize_title(cr_title) == normalize_title(oa_title)
        and cr_year == oa_year,
        f"crossref=({cr_title!r}, {cr_year}) openalex=({oa_title!r}, {oa_year})",
    )


def find_shard_file() -> pathlib.Path | None:
    """Locate web/data/shards/formal-sciences.json relative to this file
    (artifacts -> FORM-21346 -> solutions -> submissions -> repo root),
    with a cwd fallback for direct runs from the repo root."""
    here = pathlib.Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web" / "data" / "shards" / "formal-sciences.json",
        pathlib.Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def criterion_as_written(formal_proof: bool, exact_zero_approx: bool) -> bool:
    """Model of the catalog criterion as written: 'Formal proof (Lean 4 /
    Coq) or exact algebraic/numeric verification with zero approximation,
    submitted via reproducible PR.' A submission is accepted if it carries
    a formal proof OR an exact zero-approximation verification. This
    boolean model is SYNTHETIC and is used only to demonstrate the
    criterion's behavior; it evaluates no real submission."""
    return bool(formal_proof or exact_zero_approx)


def run_offline() -> None:
    print("=== OFFLINE catalog-specification check ===")
    shard = find_shard_file()
    if shard is None:
        check("shard_file_found", False, "formal-sciences.json not found")
        return
    check("shard_file_found", True, str(shard))
    data = json.loads(shard.read_text(encoding="utf-8"))
    entries = data if isinstance(data, list) else data.get("problems", [])
    entry = next((e for e in entries if e.get("id") == PROBLEM_ID), None)
    if entry is None:
        check("entry_found", False, f"{PROBLEM_ID} not in shard")
        return
    check("entry_found", True, PROBLEM_ID)

    verification = entry.get("verification") or {}
    tier = verification.get("tier", "")
    adapter = verification.get("adapter", "")
    criteria = verification.get("criteria", "")
    verifier_repo = verification.get("verifier_repo", "")
    statement = entry.get("statement", "")
    print(f"tier: {tier!r}")
    print(f"adapter: {adapter!r}")
    print(f"criteria: {criteria!r}")
    print(f"verifier_repo: {verifier_repo!r}")
    print(f"statement: {statement!r}")

    check("tier_is_tier1_formal", tier == "tier1_formal", f"tier={tier!r}")
    check(
        "adapter_is_exact_numeric_verifier",
        adapter == "exact_numeric_verifier",
        f"adapter={adapter!r}",
    )
    check(
        "criteria_demand_formal_proof_or_exact_zero_approx",
        "formal proof" in criteria.lower()
        and "zero approximation" in criteria.lower(),
        f"criteria={criteria!r}",
    )
    check(
        "verifier_is_pending",
        verifier_repo.startswith("verifiers/pending/"),
        f"verifier_repo={verifier_repo!r}",
    )

    combined = f"{statement} {criteria}".lower()
    found_terms = [t for t in BENCHMARK_TERMS if t in combined]
    check(
        "statement_and_criteria_name_no_benchmark_spec_terms",
        not found_terms,
        f"found={found_terms} (checked: {list(BENCHMARK_TERMS)})",
    )
    all_keys = set(entry.keys()) | set(verification.keys())
    found_keys = [k for k in BENCHMARK_KEYS if k in all_keys]
    check(
        "entry_has_no_benchmark_spec_keys",
        not found_keys,
        f"found={found_keys} (checked: {list(BENCHMARK_KEYS)})",
    )

    print()
    print("=== SYNTHETIC boolean fixture (criterion behavior only) ===")
    print("SYNTHETIC: the three cases below are invented booleans, not real")
    print("submissions and not BACH results. They demonstrate only how the")
    print("criterion as written behaves.")
    cases = [
        (
            "synthetic_unrelated_formal_proof_passes_as_written",
            criterion_as_written(formal_proof=True, exact_zero_approx=True),
            True,
            "SYNTHETIC unrelated exact formal proof (e.g. 1+1=2): accepted "
            "by the criterion as written, demonstrating the loophole",
        ),
        (
            "synthetic_empirical_score_fails_exactness_as_written",
            criterion_as_written(formal_proof=False, exact_zero_approx=False),
            False,
            "SYNTHETIC empirical leaderboard score (statistical, not exact "
            "with zero approximation): rejected by the criterion as "
            "written, demonstrating the mismatch",
        ),
        (
            "synthetic_no_evidence_control_fails",
            criterion_as_written(formal_proof=False, exact_zero_approx=False),
            False,
            "SYNTHETIC no-evidence control: rejected, as expected",
        ),
    ]
    for name, got, expected, detail in cases:
        check(name, got == expected, f"{detail} (accepted={got})")


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    if offline:
        run_offline()
    else:
        run_live()
    print()
    all_ok = bool(RESULTS) and all(ok for _, ok, _ in RESULTS)
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print(f"checks passed: {passed}/{len(RESULTS)}")
    print("OVERALL PASS" if all_ok else "OVERALL FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
