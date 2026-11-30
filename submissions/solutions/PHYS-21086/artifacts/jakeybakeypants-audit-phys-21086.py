#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21086 (Unsolved Science).

Catalog entry PHYS-21086 grades "Contact angles: history of over 200 years
of open questions" (2019, DOI 10.1680/jsuin.19.00007) as tier3_hybrid_lab
with criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review.",
but the entry names no hypothesis, metric, dataset, threshold, pass bar,
or protocol, and its verifier is still pending
(verifiers/pending/phys-21086). The source is a history paper, so no
lab-confirmable claim is on record in the entry.

Live mode (default): verifies the source paper's identity (title + year)
against Crossref and OpenAlex. Requires at least one provider to CONFIRM;
HTTP 429/404 and network errors are treated as SKIP.

Offline mode (--offline): reads the catalog record from
web/data/shards/physical-sciences.json and runs catalog checks plus
SYNTHETIC exact-fraction fixtures proving that the literal criteria admit
opposite verdicts under unstated pass bars, an unresolved
lab-vs-expert-review disjunction, and unstated stage weightings. All
fixtures are synthetic; no claim about the source paper's subject matter
is made.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1680/jsuin.19.00007"
EXPECTED_TITLE = "Contact angles: history of over 200 years of open questions"
EXPECTED_YEAR = 2019
PROBLEM_ID = "PHYS-21086"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:noreply@example.invalid)"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    """Return (status, detail) with status in CONFIRMED/SKIP/FAILED."""
    url = "https://api.crossref.org/works/" + DOI
    try:
        data = fetch_json(url)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code} for DOI {DOI}"
        return "FAILED", f"Crossref HTTP {e.code} for DOI {DOI}"
    except Exception as e:  # network error, timeout, bad JSON, ...
        return "SKIP", f"Crossref unreachable: {e!r}"
    titles = data.get("title") or []
    title_ok = any(norm(t) == norm(EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("issued", "published-print", "published-online"):
        parts = (data.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    # Accept print-vs-online year differences with a note.
    year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    detail = f"Crossref title={'match' if title_ok else 'MISMATCH'} years={years}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAILED", detail


def check_openalex():
    """Return (status, detail) with status in CONFIRMED/SKIP/FAILED."""
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code} for DOI {DOI}"
        return "FAILED", f"OpenAlex HTTP {e.code} for DOI {DOI}"
    except Exception as e:  # network error, timeout, bad JSON, ...
        return "SKIP", f"OpenAlex unreachable: {e!r}"
    title_ok = norm(data.get("title")) == norm(EXPECTED_TITLE) or norm(
        data.get("display_name")
    ) == norm(EXPECTED_TITLE)
    year = data.get("publication_year")
    year_ok = year == EXPECTED_YEAR or (year is not None and abs(year - EXPECTED_YEAR) <= 1)
    detail = f"OpenAlex {data.get('id')} title={'match' if title_ok else 'MISMATCH'} year={year}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAILED", detail


def live_mode():
    results = [("Crossref",) + check_crossref(), ("OpenAlex",) + check_openalex()]
    confirmed = 0
    failed = 0
    for name, status, detail in results:
        print(f"{name}: {status} ({detail})")
        if status == "CONFIRMED":
            confirmed += 1
        elif status == "FAILED":
            failed += 1
    if confirmed >= 1 and failed == 0:
        print(f"OVERALL: PASS (confirmed={confirmed}, failed={failed})")
        return 0
    print(f"OVERALL: FAIL (confirmed={confirmed}, failed={failed})")
    return 1


# --------------------------------------------------------------------------
# Offline mode: catalog checks + SYNTHETIC exact-fraction fixtures.
# --------------------------------------------------------------------------

PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "protocol",
    "sample size",
    "assay",
    "control group",
    "effect size",
    "tolerance",
    "weighting",
    "baseline",
    "seed",
]

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
    return bool(ok)


def catalog_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = catalog_record()
    check("catalog record PHYS-21086 found", rec is not None)
    if rec is None:
        return
    check("catalog title matches", rec.get("title") == EXPECTED_TITLE)
    check("catalog year is 2019", rec.get("publication_year") == EXPECTED_YEAR)
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/phys-21086")
    check("criteria text is the boilerplate two-stage text", ver.get("criteria") == EXPECTED_CRITERIA)
    pinning_keys = set(ver) - {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    check("verification object has zero pinning keys", not pinning_keys)
    text = (rec.get("statement") or "") + " " + (ver.get("criteria") or "")
    found = [
        term
        for term in PINNING_TERMS
        if re.search(r"\b" + re.escape(term) + r"\b", text, re.IGNORECASE)
    ]
    check(f"statement+criteria name no pinning terms (found: {found})", not found)
    check("entry flags spec_audit community_audit_needed", rec.get("spec_audit") == "community_audit_needed")


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; no claim about the paper) ---")

    # Fixture 1: same stage scores, opposite verdicts under unstated bars.
    stage1, stage2 = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    passes_lenient = stage1 >= lenient[0] and stage2 >= lenient[1]
    passes_strict = stage1 >= strict[0] and stage2 >= strict[1]
    check(
        "SYNTHETIC: scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
        passes_lenient,
    )
    check(
        "SYNTHETIC: same scores (7/10, 3/5) fail strict bars (4/5, 3/4) -> opposite verdict",
        not passes_strict,
    )

    # Controls: extreme scores agree under both bar sets.
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check(
        "SYNTHETIC control: (9/10, 9/10) passes both bar sets",
        hi[0] >= strict[0] and hi[1] >= strict[1],
    )
    check(
        "SYNTHETIC control: (0, 0) fails both bar sets",
        not (lo[0] >= lenient[0] and lo[1] >= lenient[1]),
    )

    # Fixture 2: expert-only submission flips on the unresolved disjunction.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check(
        "SYNTHETIC: expert-only submission passes OR-reading of 'lab confirmation or expert review'",
        or_reading,
    )
    check(
        "SYNTHETIC: expert-only submission fails lab-required reading -> opposite verdict",
        not lab_required,
    )

    # Fixture 3: unstated stage weighting flips the ranking.
    # Integer weights keep the totals exact integers: 82 > 50 vs 18 < 50.
    x = (9, 1)
    y = (5, 5)
    w_first = (9, 1)
    w_second = (1, 9)
    x_a = w_first[0] * x[0] + w_first[1] * x[1]
    y_a = w_first[0] * y[0] + w_first[1] * y[1]
    x_b = w_second[0] * x[0] + w_second[1] * x[1]
    y_b = w_second[0] * y[0] + w_second[1] * y[1]
    check(
        f"SYNTHETIC: X(9,1) beats Y(5,5) under weighting (9,1): {x_a} > {y_a}",
        x_a > y_a,
    )
    check(
        f"SYNTHETIC: X(9,1) loses to Y(5,5) under weighting (1,9): {x_b} < {y_b} -> rank flip",
        x_b < y_b,
    )


def offline_mode():
    catalog_checks()
    synthetic_fixtures()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


def main(argv):
    if "--offline" in argv:
        return offline_mode()
    return live_mode()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
