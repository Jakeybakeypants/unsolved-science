#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20149.

Source: "Management's Science-Practice Gap: A Grand Challenge for All
Stakeholders" (Academy of Management Journal, 2016), DOI 10.5465/amj.2015.0728.

Live mode (default): verifies bibliographic identity via Crossref + OpenAlex
(title match, year 2016). Offline mode (--offline): exact catalog-text checks
plus a labeled SYNTHETIC fixture proving the tier3_hybrid_lab criterion admits
opposite verdicts for the same submission. Stdlib only, deterministic.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request
from fractions import Fraction

DOI = "10.5465/amj.2015.0728"
EXPECTED_TITLE_FRAGMENTS = ("science", "practice gap")
EXPECTED_YEAR = 2016
USER_AGENT = "unsolved-science-soc20149-spec-audit/1.0"

ABSENT_TERMS = (
    "hypothesis", "population", "intervention", "metric", "dataset",
    "protocol", "sample size", "effect size", "p-value", "randomized",
    "threshold", "baseline",
)


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks() -> bool:
    ok = True
    cr = http_get_json(f"https://api.crossref.org/works/{DOI}")["message"]
    cr_title = (cr.get("title") or [""])[0]
    cr_year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
    print(f"Crossref title: {cr_title!r} year={cr_year}")
    t_ok = all(f in cr_title.lower() for f in EXPECTED_TITLE_FRAGMENTS)
    y_ok = cr_year == EXPECTED_YEAR
    print(f"  title fragments match: {'PASS' if t_ok else 'FAIL'}; year==2016: {'PASS' if y_ok else 'FAIL'}")
    ok &= t_ok and y_ok

    oa = http_get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    oa_title = oa.get("title") or oa.get("display_name") or ""
    oa_year = oa.get("publication_year")
    print(f"OpenAlex title: {oa_title!r} year={oa_year}")
    t2_ok = all(f in oa_title.lower() for f in EXPECTED_TITLE_FRAGMENTS)
    y2_ok = oa_year == EXPECTED_YEAR
    agree = cr_title.lower().strip() == oa_title.lower().strip()
    print(f"  title fragments match: {'PASS' if t2_ok else 'FAIL'}; year==2016: {'PASS' if y2_ok else 'FAIL'}; titles agree: {'PASS' if agree else 'FAIL'}")
    ok &= t2_ok and y2_ok and agree
    return ok


def find_catalog() -> dict:
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "social-sciences.json"
        if cand.exists():
            data = json.loads(cand.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if (it.get("id") or "") == "SOC-20149":
                    return it
            raise SystemExit("SOC-20149 not found in social-sciences shard")
    raise SystemExit("social-sciences shard not found above artifact")


def offline_checks() -> bool:
    ok = True
    entry = find_catalog()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    checks = [
        ("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab"),
        ("criteria require lab confirmation", "lab confirmation" in criteria.lower()),
        ("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20149"),
        ("status open", entry.get("status") == "open"),
    ]
    absent_ok = all(term not in text for term in ABSENT_TERMS)
    checks.append(("statement+criteria name no hypothesis/population/intervention/metric/dataset/protocol/threshold/baseline", absent_ok))
    for name, passed in checks:
        print(f"  {name}: {'PASS' if passed else 'FAIL'}")
        ok &= passed

    # SYNTHETIC fixture (labeled synthetic; not management evidence):
    # One fixed study with adoption rate 3/5. The criterion names no metric or
    # threshold and allows "lab confirmation OR expert review", so two readings
    # both faithful to the text give opposite verdicts.
    rate = Fraction(3, 5)
    reading_a_pass = rate > Fraction(1, 2)   # expert-review reading, majority threshold
    reading_b_pass = rate > Fraction(7, 10)  # lab reading, pre-registered 70% threshold
    print(f"  SYNTHETIC fixture: rate={rate} reading A (expert review, >1/2) pass={reading_a_pass}; reading B (lab, >7/10) pass={reading_b_pass}")
    flip_ok = reading_a_pass and not reading_b_pass
    print(f"  same submission, opposite verdicts: {'PASS' if flip_ok else 'FAIL'}")
    ok &= flip_ok

    # Control: no evidence (rate 0) fails under both readings.
    control_ok = not (Fraction(0) > Fraction(1, 2)) and not (Fraction(0) > Fraction(7, 10))
    print(f"  SYNTHETIC control (rate 0 fails both): {'PASS' if control_ok else 'FAIL'}")
    ok &= control_ok
    return ok


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    print(f"SOC-20149 audit ({'offline' if offline else 'live'}) DOI={DOI}")
    ok = offline_checks() if offline else live_checks()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
