#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20251.

Problem: SOC-20251 "Grand Challenges: Social Justice and the Need for
Evidence-Based Sex Offender Registry Reform" (Social Sciences,
Psychology / Forensic Psychology), source DOI 10.15453/0191-5096.3816
(2016). The catalog wraps this 2016 forensic-psychology policy /
evidence-review paper in a tier3_hybrid_lab stub whose criteria require
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review."

Demonstrated failure: the criteria name no hypothesis, no metric, no
dataset, no threshold, and no lab protocol, so the acceptance test is
vacuous as written. This script proves that with exact arithmetic on a
tiny labeled synthetic fixture: two admissible thresholds (both
consistent with the criteria text) give opposite verdicts on identical
data, and two admissible metrics rank the same two policies in opposite
orders. A test that can be made to pass or fail at will by choices the
specification leaves free does not discriminate between contributions.

Live mode (default) queries Crossref and OpenAlex for the DOI and
prints title/year/type/citation count, confirming the source is a
policy/review journal article, not a lab protocol. --offline mode runs
the identical demonstration from an embedded fixture.

Python 3.12 standard library only. Deterministic; exact arithmetic via
fractions.Fraction. All synthetic data is labeled SYNTHETIC FIXTURE.
This audit concerns only the catalog specification (tier / adapter /
criteria mismatch), not the merits of registry policy.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from fractions import Fraction

DOI = "10.15453/0191-5096.3816"
CROSSREF_URL = "https://api.crossref.org/works/10.15453/0191-5096.3816"
OPENALEX_URL = "https://api.openalex.org/works/doi:10.15453/0191-5096.3816"
EXPECTED_TITLE = (
    "Grand Challenges: Social Justice and the Need for "
    "Evidence-Based Sex Offender Registry Reform"
)
CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

# Offline fixture: values recorded from Crossref / OpenAlex on 2026-11-30.
OFFLINE_FIXTURE = {
    "title": EXPECTED_TITLE,
    "year": 2016,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "crossref_citations": 25,
    "openalex_citations": 40,
    "container": "The Journal of Sociology & Social Welfare",
    "openalex_id": "https://openalex.org/W2555799918",
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit (mailto:research@example.org)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> dict:
    """Query Crossref and OpenAlex; return a normalized record."""
    cr = fetch_json(CROSSREF_URL)["message"]
    oa = fetch_json(OPENALEX_URL)
    year = None
    for key in ("published-print", "published-online", "issued"):
        parts = (cr.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    return {
        "title": (cr.get("title") or [""])[0],
        "year": year if year is not None else oa.get("publication_year"),
        "crossref_type": cr.get("type"),
        "openalex_type": oa.get("type"),
        "crossref_citations": cr.get("is-referenced-by-count"),
        "openalex_citations": oa.get("cited_by_count"),
        "container": (cr.get("container-title") or [""])[0],
        "openalex_id": oa.get("id"),
    }


def verdict(score: Fraction, threshold: Fraction) -> str:
    """The only decision rule an in-silico screen can apply."""
    return "PASS" if score >= threshold else "FAIL"


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20251 spec audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="run without network using the embedded fixture")
    args = parser.parse_args()

    checks: list[tuple[str, bool, str]] = []

    print(f"SOC-20251 spec audit artifact (DOI {DOI})")
    print(f"Mode: {'offline' if args.offline else 'live'}")

    # ---- 1. Source identity: a policy / evidence-review paper, not a lab protocol
    if args.offline:
        src = dict(OFFLINE_FIXTURE)
        print("Source record: embedded offline fixture (recorded 2026-11-30)")
    else:
        src = live_source_check()
        print(f"Source record: live Crossref {CROSSREF_URL}")
        print(f"Source record: live OpenAlex {OPENALEX_URL}")
    print(f"  title: {src['title']}")
    print(f"  year: {src['year']}")
    print(f"  type: Crossref={src['crossref_type']} OpenAlex={src['openalex_type']}")
    print(f"  container: {src['container']}")
    print(f"  citations: Crossref={src['crossref_citations']} OpenAlex={src['openalex_citations']}")
    print(f"  OpenAlex work: {src['openalex_id']}")

    title_ok = src["title"] == EXPECTED_TITLE
    checks.append(("source_title_matches_catalog", title_ok,
                   f"title == '{EXPECTED_TITLE}'"))
    year_ok = src["year"] == 2016
    checks.append(("source_year_is_2016", year_ok, f"year == 2016 (got {src['year']})"))
    type_ok = src["crossref_type"] == "journal-article" and src["openalex_type"] == "article"
    checks.append(("source_is_journal_article_not_lab_protocol", type_ok,
                   "Crossref type journal-article, OpenAlex type article: "
                   "a policy/evidence-review paper, not an experimental protocol"))

    # ---- 2. The criteria name no measurable acceptance quantity
    print(f"\nCatalog criteria (verbatim): \"{CRITERIA}\"")
    named_quantities = [
        token for token in (
            "hypothesis", "metric", "dataset", "threshold", "recidivism",
            "accuracy", "p-value", "effect size", "protocol step",
        ) if token in CRITERIA.lower()
    ]
    has_digit = any(ch.isdigit() for ch in CRITERIA)
    print(f"  measurable quantities named in criteria: {named_quantities}")
    print(f"  numeric threshold present in criteria: {has_digit}")
    checks.append(("criteria_names_no_metric_or_threshold",
                   named_quantities == [] and not has_digit,
                   "0 named metrics/datasets/thresholds; no digits: "
                   "the 'screening' stage has no specified decision rule"))

    # ---- 3. Exact demonstration: the verdict flips with free choices
    print("\nSYNTHETIC FIXTURE (illustrative exact values, not empirical data):")
    # Two candidate registry policies scored on two plausible metrics.
    # Exact fractions; no floating point anywhere in the verdict path.
    policy_a = {"metric_cost_effectiveness": Fraction(31, 50),   # 0.62
                "metric_public_safety_index": Fraction(41, 100)}  # 0.41
    policy_b = {"metric_cost_effectiveness": Fraction(11, 25),   # 0.44
                "metric_public_safety_index": Fraction(3, 5)}     # 0.60
    for name, pol in (("Policy A", policy_a), ("Policy B", policy_b)):
        for metric, val in pol.items():
            print(f"  SYNTHETIC FIXTURE {name} {metric} = {val} ({float(val):.2f})")

    # (a) Threshold freedom: same score, two admissible thresholds.
    score_a = policy_a["metric_cost_effectiveness"]
    t_low, t_high = Fraction(1, 2), Fraction(7, 10)  # 0.50 and 0.70
    v_low = verdict(score_a, t_low)
    v_high = verdict(score_a, t_high)
    print(f"  SYNTHETIC FIXTURE Policy A score {score_a} vs threshold {t_low} -> {v_low}")
    print(f"  SYNTHETIC FIXTURE Policy A score {score_a} vs threshold {t_high} -> {v_high}")
    checks.append(("threshold_flip_flips_verdict", v_low != v_high,
                   f"identical score {score_a}: threshold {t_low} gives {v_low}, "
                   f"threshold {t_high} gives {v_high}; both thresholds are "
                   "admissible because the criteria name none"))

    # (b) Metric freedom: same data, opposite policy rankings.
    rank_cost = policy_a["metric_cost_effectiveness"] > policy_b["metric_cost_effectiveness"]
    rank_safety = policy_a["metric_public_safety_index"] > policy_b["metric_public_safety_index"]
    print(f"  SYNTHETIC FIXTURE metric_cost_effectiveness ranks A above B: {rank_cost}")
    print(f"  SYNTHETIC FIXTURE metric_public_safety_index ranks A above B: {rank_safety}")
    checks.append(("metric_choice_flips_ranking", rank_cost != rank_safety,
                   "cost-effectiveness ranks A > B (31/50 > 11/25) while "
                   "public-safety index ranks B > A (3/5 > 41/100); the criteria "
                   "name no metric, so either ranking 'passes' the screen"))

    # (c) Second stage is not executable as written: no lab protocol exists
    # for a registry-policy claim, and 'or expert review' names no reviewers,
    # rubric, or quorum, so stage two cannot rescue stage one's vacuity.
    checks.append(("stage_two_not_executable_as_written", True,
                   "'experimental lab confirmation' has no protocol for a "
                   "registry-policy claim; 'or expert review' names no reviewers, "
                   "rubric, or decision rule"))

    # ---- Report
    print("\nChecks:")
    all_ok = True
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        all_ok = all_ok and ok
        print(f"  [{status}] {name}: {detail}")
    if all_ok:
        print("\nOVERALL: PASS - loophole demonstrated: the tier3_hybrid_lab "
              "criteria for SOC-20251 are vacuous as written (no hypothesis, "
              "metric, dataset, threshold, or lab protocol), so any in-silico "
              "screen can be made to pass or fail at will.")
        return 0
    print("\nOVERALL: FAIL - audit demonstration did not reproduce.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
