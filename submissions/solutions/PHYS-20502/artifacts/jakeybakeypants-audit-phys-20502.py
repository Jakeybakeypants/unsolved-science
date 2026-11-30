#!/usr/bin/env python3.12
"""
Spec audit artifact for PHYS-20502 — Grand challenges in entomology.

This script audits the CATALOG grading, not the entomology priorities
themselves. The source paper (DOI 10.1111/icad.12637) is a
priorities/agenda paper. The catalog grades it as a tier2_simulation
docker_benchmark requiring "objectively beating the public baseline"
without naming any baseline, metric, dataset, seed value, or task.

Live mode (default): verifies the source identity against Crossref
and OpenAlex, then runs the offline checks.
Offline mode (--offline): no network; checks the catalog text and
demonstrates with clearly labeled SYNTHETIC fixtures that the
criterion as written is undecidable:
  1) baseline-shopping flip (exact fractions), and
  2) priority-rank flip under two allowed weightings (exact integers).

All synthetic numbers are fixtures invented for this audit. They are
not entomology data and prove nothing about real insects; they prove
the acceptance criterion admits opposite verdicts for the same
submission.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request
from fractions import Fraction

DOI = "10.1111/icad.12637"
EXPECTED_TITLE = "Grand challenges in entomology: Priorities for action in the coming decades"
EXPECTED_YEAR = 2023
USER_AGENT = "UnsolvedScience-Audit/1.0 (Jakeybakeypants; Python urllib; spec-audit PHYS-20502)"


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
        # year from issued / published / created
        cr_year = None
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
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        print(f"FAIL: Crossref fetch failed: {exc!r}")
        ok = False
        cr_title, cr_year = "", None

    # OpenAlex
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
        # Cross-source title agreement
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
    # submissions/solutions/PHYS-20502/artifacts/<this file> -> repo root is parents[4]
    candidates = []
    try:
        candidates.append(here.parents[4] / "web" / "data" / "shards" / "physical-sciences.json")
    except Exception:
        pass
    candidates.append(pathlib.Path.cwd() / "web" / "data" / "shards" / "physical-sciences.json")
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(f"Catalog shard not found; tried: {[str(c) for c in candidates]}")


def offline_checks() -> bool:
    ok = True
    print("=== OFFLINE CATALOG CHECKS (no network) ===")
    catalog_path = find_catalog()
    print(f"Catalog: {catalog_path}")
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    entry = next((x for x in data if x.get("id") == "PHYS-20502"), None)
    if entry is None:
        print("FAIL: PHYS-20502 not found in catalog")
        return False
    print(f"PASS: Found catalog entry PHYS-20502: {entry.get('title')!r}")

    verification = entry.get("verification") or {}
    criteria = verification.get("criteria") or ""
    statement = entry.get("statement") or ""
    verifier_repo = verification.get("verifier_repo") or ""
    print(f"Criteria: {criteria!r}")
    print(f"Statement: {statement!r}")
    print(f"Verifier: {verifier_repo!r}")
    print(f"Tier/adapter: {verification.get('tier')} / {verification.get('adapter')}")

    # (a) criteria contain "public baseline" (or "baseline")
    if "public baseline" in criteria.lower():
        print('PASS: (a) criteria contain "public baseline"')
    elif "baseline" in criteria.lower():
        print('PASS: (a) criteria contain "baseline"')
    else:
        print('FAIL: (a) criteria do not mention baseline')
        ok = False

    # (b) catalog entry names no baseline value / dataset / metric.
    # Transparent structural checks (not keyword guessing about science):
    #  b1: no dedicated pinning keys anywhere in entry/verification
    pin_keys = {"baseline", "baseline_value", "dataset", "metric", "seed", "tolerance", "task", "benchmark_task"}
    entry_keys = set(entry.keys()) | set(verification.keys())
    present_pins = sorted(pin_keys & entry_keys)
    if not present_pins:
        print(f"PASS: (b1) no pinning keys {sorted(pin_keys)} in entry/verification keys {sorted(entry_keys)}")
    else:
        print(f"FAIL: (b1) pinning keys present: {present_pins}")
        ok = False

    #  b2: criteria text contains no digit -> no numeric baseline/threshold is stated there.
    # (Statement's "(2023, 58 citations)" is bibliographic, not a baseline; criteria is the grading text.)
    if not re.search(r"\d", criteria):
        print("PASS: (b2) criteria text contains no digit (no numeric baseline value stated)")
    else:
        print("FAIL: (b2) criteria text contains a digit; a numeric value may be pinned")
        ok = False

    #  b3: criteria names no concrete metric from a small explicit list.
    metric_tokens = ["accuracy", "f1", "auc", "rmse", "mae", "precision", "recall", "log-loss", "log loss", "bleu", "rouge"]
    crit_lower = criteria.lower()
    found_metrics = [t for t in metric_tokens if t in crit_lower]
    if not found_metrics:
        print(f"PASS: (b3) criteria name no metric from {metric_tokens}")
    else:
        print(f"FAIL: (b3) criteria name metric(s): {found_metrics}")
        ok = False

    #  b4: no dataset is named: neither statement nor criteria contain the word "dataset",
    # and no dataset-identifying key exists (covered by b1). Also check for a seed *value*:
    # "fixed-seed" appears as a phrase but with no following number in criteria.
    combined = (statement + " " + criteria).lower()
    if "dataset" not in combined:
        print('PASS: (b4) statement+criteria never name a dataset (word "dataset" absent)')
    else:
        print('FAIL: (b4) statement+criteria mention "dataset"')
        ok = False
    if re.search(r"seed\s*[:=]?\s*\d", crit_lower):
        print("FAIL: (b4) criteria state a numeric seed value")
        ok = False
    else:
        print('PASS: (b4) criteria state no numeric seed value ("fixed-seed" is unpinned)')

    # (c) verifier is pending
    if "pending" in verifier_repo.lower():
        print(f"PASS: (c) verifier is pending: {verifier_repo!r}")
    else:
        print(f"FAIL: (c) verifier is not pending: {verifier_repo!r}")
        ok = False

    # --- Synthetic demonstration 1: baseline-shopping flip (exact fractions) ---
    print("=== SYNTHETIC FIXTURE 1: baseline-shopping (SYNTHETIC, not entomology data) ===")
    print("SYNTHETIC scores (higher is better, invented units):")
    # Fixed synthetic values, exact fractions.
    score_a = Fraction(3, 5)   # 0.6
    score_b = Fraction(2, 5)   # 0.4
    weak_baseline = Fraction(1, 2)    # 0.5, SYNTHETIC weak "public baseline"
    strong_baseline = Fraction(7, 10)  # 0.7, SYNTHETIC strong "public baseline"
    print(f"  SYNTHETIC Method A score = {score_a} (= {float(score_a)})")
    print(f"  SYNTHETIC Method B score = {score_b} (= {float(score_b)})")
    print(f"  SYNTHETIC weak baseline  = {weak_baseline} (= {float(weak_baseline)})")
    print(f"  SYNTHETIC strong baseline = {strong_baseline} (= {float(strong_baseline)})")

    a_beats_weak = score_a > weak_baseline
    a_beats_strong = score_a > strong_baseline
    b_beats_weak = score_b > weak_baseline
    b_beats_strong = score_b > strong_baseline
    print(f"  A > weak?   {score_a} > {weak_baseline} -> {a_beats_weak}")
    print(f"  A > strong? {score_a} > {strong_baseline} -> {a_beats_strong}")
    print(f"  B > weak?   {score_b} > {weak_baseline} -> {b_beats_weak}")
    print(f"  B > strong? {score_b} > {strong_baseline} -> {b_beats_strong}")
    # Exact cross-checks: 3/5 > 1/2 because 6 > 5; 3/5 < 7/10 because 30 < 35.
    assert (score_a.numerator * weak_baseline.denominator) > (weak_baseline.numerator * score_a.denominator)
    assert (score_a.numerator * strong_baseline.denominator) < (strong_baseline.numerator * score_a.denominator)
    if a_beats_weak and not a_beats_strong:
        print("PASS: SYNTHETIC verdict for the SAME Method A flips with baseline choice "
              "(beats weak baseline, loses to strong baseline) -> criterion is undecidable as written")
    else:
        print("FAIL: SYNTHETIC baseline flip did not occur")
        ok = False

    # --- Synthetic demonstration 2: priority-rank flip (exact integers) ---
    print("=== SYNTHETIC FIXTURE 2: priority-rank flip (SYNTHETIC, not entomology data) ===")
    print("SYNTHETIC priority themes with SYNTHETIC criterion scores (integers):")
    # Theme X: high impact, low feasibility. Theme Y: balanced. Invented for audit only.
    theme_x = {"impact": 9, "feasibility": 1}
    theme_y = {"impact": 5, "feasibility": 5}
    print(f"  SYNTHETIC Theme X: impact={theme_x['impact']}, feasibility={theme_x['feasibility']}")
    print(f"  SYNTHETIC Theme Y: impact={theme_y['impact']}, feasibility={theme_y['feasibility']}")
    # Two weightings both allowed because the catalog pins no weighting.
    w1 = {"impact": 9, "feasibility": 1}  # impact-heavy
    w2 = {"impact": 1, "feasibility": 9}  # feasibility-heavy
    x_w1 = theme_x["impact"] * w1["impact"] + theme_x["feasibility"] * w1["feasibility"]  # 82
    y_w1 = theme_y["impact"] * w1["impact"] + theme_y["feasibility"] * w1["feasibility"]  # 50
    x_w2 = theme_x["impact"] * w2["impact"] + theme_x["feasibility"] * w2["feasibility"]  # 18
    y_w2 = theme_y["impact"] * w2["impact"] + theme_y["feasibility"] * w2["feasibility"]  # 50
    print(f"  W1 impact-heavy (9,1): X={x_w1}, Y={y_w1} -> {'X>Y' if x_w1 > y_w1 else 'X<=Y'}")
    print(f"  W2 feasibility-heavy (1,9): X={x_w2}, Y={y_w2} -> {'Y>X' if y_w2 > x_w2 else 'Y<=X'}")
    if x_w1 > y_w1 and y_w2 > x_w2:
        print("PASS: SYNTHETIC priority rank flips under two allowed weightings "
              "(X wins under W1, Y wins under W2) -> no pinned weighting means no decidable 'priority' verdict")
    else:
        print("FAIL: SYNTHETIC rank flip did not occur")
        ok = False

    print("NOTE: Synthetic fixtures prove only that the catalog criterion admits opposite verdicts; "
          "they make no claim about real insects or real entomology priorities.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20502 spec audit artifact")
    parser.add_argument("--offline", action="store_true", help="Skip network; run offline checks only")
    args = parser.parse_args()

    if args.offline:
        print("Mode: OFFLINE (no network)")
        ok = offline_checks()
        print("OVERALL: PASS" if ok else "OVERALL: FAIL")
        return 0 if ok else 1

    print("Mode: LIVE (Crossref + OpenAlex, then offline checks)")
    live_ok = live_checks()
    offline_ok = offline_checks()
    ok = live_ok and offline_ok
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
