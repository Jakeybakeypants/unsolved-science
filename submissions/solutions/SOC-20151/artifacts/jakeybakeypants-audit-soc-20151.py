#!/usr/bin/env python3.12
"""
Spec audit artifact for SOC-20151 — Sustainable open innovation case study.

This script audits the CATALOG grading, not the Carlsberg / Green Fiber
Bottle case itself. The source paper (DOI 10.1108/bfj-07-2019-0534, 2020)
is a case-study / "lessons from" paper. The catalog grades it as a
tier3_hybrid_lab requiring "experimental lab confirmation or expert
review" without naming any hypothesis, population, intervention, metric,
dataset, or protocol, and the verifier is pending.

Live mode (default): verifies the source identity against Crossref and
OpenAlex, then runs the offline checks.
Offline mode (--offline): no network; checks the catalog text and
demonstrates with a clearly labeled SYNTHETIC fixture that the criterion
as written admits opposite verdicts for the same submission.

All synthetic numbers are fixtures invented for this audit. They are not
innovation data and prove nothing about Carlsberg; they prove the
acceptance criterion is undecidable as written.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request
from fractions import Fraction

DOI = "10.1108/bfj-07-2019-0534"
EXPECTED_FULL_TITLE = (
    "Sustainable open innovation to address a grand challenge: "
    "Lessons from Carlsberg and the Green Fiber Bottle"
)
EXPECTED_SHORT_TITLE = "Sustainable open innovation to address a grand challenge"
EXPECTED_YEAR = 2020
USER_AGENT = "UnsolvedScience-Audit/1.0 (Jakeybakeypants; Python urllib; spec-audit SOC-20151)"
PROBLEM_ID = "SOC-20151"


def normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def live_checks() -> bool:
    ok = True
    print("=== LIVE SOURCE CHECKS ===")
    # Crossref
    crossref_url = f"https://api.crossref.org/works/{DOI}"
    try:
        cr = fetch_json(crossref_url)
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        cr_title = titles[0] if titles else ""
        cr_year = None
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts")
            if dp and dp[0] and dp[0][0]:
                cr_year = int(dp[0][0])
                break
        print(f"Crossref URL: {crossref_url}")
        print(f"Crossref title: {cr_title!r}")
        print(f"Crossref year: {cr_year}")
        # Crossref carries the short title (no subtitle); accept exact short
        # title or full title, and record which one was seen.
        if normalize_title(cr_title) in (
            normalize_title(EXPECTED_SHORT_TITLE),
            normalize_title(EXPECTED_FULL_TITLE),
        ):
            print("PASS: Crossref title matches expected (short or full) title")
        else:
            print("FAIL: Crossref title does not match expected title")
            ok = False
        if cr_year == EXPECTED_YEAR:
            print("PASS: Crossref year == 2020")
        else:
            print(f"FAIL: Crossref year {cr_year} != 2020")
            ok = False
    except Exception as exc:  # network/API failure must be loud, not silent
        print(f"FAIL: Crossref request failed: {exc!r}")
        ok = False
    # OpenAlex
    openalex_url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        oa = fetch_json(openalex_url)
        oa_title = oa.get("display_name") or ""
        oa_year = oa.get("publication_year")
        print(f"OpenAlex URL: {openalex_url}")
        print(f"OpenAlex title: {oa_title!r}")
        print(f"OpenAlex year: {oa_year}")
        if normalize_title(oa_title) == normalize_title(EXPECTED_FULL_TITLE):
            print("PASS: OpenAlex title matches expected full title")
        else:
            print("FAIL: OpenAlex title does not match expected full title")
            ok = False
        if oa_year == EXPECTED_YEAR:
            print("PASS: OpenAlex year == 2020")
        else:
            print(f"FAIL: OpenAlex year {oa_year} != 2020")
            ok = False
    except Exception as exc:
        print(f"FAIL: OpenAlex request failed: {exc!r}")
        ok = False
    return ok


def load_catalog_entry() -> dict:
    here = pathlib.Path(__file__).resolve()
    # submissions/solutions/SOC-20151/artifacts/<this file> -> repo root is 4 up
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"FAIL: {PROBLEM_ID} not found in {shard}")


def offline_checks() -> bool:
    ok = True
    print("=== OFFLINE CATALOG CHECKS ===")
    entry = load_catalog_entry()
    title = entry.get("title", "")
    statement = entry.get("statement", "")
    verification = entry.get("verification") or {}
    tier = verification.get("tier", "")
    adapter = verification.get("adapter", "")
    criteria = verification.get("criteria", "")
    verifier_repo = verification.get("verifier_repo", "")
    print(f"Catalog title: {title!r}")
    print(f"Tier: {tier!r} adapter: {adapter!r} verifier: {verifier_repo!r}")
    print(f"Criteria: {criteria!r}")

    def check(label: str, cond: bool) -> None:
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'}: {label}")
        ok = ok and cond

    check("catalog title matches expected full title",
          normalize_title(title) == normalize_title(EXPECTED_FULL_TITLE))
    check("title carries case-study marker 'Lessons from'",
          "lessons from" in normalize_title(title))
    check("status is open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", tier == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", adapter == "protocol_peer_review")
    check("criteria mention lab confirmation", "lab confirmation" in criteria.lower())
    check("criteria contain unresolved disjunction 'or expert review'",
          "or expert review" in criteria.lower())
    check("verifier is pending (verifiers/pending/soc-20151)",
          verifier_repo == "verifiers/pending/soc-20151")

    # No pinned empirical target anywhere in statement + criteria.
    text = f"{statement} {criteria}".lower()
    pinned_terms = [
        "hypothesis", "population", "intervention", "metric", "dataset",
        "protocol", "participants", "sample size", "effect size",
        "threshold", "p-value", "randomized", "control group",
        "carlsberg", "green fiber", "bottle", "open innovation",
    ]
    found = [t for t in pinned_terms if t in text]
    print(f"Pinned-target terms found in statement+criteria: {found}")
    check("statement+criteria name no hypothesis/population/intervention/metric/dataset/protocol",
          found == [])

    print("=== SYNTHETIC FIXTURE (labeled synthetic; not innovation data) ===")
    # One fixed synthetic submission S with an exact score. The catalog
    # criterion offers two routes joined by "or" with no stated threshold:
    #   Reading A (expert review suffices): pass if score > 1/2.
    #   Reading B (lab confirmation required): pass if score > 7/10.
    # The same S must get opposite verdicts, proving undecidability.
    score = Fraction(3, 5)
    verdict_a = score > Fraction(1, 2)
    verdict_b = score > Fraction(7, 10)
    print(f"SYNTHETIC score S = {score}; Reading A (>1/2) pass={verdict_a}; "
          f"Reading B (>7/10) pass={verdict_b}")
    check("synthetic: same submission passes Reading A and fails Reading B",
          verdict_a is True and verdict_b is False)

    # Control: a score above both thresholds passes both readings, so the
    # flip is caused by the unstated threshold, not by broken arithmetic.
    control = Fraction(4, 5)
    check("synthetic control: 4/5 passes both readings",
          (control > Fraction(1, 2)) is True and (control > Fraction(7, 10)) is True)
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20151 spec audit artifact")
    parser.add_argument("--offline", action="store_true", help="skip network checks")
    args = parser.parse_args()
    ok = True
    if not args.offline:
        ok = live_checks() and ok
    ok = offline_checks() and ok
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
