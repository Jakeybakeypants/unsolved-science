#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20302: "Permeable Binaries, Societal Grand
Challenges, and the Roles of the Twenty-first Century Archival and
Recordkeeping Profession: ARANZ 2015 Keynote" (Anne Gilliand, Crossref
spelling; Archifacts, 2015; DOI 10.26686/arch.11087).

This is a specification audit only. It claims NO recordkeeping, archival,
or policy result and invents no archival intervention. It demonstrates one
concrete failure: the catalog grades a keynote ethical/policy argument --
whose abstract states that archives and recordkeepers have social and
ethical responsibilities toward the least empowered individuals and that
responding requires practices/policy at supranational and meta-archival
levels, illustrated with forced displacement and migration -- as a
tier3_hybrid_lab / protocol_peer_review target whose criteria read:

    "Two-stage validation: reproducible in-silico / analytical screening
     followed by experimental lab confirmation or expert review."

Those criteria name 0 hypotheses, 0 datasets, 0 metrics, 0 screening
thresholds, 0 lab protocols, and 0 review panels/rubrics, and the verifier
is pending (verifiers/pending/soc-20302). A normative claim about ethical
responsibilities cannot be "lab confirmed" as written: no experiment could
confirm it without first operationalizing it into testable sub-claims.

Modes:
  live (default): queries Crossref and OpenAlex for the DOI, checks
    title/year agreement, strips JATS tags from the Crossref abstract,
    reconstructs the OpenAlex abstract, and checks that both abstracts
    contain "forced displacement" and "ethical responsibilities".
  --offline: reads web/data/shards/social-sciences.json, asserts
    tier/adapter/criteria/verifier, runs transparent string/key checks
    showing zero named targets, then runs an exact vacuous-screen
    demonstration plus a clearly labeled SYNTHETIC boolean fixture.

Run:
  python3.12 submissions/solutions/SOC-20302/artifacts/jakeybakeypants-audit-soc-20302.py
  python3.12 submissions/solutions/SOC-20302/artifacts/jakeybakeypants-audit-soc-20302.py --offline

Prints PASS/FAIL per check and OVERALL PASS/FAIL; exits non-zero on fail.
Python 3.12 standard library only. Deterministic; no randomness.

Prior work credited: Anne Gilliand (Crossref spelling; OpenAlex lists
Anne Gilliland), "Permeable Binaries, Societal Grand Challenges, and the
Roles of the Twenty-first Century Archival and Recordkeeping Profession:
ARANZ 2015 Keynote", Archifacts (2015), https://doi.org/10.26686/arch.11087.
The keynote argument is entirely that author's prior work; this audit
addresses only how the Unsolved Science catalog specifies SOC-20302.
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import sys
import urllib.request

USER_AGENT = "muse-unsolved-science-audit/1.0 (SOC-20302 spec_audit)"
DOI = "10.26686/arch.11087"
PROBLEM_ID = "SOC-20302"
EXPECTED_YEAR = 2015
EXPECTED_TITLE_CORE = (
    "Permeable Binaries, Societal Grand Challenges, and the Roles of the "
    "Twenty-first Century Archival and Recordkeeping Profession"
)
EXPECTED_CATALOG_TITLE = EXPECTED_TITLE_CORE + ": ARANZ 2015 Keynote"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Vocabulary a concrete two-stage validation specification would name.
# The offline check verifies that NONE of these appear in the catalog
# statement + criteria (transparent string check). "benchmarking" alone is
# deliberately NOT listed: the boilerplate statement contains that word
# without specifying any benchmark.
TARGET_TERMS = (
    "hypothesis",
    "dataset",
    "metric",
    "threshold",
    "rubric",
    "panel",
    "protocol",
    "population",
    "intervention",
    "outcome measure",
    "sample size",
    "ethics review",
)

# Keys that would indicate a concrete validation specification if present
# on the catalog entry or its verification block.
TARGET_KEYS = (
    "hypothesis",
    "dataset",
    "metric",
    "threshold",
    "rubric",
    "panel",
    "protocol",
    "population",
    "intervention",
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


def strip_jats(raw: str) -> str:
    """Strip JATS/XML tags from a Crossref abstract and normalize space."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", raw or "")).split())


def reconstruct_openalex_abstract(inv: dict) -> str:
    pos: dict[int, str] = {}
    for word, idxs in (inv or {}).items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def abstract_checks(source: str, abstract: str) -> None:
    low = abstract.lower()
    check(
        f"{source}_abstract_contains_forced_displacement",
        "forced displacement" in low,
        f"substring 'forced displacement' in {source} abstract",
    )
    check(
        f"{source}_abstract_contains_ethical_responsibilities",
        "ethical responsibilities" in low,
        f"substring 'ethical responsibilities' in {source} abstract",
    )


def run_live() -> None:
    print("=== LIVE bibliographic + abstract check (Crossref + OpenAlex) ===")
    print(f"DOI: {DOI}")
    print("Scope: title/year agreement and abstract substrings only. No")
    print("recordkeeping result is verified or claimed.")

    try:
        cr = http_get_json(CROSSREF_URL)["message"]
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("crossref_fetch", False, f"{type(exc).__name__}: {exc}")
        return
    cr_title = (cr.get("title") or [""])[0]
    cr_year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
    cr_type = cr.get("type")
    cr_container = (cr.get("container-title") or [""])[0]
    cr_cites = cr.get("is-referenced-by-count")
    cr_authors = [
        f"{a.get('given', '')} {a.get('family', '')}".strip()
        for a in (cr.get("author") or [])
    ]
    cr_abstract = strip_jats(cr.get("abstract") or "")
    print(f"Crossref title: {cr_title!r}")
    print(f"Crossref year: {cr_year}  type: {cr_type}  container: {cr_container}")
    print(f"Crossref authors: {cr_authors}")
    print(f"Crossref is-referenced-by-count: {cr_cites}")
    print(f"Crossref abstract (JATS stripped): {cr_abstract}")
    check(
        "crossref_title_matches_catalog_core",
        normalize_title(cr_title) == normalize_title(EXPECTED_TITLE_CORE),
        f"crossref={cr_title!r} expected_core={EXPECTED_TITLE_CORE!r}",
    )
    check(
        "crossref_year_matches_catalog",
        cr_year == EXPECTED_YEAR,
        f"crossref={cr_year} expected={EXPECTED_YEAR}",
    )
    abstract_checks("crossref", cr_abstract)

    try:
        oa = http_get_json(OPENALEX_URL)
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("openalex_fetch", False, f"{type(exc).__name__}: {exc}")
        return
    oa_title = oa.get("title") or oa.get("display_name") or ""
    oa_year = oa.get("publication_year")
    oa_authors = [
        a["author"]["display_name"] for a in (oa.get("authorships") or [])
    ]
    oa_abstract = reconstruct_openalex_abstract(oa.get("abstract_inverted_index") or {})
    print(f"OpenAlex id: {oa.get('id')}")
    print(f"OpenAlex title: {oa_title!r}")
    print(f"OpenAlex year: {oa_year}  type: {oa.get('type')}  "
          f"cited_by_count: {oa.get('cited_by_count')}")
    print(f"OpenAlex authors: {oa_authors}")
    print(f"OpenAlex abstract: {oa_abstract}")
    check(
        "openalex_title_matches_catalog",
        normalize_title(oa_title) == normalize_title(EXPECTED_CATALOG_TITLE),
        f"openalex={oa_title!r} expected={EXPECTED_CATALOG_TITLE!r}",
    )
    check(
        "openalex_year_matches_catalog",
        oa_year == EXPECTED_YEAR,
        f"openalex={oa_year} expected={EXPECTED_YEAR}",
    )
    abstract_checks("openalex", oa_abstract)
    check(
        "crossref_openalex_year_agree",
        cr_year == oa_year == EXPECTED_YEAR,
        f"crossref={cr_year} openalex={oa_year} expected={EXPECTED_YEAR}",
    )


def find_shard_file() -> pathlib.Path | None:
    """Locate web/data/shards/social-sciences.json relative to this file
    (artifacts -> SOC-20302 -> solutions -> submissions -> repo root),
    with a cwd fallback for direct runs from the repo root."""
    here = pathlib.Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web" / "data" / "shards" / "social-sciences.json",
        pathlib.Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def criterion_as_written(stage1_screen_present: bool,
                         stage2_review_or_lab_present: bool) -> bool:
    """Boolean model of the catalog criterion as written: 'reproducible
    in-silico / analytical screening followed by experimental lab
    confirmation or expert review', with no named hypothesis, dataset,
    metric, threshold, protocol, panel, or rubric. A submission is
    accepted iff it presents a stage-1 screen AND a stage-2 review/lab
    step. This model is SYNTHETIC and demonstrates criterion behavior
    only; it evaluates no real submission."""
    return bool(stage1_screen_present and stage2_review_or_lab_present)


def run_exact_demonstration() -> None:
    print()
    print("=== Exact vacuous-screen demonstration (integer arithmetic) ===")

    def screen_always_pass(x: int) -> bool:
        return True

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_screen = sum(1 for x in domain if screen_always_pass(x))
    pass_score = sum(1 for x in domain if x >= -500)
    print(f"Vacuous screen 'always pass': {pass_screen}/{len(domain)} exact "
          f"passes, {len(domain) - pass_screen} failures")
    print(f"Vacuous score 'x >= -500' (threshold at domain min): "
          f"{pass_score}/{len(domain)} exact passes, "
          f"{len(domain) - pass_score} failures")
    check(
        "vacuous_screen_passes_1001_of_1001",
        pass_screen == len(domain) == 1001 and pass_score == len(domain),
        "content-free stage-1 screen satisfies 'reproducible in-silico "
        "screening' as literally written (1001/1001)",
    )

    n_screens = 1000
    sample = list(range(-50, 51))  # 101 inputs per screen, exact
    screens_passing = 0
    for k in range(n_screens):
        if all((x + k) >= (k - 500) for x in sample):
            screens_passing += 1
    total_checks = n_screens * len(sample)
    print(f"Distinct vacuous screens screen_k(x):=(x+k>=k-500), "
          f"k=0..{n_screens - 1}: {screens_passing}/{n_screens} pass "
          f"exactly ({total_checks} exact integer checks, 0 failures)")
    check(
        "distinct_vacuous_screens_1000_of_1000_pass",
        screens_passing == n_screens == 1000 and total_checks == 101000,
        "criteria admit >=1000 distinct content-free stage-1 screens; "
        "passing set is unbounded without a named metric",
    )


def run_offline() -> None:
    print("=== OFFLINE catalog-specification check ===")
    shard = find_shard_file()
    if shard is None:
        check("shard_file_found", False, "social-sciences.json not found")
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
    print(f"spec_audit: {entry.get('spec_audit')!r}  "
          f"publication_year: {entry.get('publication_year')}  "
          f"cited_by_count: {entry.get('cited_by_count')}")

    check("tier_is_tier3_hybrid_lab", tier == "tier3_hybrid_lab",
          f"tier={tier!r}")
    check("adapter_is_protocol_peer_review",
          adapter == "protocol_peer_review", f"adapter={adapter!r}")
    check("criteria_match_expected_two_stage_text",
          criteria == EXPECTED_CRITERIA, f"criteria={criteria!r}")
    check("verifier_is_pending_soc_20302",
          verifier_repo == "verifiers/pending/soc-20302",
          f"verifier_repo={verifier_repo!r}")

    combined = f"{statement} {criteria}".lower()
    found_terms = [t for t in TARGET_TERMS if t in combined]
    check(
        "statement_and_criteria_name_zero_targets",
        not found_terms,
        f"found={found_terms} (checked: {list(TARGET_TERMS)})",
    )
    numeric_tokens = [
        tok for tok in re.findall(r"\d+(?:\.\d+)?", criteria)
    ]
    check(
        "criteria_contain_zero_numeric_thresholds",
        not numeric_tokens,
        f"numeric_tokens_in_criteria={numeric_tokens}",
    )
    all_keys = set(entry.keys()) | set(verification.keys())
    found_keys = [k for k in TARGET_KEYS if k in all_keys]
    check(
        "entry_has_no_validation_spec_keys",
        not found_keys,
        f"found={found_keys} (checked: {list(TARGET_KEYS)})",
    )

    run_exact_demonstration()

    print()
    print("=== SYNTHETIC boolean fixture (criterion behavior only) ===")
    print("SYNTHETIC: the cases below are invented booleans, not real")
    print("submissions and not recordkeeping results. They demonstrate")
    print("only how the criterion as written behaves, and that a normative")
    print("ethical-responsibility claim is not lab-confirmable until it is")
    print("operationalized (population, intervention/policy, outcome metric,")
    print("data source, ethics review, confirmation protocol).")
    cases = [
        (
            "synthetic_vacuous_screen_plus_self_declared_review_passes",
            criterion_as_written(True, True),
            True,
            "SYNTHETIC vacuous screen + self-declared expert review: "
            "accepted as written, demonstrating the loophole",
        ),
        (
            "synthetic_no_evidence_control_fails",
            criterion_as_written(False, False),
            False,
            "SYNTHETIC no-evidence control: rejected, as expected",
        ),
    ]
    for name, got, expected, detail in cases:
        check(name, got == expected, f"{detail} (accepted={got})")

    # A normative claim with no operationalization has no lab-confirmable
    # form: every required operational element is absent, so the count of
    # operationalized elements is exactly 0.
    operational_elements = {
        "population": False,
        "intervention_or_policy": False,
        "outcome_metric": False,
        "data_source": False,
        "ethics_review": False,
        "confirmation_protocol": False,
    }
    n_operationalized = sum(1 for v in operational_elements.values() if v)
    check(
        "synthetic_normative_claim_has_zero_operationalized_elements",
        n_operationalized == 0,
        f"SYNTHETIC: ethical-responsibility claim as written "
        f"operationalizes {n_operationalized}/6 elements; no experiment "
        f"could confirm it without first operationalizing it",
    )


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    print(f"SOC-20302 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (catalog + exact demo)' if offline else 'live (Crossref + OpenAlex)'}")
    print()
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
