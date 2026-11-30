#!/usr/bin/env python3.12
"""
Spec audit artifact for PHYS-21152 — geological scene for origin of life.

This script audits the CATALOG grading, not origin-of-life science.
The source paper (DOI 10.3389/fspas.2022.1095701, issued 2023) is a
review setting the geological scene and listing continuing open
questions about life's emergence. The catalog grades it as a
tier2_simulation docker_benchmark requiring "objectively beating the
public baseline" without naming any baseline, metric, dataset, seed
value, or simulation task.

Live mode (default): verifies source identity against Crossref and
OpenAlex, then runs the offline checks.
Offline mode (--offline): no network; checks the catalog text and
demonstrates with clearly labeled SYNTHETIC fixtures that the
criterion as written is undecidable:
  1) baseline-shopping flip (exact fractions), and
  2) metric-weighting rank flip (exact integers).

All synthetic numbers are fixtures invented for this audit. They are
not geochemistry data and prove nothing about real origin-of-life
scenarios; they prove the acceptance criterion admits opposite
verdicts for the same submission.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request
from fractions import Fraction

DOI = "10.3389/fspas.2022.1095701"
EXPECTED_TITLE = ("Setting the geological scene for the origin of life "
                  "and continuing open questions about its emergence")
EXPECTED_YEAR = 2023
USER_AGENT = "UnsolvedScience-Audit/1.0 (Jakeybakeypants; Python urllib; spec-audit PHYS-21152)"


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
    crossref_url = f"https://api.crossref.org/works/{DOI}"
    cr_title, cr_year = "", None
    try:
        cr = fetch_json(crossref_url)
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        cr_title = titles[0] if titles else ""
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts")
            if dp and dp[0] and dp[0][0]:
                cr_year = int(dp[0][0])
                break
        print(f"Crossref URL: {crossref_url}")
        print(f"Crossref title: {cr_title!r}")
        print(f"Crossref year: {cr_year}")
        if normalize_title(cr_title) == normalize_title(EXPECTED_TITLE):
            print("PASS: Crossref title matches expected title")
        else:
            print("FAIL: Crossref title does not match expected title")
            ok = False
        if cr_year == EXPECTED_YEAR:
            print("PASS: Crossref year == 2023")
        else:
            print(f"FAIL: Crossref year {cr_year} != 2023")
            ok = False
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: Crossref fetch failed: {exc!r}")
        ok = False

    openalex_url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        oa = fetch_json(openalex_url)
        oa_title = oa.get("display_name") or oa.get("title") or ""
        oa_year = oa.get("publication_year")
        print(f"OpenAlex URL: {openalex_url}")
        print(f"OpenAlex title: {oa_title!r}")
        print(f"OpenAlex year: {oa_year}")
        if normalize_title(oa_title) == normalize_title(EXPECTED_TITLE):
            print("PASS: OpenAlex title matches expected title")
        else:
            print("FAIL: OpenAlex title does not match expected title")
            ok = False
        if oa_year == EXPECTED_YEAR:
            print("PASS: OpenAlex year == 2023")
        else:
            print(f"FAIL: OpenAlex year {oa_year} != 2023")
            ok = False
        if cr_title and oa_title and normalize_title(cr_title) == normalize_title(oa_title):
            print("PASS: Crossref and OpenAlex titles agree")
        elif cr_title and oa_title:
            print("FAIL: Crossref and OpenAlex titles disagree")
            ok = False
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: OpenAlex fetch failed: {exc!r}")
        ok = False
    return ok


def find_catalog() -> pathlib.Path:
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if cand.exists():
            return cand
    raise FileNotFoundError("physical-sciences.json not found above artifact")


def offline_checks() -> bool:
    ok = True
    print("=== OFFLINE CATALOG CHECKS ===")
    data = json.loads(find_catalog().read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == "PHYS-21152"), None)
    if entry is None:
        print("FAIL: PHYS-21152 not found in catalog")
        return False
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    combined = (statement + " " + criteria).lower()

    def check(label, cond):
        nonlocal ok
        print(("PASS: " if cond else "FAIL: ") + label)
        ok = ok and cond

    check("catalog title matches source title",
          normalize_title(entry.get("title", "")) == normalize_title(EXPECTED_TITLE))
    check("status is open", entry.get("status") == "open")
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    check("criteria require beating the public baseline",
          "beating the public baseline" in criteria.lower())
    check("verifier is pending (verifiers/pending/phys-21152)",
          ver.get("verifier_repo") == "verifiers/pending/phys-21152")
    # No pinning: entry names no baseline/metric/dataset/seed/task specifics
    pinning_terms = ["baseline score", "baseline =", "metric:", "dataset:", "seed =", "seed:",
                     "dockerfile", "benchmark task", "held-out", "test split"]
    check("no pinning keys/terms in statement+criteria",
          not any(t in combined for t in pinning_terms))
    topic_terms = ["prebiotic", "hydrothermal", "vent", "geochemistry", "mineral", "rna",
                   "protocell", "hadean", "archean", "atmosphere", "ocean"]
    check("statement+criteria name no origin-of-life task specifics",
          not any(t in combined for t in topic_terms))
    check("statement is generic boilerplate (peer-reviewed open frontier)",
          "peer-reviewed open frontier" in statement.lower())

    print("=== SYNTHETIC FIXTURES (labeled synthetic; not geochemistry data) ===")
    # Fixture 1: baseline-shopping flip with exact fractions.
    # Same submission score S=3/5 beats weak baseline 1/2, loses to strong 7/10.
    s, weak, strong = Fraction(3, 5), Fraction(1, 2), Fraction(7, 10)
    beats_weak = s > weak
    beats_strong = s > strong
    print(f"SYNTHETIC Fixture 1: score={s} weak_baseline={weak} strong_baseline={strong} "
          f"beats_weak={beats_weak} beats_strong={beats_strong}")
    check("Fixture 1 flips verdict by baseline choice (criterion undecidable)",
          beats_weak is True and beats_strong is False)

    # Fixture 2: metric-weighting rank flip with exact integers.
    # Two candidate simulations X=(9,1), Y=(5,5) on two unstated metrics;
    # weightings W1=(9,1) and W2=(1,9) reverse the ranking.
    def score(vec, w):
        return vec[0] * w[0] + vec[1] * w[1]
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    print(f"SYNTHETIC Fixture 2: W1 X={score(x,w1)} Y={score(y,w1)}; "
          f"W2 X={score(x,w2)} Y={score(y,w2)}")
    check("Fixture 2 flips ranking by weighting choice (criterion undecidable)",
          score(x, w1) > score(y, w1) and score(x, w2) < score(y, w2))
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip network checks")
    args = ap.parse_args()
    ok = True
    if not args.offline:
        ok = live_checks() and ok
    ok = offline_checks() and ok
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
