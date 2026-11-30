#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20184 (Unsolved Science).

Catalog grades "How firms realign to tackle the grand challenge of climate
change: An innovation ecosystems perspective" (2023, DOI 10.1111/jpim.12687)
as tier3_hybrid_lab / protocol_peer_review: "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review." The verifier is verifiers/pending/soc-20184
and the statement is boilerplate: it names no hypothesis, metric, dataset,
threshold, or protocol. This artifact demonstrates the criteria failure
concretely.

Modes:
  live (default): verify source identity via Crossref + OpenAlex.
  --offline: exact rational fixtures (all SYNTHETIC, labeled) proving the
             two-stage criterion yields opposite verdicts under unstated bars
             and under the "lab confirmation OR expert review" disjunction.

No climate, firm-strategy, or innovation claim is made. Fixtures are
synthetic and say nothing about the source paper's findings.
"""

import json
import sys
import urllib.request
from fractions import Fraction

DOI = "10.1111/jpim.12687"
CATALOG_TITLE = (
    "How firms realign to tackle the grand challenge of climate change: "
    "An innovation ecosystems perspective"
)
CATALOG_YEAR = 2023


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm(title):
    return " ".join(title.lower().split()).strip(" .")


def live():
    ok = True
    providers_ok = 0
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = cr.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                years.append(parts[0][0])
        match = norm(title) == norm(CATALOG_TITLE) and CATALOG_YEAR in years
        print(f"Crossref: title={title!r} years={years} -> {'PASS' if match else 'FAIL'}")
        providers_ok += 1 if match else 0
        ok = ok and match
    except Exception as exc:  # noqa: BLE001
        print(f"Crossref: SKIP ({exc})")
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = oa.get("title") or oa.get("display_name") or ""
        year = oa.get("publication_year")
        match = norm(title) == norm(CATALOG_TITLE) and year == CATALOG_YEAR
        print(f"OpenAlex: title={title!r} year={year} id={oa.get('id')} -> {'PASS' if match else 'FAIL'}")
        providers_ok += 1 if match else 0
        ok = ok and match
    except Exception as exc:  # noqa: BLE001
        print(f"OpenAlex: SKIP ({exc})")
    ok = ok and providers_ok >= 1
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def offline():
    checks = []

    def check(name, cond):
        checks.append(cond)
        print(f"{'PASS' if cond else 'FAIL'}: {name}")

    # SYNTHETIC two-stage scores: (in-silico screening, lab confirmation).
    # The catalog states no pass bars for either stage, so the same
    # submission flips verdict depending on the unstated bars chosen.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screening >= Fraction(4, 5) and lab >= Fraction(3, 4)
    check("SYNTHETIC fixture: same scores pass lenient bars, fail strict bars",
          lenient and not strict)

    # Control: zero scores fail both readings.
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control: zero scores fail both readings",
          not (zero[0] >= Fraction(1, 2) and zero[1] >= Fraction(1, 2))
          and not (zero[0] >= Fraction(4, 5) and zero[1] >= Fraction(3, 4)))

    # The "experimental lab confirmation OR expert review" disjunction:
    # an expert-review-only submission (no lab stage at all) passes the
    # OR-reading and fails the lab-required reading.
    expert_only_lab = None  # no lab confirmation performed
    or_reading = expert_only_lab is not None or True  # expert review suffices
    lab_required = expert_only_lab is not None
    check("SYNTHETIC fixture: expert-only submission passes OR-reading, "
          "fails lab-required reading", or_reading and not lab_required)

    # Rank flip across unstated metric weightings (screening vs lab):
    # X(9,1) vs Y(5,5) with weights (9,1) -> 82>50; weights (1,9) -> 18<50.
    x_a = 9 * 9 + 1 * 1
    y_a = 9 * 5 + 1 * 5
    x_b = 1 * 9 + 9 * 1
    y_b = 1 * 5 + 9 * 5
    check("SYNTHETIC fixture: X/Y rank flips across metric weightings",
          x_a > y_a and x_b < y_b)

    ok = all(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
