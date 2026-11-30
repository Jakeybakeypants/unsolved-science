#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20217 (Unsolved Science).

Problem: SOC-20217 -- "Grand Challenges of Smart Technology for Older Adults"
(2025; DOI 10.1080/10447318.2025.2457003).

The catalog grades this grand-challenges paper `tier3_hybrid_lab` /
`protocol_peer_review` with criteria "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab confirmation or
expert review." and a pending verifier, but the entry names no hypothesis,
metric, dataset, threshold, pass bar, protocol, or stage weighting. This
artifact demonstrates that gap mechanically:

  * Catalog checks read web/data/shards/social-sciences.json and verify the
    record's tier/adapter/verifier/criteria, that the verification object
    carries zero pinning keys, and that statement+criteria name no pinning
    term.
  * SYNTHETIC exact-fraction fixtures (clearly labeled synthetic; not data
    from the paper) show the same two-stage submission receiving opposite
    verdicts under two unstated-but-plausible bars, an expert-only submission
    flipping on the unresolved "lab confirmation or expert review"
    disjunction, and a ranking flip across unstated stage weightings.
  * Live mode additionally verifies the source identity (title + year) via
    the Crossref and OpenAlex APIs. At least one provider must confirm;
    HTTP 429/404 and network errors are treated as SKIP.

Usage:
    python3.12 jakeybakeypants-audit-soc-20217.py            # live checks
    python3.12 jakeybakeypants-audit-soc-20217.py --offline  # offline only

Exit code 0 and "OVERALL: PASS" on success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20217"
EXPECTED_TITLE = "Grand Challenges of Smart Technology for Older Adults"
EXPECTED_YEAR = 2025
DOI = "10.1080/10447318.2025.2457003"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
EXPECTED_VERIFICATION_KEYS = {
    "tier",
    "adapter",
    "verifier_repo",
    "criteria",
    "compute_runs_on",
}
PINNING_TERMS = [
    "hypothesis",
    "claim",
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
    "stage weighting",
    "baseline",
    "seed",
    "endpoint",
    "significance",
    "intervention",
    "outcome measure",
    "measurement",
    "population",
]

RESULTS = []  # (status, label) with status in PASS/FAIL/SKIP


def check(ok, label):
    RESULTS.append(("PASS" if ok else "FAIL", label))
    print(f"{'PASS' if ok else 'FAIL'}: {label}")


def skip(label):
    RESULTS.append(("SKIP", label))
    print(f"SKIP: {label}")


def normalize_title(text):
    return re.sub(r"[^a-z0-9 ]", "", (text or "").lower()).split()


def titles_match(a, b):
    return normalize_title(a) == normalize_title(b)


# --------------------------------------------------------------------------
# Catalog checks
# --------------------------------------------------------------------------

def find_shard():
    here = Path(__file__).resolve()
    # artifacts -> SOC-20217 -> solutions -> submissions -> repo root
    candidates = [
        here.parents[4] / "web" / "data" / "shards" / "social-sciences.json",
        Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def catalog_checks():
    shard = find_shard()
    if shard is None:
        skip("catalog shard social-sciences.json not found; catalog checks skipped")
        return
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    record = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check(record is not None, f"catalog record {PROBLEM_ID} exists")
    if record is None:
        return

    check(record.get("title") == EXPECTED_TITLE, "catalog title matches expected title")
    check(record.get("publication_year") == EXPECTED_YEAR, "catalog year is 2025")
    check(record.get("status") == "open", "catalog status is open")
    check(
        record.get("spec_audit") == "community_audit_needed",
        "entry flags spec_audit: community_audit_needed",
    )
    check(
        "Peer-reviewed open frontier" in (record.get("statement") or ""),
        "statement is boilerplate ('Peer-reviewed open frontier...')",
    )

    verification = record.get("verification") or {}
    check(verification.get("tier") == "tier3_hybrid_lab", "tier is tier3_hybrid_lab")
    check(
        verification.get("adapter") == "protocol_peer_review",
        "adapter is protocol_peer_review",
    )
    check(
        verification.get("verifier_repo") == "verifiers/pending/soc-20217",
        "verifier is pending (verifiers/pending/soc-20217)",
    )
    check(
        verification.get("criteria") == EXPECTED_CRITERIA,
        "criteria is the generic two-stage boilerplate",
    )
    check(
        set(verification.keys()) == EXPECTED_VERIFICATION_KEYS,
        "verification object has zero pinning keys (only adapter/compute_runs_on/criteria/tier/verifier_repo)",
    )

    text = f"{record.get('statement') or ''} {verification.get('criteria') or ''}".lower()
    present = [term for term in PINNING_TERMS if term in text]
    check(
        present == [],
        f"statement+criteria name no pinning term (present={present})",
    )

    source_urls = [s.get("url", "") for s in record.get("sources") or []]
    check(
        any(DOI in url for url in source_urls),
        "catalog source cites the DOI",
    )


# --------------------------------------------------------------------------
# SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic)
# --------------------------------------------------------------------------

def two_stage_verdict(scores, bars):
    """scores/bars are (stage1, stage2) Fractions. Pass iff both stages clear their bar."""
    return scores[0] >= bars[0] and scores[1] >= bars[1]


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; not data from the paper) ---")

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # Same submission, opposite verdicts under unstated bars.
    submission = (Fraction(7, 10), Fraction(3, 5))
    check(
        two_stage_verdict(submission, lenient) is True,
        "SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
    )
    check(
        two_stage_verdict(submission, strict) is False,
        "SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4) -- opposite verdict",
    )

    # Controls: clear pass and clear fail agree under both bars.
    strong = (Fraction(9, 10), Fraction(9, 10))
    check(
        two_stage_verdict(strong, lenient) and two_stage_verdict(strong, strict),
        "SYNTHETIC control (9/10, 9/10) passes both bar sets",
    )
    zero = (Fraction(0), Fraction(0))
    check(
        not two_stage_verdict(zero, lenient) and not two_stage_verdict(zero, strict),
        "SYNTHETIC control (0, 0) fails both bar sets",
    )

    # Unresolved disjunction: "experimental lab confirmation or expert review".
    expert_only = {"screening": Fraction(1), "lab": Fraction(0), "expert": Fraction(1)}
    or_reading = expert_only["screening"] >= 1 and (
        expert_only["lab"] >= 1 or expert_only["expert"] >= 1
    )
    lab_required = expert_only["screening"] >= 1 and expert_only["lab"] >= 1
    check(
        or_reading is True and lab_required is False,
        "SYNTHETIC expert-only submission (screening 1, lab 0, expert 1) passes OR-reading, fails lab-required reading",
    )

    # Unstated stage weighting flips the ranking of two submissions.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(scores, weights):
        total = weights[0] + weights[1]
        return (weights[0] * scores[0] + weights[1] * scores[1]) / total

    w_screen = (Fraction(9), Fraction(1))
    w_confirm = (Fraction(1), Fraction(9))
    check(
        weighted(x, w_screen) == Fraction(41, 50) and weighted(y, w_screen) == Fraction(1, 2),
        "SYNTHETIC weighting (9,1): X=41/50 > Y=1/2",
    )
    check(
        weighted(x, w_confirm) == Fraction(9, 50) and weighted(y, w_confirm) == Fraction(1, 2),
        "SYNTHETIC weighting (1,9): X=9/50 < Y=1/2 -- rank flip",
    )


# --------------------------------------------------------------------------
# Live source identity checks (Crossref + OpenAlex)
# --------------------------------------------------------------------------

def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (UnsolvedScience spec audit)"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def year_ok(years):
    """Return (ok, note). Exact year, or off-by-one (print vs online) with note."""
    if not years:
        return False, "no years registered"
    if EXPECTED_YEAR in years:
        return True, f"years={sorted(set(years))}"
    if any(abs(y - EXPECTED_YEAR) == 1 for y in years):
        return True, f"years={sorted(set(years))} (off-by-one tolerated)"
    return False, f"years={sorted(set(years))}"


def check_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skip(f"Crossref HTTP {exc.code} -- treated as SKIP")
            return "SKIP"
        skip(f"Crossref HTTP {exc.code} -- treated as SKIP")
        return "SKIP"
    except Exception as exc:  # network errors etc.
        skip(f"Crossref unreachable ({type(exc).__name__}) -- treated as SKIP")
        return "SKIP"

    message = data.get("message") or {}
    titles = message.get("title") or []
    title_ok = any(titles_match(t, EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("published-print", "published-online", "issued", "published"):
        parts = (message.get(key) or {}).get("date-parts") or []
        for part in parts:
            if part and isinstance(part[0], int):
                years.append(part[0])
    y_ok, y_note = year_ok(years)
    if title_ok and y_ok:
        check(True, f"Crossref CONFIRMED: exact title match, {y_note}")
        return "CONFIRMED"
    check(False, f"Crossref mismatch: title_ok={title_ok}, {y_note}")
    return "FAILED"


def check_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        skip(f"OpenAlex HTTP {exc.code} -- treated as SKIP")
        return "SKIP"
    except Exception as exc:
        skip(f"OpenAlex unreachable ({type(exc).__name__}) -- treated as SKIP")
        return "SKIP"

    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    work_id = data.get("id", "")
    title_ok = titles_match(title, EXPECTED_TITLE)
    y_ok, y_note = year_ok([year] if isinstance(year, int) else [])
    if title_ok and y_ok:
        check(True, f"OpenAlex CONFIRMED ({work_id}): exact title match, {y_note}")
        return "CONFIRMED"
    check(False, f"OpenAlex mismatch: title_ok={title_ok}, {y_note}")
    return "FAILED"


def live_checks():
    outcomes = [check_crossref(), check_openalex()]
    confirmed = outcomes.count("CONFIRMED")
    failed = outcomes.count("FAILED")
    skipped = outcomes.count("SKIP")
    print(f"source check summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check(confirmed >= 1, "at least one provider confirms source identity")
    check(failed == 0, "no provider contradicts source identity")


# --------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="skip live Crossref/OpenAlex checks",
    )
    args = parser.parse_args()

    catalog_checks()
    synthetic_fixtures()
    if args.offline:
        print("offline mode: live source checks skipped")
    else:
        live_checks()

    total = len(RESULTS)
    passed = sum(1 for status, _ in RESULTS if status == "PASS")
    failed = sum(1 for status, _ in RESULTS if status == "FAIL")
    ok = failed == 0 and passed > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
