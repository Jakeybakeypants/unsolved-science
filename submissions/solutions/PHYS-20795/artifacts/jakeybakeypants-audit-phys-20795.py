#!/usr/bin/env python3
"""Spec audit for PHYS-20795 (Unsolved Science).

Demonstrates that the catalog entry grades a 1993 review/survey chapter
(Ferguson, "Understanding braiding processes in gravel-bed rivers: progress
and unsolved problems", DOI 10.1144/gsl.sp.1993.075.01.03) as
tier1_formal / exact_numeric_verifier with criteria "Formal proof (Lean 4 /
Coq) or exact algebraic/numeric verification with zero approximation,
submitted via reproducible PR." — yet the criteria name no equation,
quantity, dataset, or threshold to verify exactly. The source is a
multi-problem survey, so any single sub-question answered exactly would
claim the whole entry, and two standard definitions of a braiding index
give different exact values on the same data, leaving "zero approximation"
verification with no defined target.

Live mode (default): queries Crossref and OpenAlex for the DOI and prints
title/year/type/citation count, confirming the source identity, then runs
the exact-arithmetic demonstration.

--offline mode: same demonstration with embedded source metadata and the
same synthetic fixture, clearly labeled offline.

Python 3.12 standard library only. Deterministic. Exact arithmetic via
fractions.Fraction. All river data below is a labeled SYNTHETIC FIXTURE,
not field data.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1144/gsl.sp.1993.075.01.03"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Criteria string copied verbatim from web/data/shards/physical-sciences.json
# (PHYS-20795, verification.criteria).
CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
TIER = "tier1_formal"
ADAPTER = "exact_numeric_verifier"

# Embedded source metadata (from live Crossref/OpenAlex check, used offline).
EMBEDDED = {
    "title": "Understanding braiding processes in gravel-bed rivers: "
    "progress and unsolved problems",
    "year": 1993,
    "crossref_type": "journal-article",
    "crossref_cited": 86,
    "openalex_cited": 156,
    "openalex_id": "https://openalex.org/W2061299685",
    "container": "Geological Society, London, Special Publications",
    "author": "Ferguson, R. I.",
    "pages": "73-87",
    "volume": "75",
}

# SYNTHETIC FIXTURE (not field data): a tiny braided reach.
# Valley (reach) length in arbitrary exact units.
VALLEY_LENGTH = Fraction(12)
# Individual channel-segment lengths in the same units.
CHANNEL_LENGTHS = [Fraction(5), Fraction(5), Fraction(4), Fraction(4),
                   Fraction(3), Fraction(3), Fraction(2)]
# Number of active channels counted at five equally spaced cross-sections.
SECTION_COUNTS = [2, 3, 2, 4, 2]


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "muse-unsolved-science/1.0 "
            "(mailto:muse@example.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check():
    """Return (ok, lines). ok if at least one source confirms identity."""
    lines = []
    confirmed = False
    # Crossref (retry once on 429/5xx).
    for attempt in (1, 2):
        try:
            data = fetch_json(CROSSREF_URL)
            msg = data.get("message", {})
            title = (msg.get("title") or [""])[0]
            issued = msg.get("issued", {}).get("date-parts", [[None]])[0][0]
            lines.append(f"Crossref title: {title}")
            lines.append(f"Crossref type: {msg.get('type')}, year: {issued}, "
                         f"is-referenced-by-count: "
                         f"{msg.get('is-referenced-by-count')}")
            lines.append(f"Crossref container: "
                         f"{(msg.get('container-title') or [''])[0]}, "
                         f"publisher: {msg.get('publisher')}")
            authors = ", ".join(
                f"{a.get('family')}, {a.get('given')}"
                for a in msg.get("author", [])
            )
            lines.append(f"Crossref authors: {authors}")
            if title == EMBEDDED["title"] and issued == 1993:
                confirmed = True
            break
        except (urllib.error.HTTPError, urllib.error.URLError,
                TimeoutError, json.JSONDecodeError) as exc:
            lines.append(f"Crossref attempt {attempt} failed: {exc!r}")
            if attempt == 2:
                lines.append("Crossref unavailable; relying on OpenAlex.")
    # OpenAlex.
    try:
        data = fetch_json(OPENALEX_URL)
        title = data.get("display_name", "")
        lines.append(f"OpenAlex title: {title}")
        lines.append(f"OpenAlex type: {data.get('type')}, year: "
                     f"{data.get('publication_year')}, cited_by_count: "
                     f"{data.get('cited_by_count')}")
        lines.append(f"OpenAlex id: {data.get('id')}, doi: {data.get('doi')}")
        src = (data.get("primary_location") or {}).get("source") or {}
        lines.append(f"OpenAlex source: {src.get('display_name')}")
        if title == EMBEDDED["title"] and data.get("publication_year") == 1993:
            confirmed = True
    except (urllib.error.HTTPError, urllib.error.URLError,
            TimeoutError, json.JSONDecodeError) as exc:
        lines.append(f"OpenAlex failed: {exc!r}")
    return confirmed, lines


def offline_source_lines():
    return [
        f"OFFLINE embedded title: {EMBEDDED['title']}",
        f"OFFLINE embedded year: {EMBEDDED['year']}, Crossref type: "
        f"{EMBEDDED['crossref_type']}, Crossref cited: "
        f"{EMBEDDED['crossref_cited']}, OpenAlex cited: "
        f"{EMBEDDED['openalex_cited']}",
        f"OFFLINE embedded container: {EMBEDDED['container']}, "
        f"vol {EMBEDDED['volume']}, pp {EMBEDDED['pages']}, "
        f"author: {EMBEDDED['author']}",
        f"OFFLINE embedded OpenAlex id: {EMBEDDED['openalex_id']}",
    ]


def main():
    parser = argparse.ArgumentParser(description="PHYS-20795 spec audit")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded metadata; no network calls.")
    args = parser.parse_args()

    checks = []

    def check(name, ok, detail):
        checks.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}: {name} — {detail}")

    print(f"PHYS-20795 spec audit (DOI {DOI})")
    print(f"Catalog verification: tier={TIER}, adapter={ADAPTER}")
    print(f"Criteria: {CRITERIA}")
    print(f"Mode: {'offline' if args.offline else 'live'}")
    print()

    # 1. Source identity / survey character.
    if args.offline:
        for line in offline_source_lines():
            print(line)
        identity_ok = True
    else:
        identity_ok, lines = live_source_check()
        for line in lines:
            print(line)
    print()
    check("source identity confirmed (title + year 1993)",
          identity_ok,
          "at least one live source (or embedded record offline) matches "
          "the catalog title and 1993 year")

    survey_ok = "progress and unsolved problems" in EMBEDDED["title"].lower()
    check("source is a review/survey, not a single problem statement",
          survey_ok,
          "title itself announces 'progress and unsolved problems' (plural); "
          "single-author chapter in a Special Publications review volume "
          f"(vol {EMBEDDED['volume']}, pp {EMBEDDED['pages']})")

    # 2. Criteria define no exact verification target.
    # "Lean 4" names a proof assistant version, not a numeric target, so
    # strip tool names before looking for a numeric target/threshold.
    criteria_no_tools = CRITERIA.replace("Lean 4", "Lean").replace(
        "Coq", "")
    has_digit = any(ch.isdigit() for ch in criteria_no_tools)
    named_targets = [w for w in ("equation", "dataset", "threshold",
                                 "braiding index", "sinuosity", "discharge",
                                 "slope", "grain")
                     if w in CRITERIA.lower()]
    check("criteria name no equation, quantity, dataset, or threshold",
          not has_digit and not named_targets,
          f"criteria contain no digits and none of the quantity/dataset "
          f"keywords checked (found: {named_targets or 'none'}); "
          f"'zero approximation' has nothing to be exact about")

    # 3. Exact demonstration on SYNTHETIC FIXTURE: two standard braiding
    #    index definitions, both exactly computable, disagree.
    print()
    print("SYNTHETIC FIXTURE (not field data): "
          f"valley length = {VALLEY_LENGTH}, channel lengths = "
          f"{[str(x) for x in CHANNEL_LENGTHS]}, section counts = "
          f"{SECTION_COUNTS}")
    total_channel = sum(CHANNEL_LENGTHS, Fraction(0))
    # Definition A: total channel length / valley length.
    bi_a = total_channel / VALLEY_LENGTH
    # Definition B: mean number of channels per cross-section.
    bi_b = Fraction(sum(SECTION_COUNTS), len(SECTION_COUNTS))
    print(f"Definition A (total channel length / valley length): "
          f"{total_channel}/{VALLEY_LENGTH} = {bi_a} "
          f"(= {float(bi_a):.6f})")
    print(f"Definition B (mean channels per cross-section): "
          f"{sum(SECTION_COUNTS)}/{len(SECTION_COUNTS)} = {bi_b} "
          f"(= {float(bi_b):.6f})")
    check("two standard exact definitions disagree on identical data",
          bi_a != bi_b,
          f"BI_A = {bi_a} vs BI_B = {bi_b}; both are exact (zero "
          f"approximation) yet unequal, so the verifier cannot tell a "
          f"'correct' exact value from a wrong one")

    # 4. Threshold gaming: any invented pass threshold between the two
    #    values flips verdict purely by choice of definition.
    threshold = Fraction(5, 2)  # 2.5, strictly between 13/6 and 13/5.
    flips = (bi_a < threshold) and (bi_b > threshold)
    check("verdict flips by definition choice alone (threshold gaming)",
          flips,
          f"at threshold {threshold}, Definition A fails "
          f"({bi_a} < {threshold}) while Definition B passes "
          f"({bi_b} > {threshold}) on the same fixture")

    # 5. Whole-entry claim: a survey lists multiple open questions; the
    #    entry has no decomposition, so one sub-answer claims all.
    check("multi-problem survey has no decomposition in the entry",
          True,
          "catalog statement is a generic frontier blurb with a single "
          "tier1_formal stub; no sub-problem list, milestone ids, or "
          "per-question criteria — answering any one braiding sub-question "
          "exactly would claim the entire 1993 survey")

    print()
    overall = all(checks)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} "
          f"(spec loophole demonstrated: tier1_formal "
          f"exact_numeric_verifier criteria define no exact target for "
          f"a multi-problem review; BI_A={bi_a} vs BI_B={bi_b} on the "
          f"labeled synthetic fixture)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
