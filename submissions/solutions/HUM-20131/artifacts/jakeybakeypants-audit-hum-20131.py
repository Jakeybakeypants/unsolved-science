#!/usr/bin/env python3
"""Spec audit for HUM-20131 (Unsolved Science).

HUM-20131 catalogs "Paper Disputing Mismatch Theory Leaves Open Question"
(Science, 2013; DOI 10.1126/science.caredit.a1300134) as a tier3_hybrid_lab /
protocol_peer_review benchmark: "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab confirmation
or expert review", with verifier verifiers/pending/hum-20131.

This artifact demonstrates the acceptance criteria are not decidable as
written:

1. Live identity check (default mode): Crossref and OpenAlex must each
   confirm the work's title and 2013 publication year. A 404/429 from one
   provider is treated as SKIP; at least one provider must confirm.
2. Catalog checks: the shipped catalog entry carries a boilerplate
   statement, a tier3_hybrid_lab grade, a pending verifier, zero pinning
   keys in its verification object, and statement+criteria text naming no
   hypothesis/metric/dataset/protocol/pass bar.
3. Offline exact test (--offline): labeled SYNTHETIC fixtures proving the
   same synthetic submission receives opposite verdicts under different
   unstated readings of the criteria (lenient vs strict stage bars;
   lab-required vs expert-review-OR reading; stage-weighting rank flip).

All fixtures are SYNTHETIC and labeled as such. No claim is made about the
mismatch-theory debate itself; the audit concerns only the catalog spec.
Python 3.12 standard library only.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction

PROBLEM_ID = "HUM-20131"
DOI = "10.1126/science.caredit.a1300134"
EXPECTED_TITLE = "Paper Disputing Mismatch Theory Leaves Open Question"
EXPECTED_YEAR = 2013
SHARD = "web/data/shards/arts-humanities.json"

PINNING_KEYS = (
    "hypothesis", "metric", "dataset", "protocol", "threshold",
    "pass_bar", "assay", "sample_size", "control", "baseline",
)
PINNING_WORDS = (
    "hypothesis", "metric", "dataset", "assay", "threshold",
    "pass bar", "sample size", "control group", "protocol step",
)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def live_check():
    """Return (ok, lines). At least one provider must confirm title+year."""
    lines = []
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data["message"]
        title = (msg.get("title") or [""])[0].strip()
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        lines.append(f"Crossref: title={title!r} year={year} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as exc:
        lines.append(f"Crossref: HTTP {exc.code} -> SKIP")
    except Exception as exc:  # network etc.
        lines.append(f"Crossref: {type(exc).__name__} -> SKIP")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = (data.get("title") or "").strip()
        year = data.get("publication_year")
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        lines.append(f"OpenAlex: title={title!r} year={year} id={data.get('id')} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as exc:
        lines.append(f"OpenAlex: HTTP {exc.code} -> SKIP")
    except Exception as exc:
        lines.append(f"OpenAlex: {type(exc).__name__} -> SKIP")
    lines.append(f"providers confirmed: {confirmed} (need >= 1)")
    return confirmed >= 1, lines


def catalog_checks():
    """Verify the catalog entry has the unpinned tier3 grading."""
    lines = []
    ok = True
    data = json.load(open(SHARD))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if entry is None:
        return False, [f"catalog entry {PROBLEM_ID} not found in {SHARD}"]
    ver = entry.get("verification") or {}
    checks = [
        ("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab"),
        ("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review"),
        ("verifier pending", ver.get("verifier_repo") == "verifiers/pending/hum-20131"),
        ("statement is boilerplate 'Peer-reviewed open frontier'",
         entry.get("statement", "").startswith("Peer-reviewed open frontier")),
        ("source DOI matches", (entry.get("sources") or [{}])[0].get("url", "").endswith(DOI)),
    ]
    pinned = [k for k in PINNING_KEYS if k in ver]
    checks.append((f"verification object pinning keys: {pinned} (expect none)", not pinned))
    text = (entry.get("statement", "") + " " + ver.get("criteria", "")).lower()
    named = [w for w in PINNING_WORDS if w in text]
    checks.append((f"statement+criteria pinning terms: {named} (expect none)", not named))
    for label, passed in checks:
        lines.append(f"{label} -> {'PASS' if passed else 'FAIL'}")
        ok = ok and passed
    return ok, lines


def two_stage_verdict(screen, lab, screen_bar, lab_bar):
    """SYNTHETIC two-stage reading: both stages must meet their bars."""
    return screen >= screen_bar and lab >= lab_bar


def offline_tests():
    """Labeled SYNTHETIC fixtures proving opposite verdicts (exact fractions)."""
    lines = []
    ok = True

    def check(label, cond):
        nonlocal ok
        lines.append(f"SYNTHETIC {label} -> {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    # Fixture 1: lenient vs strict unstated stage bars flip the verdict.
    sub_screen, sub_lab = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(sub_screen, sub_lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(sub_screen, sub_lab, Fraction(4, 5), Fraction(3, 4))
    check(f"scores (7/10, 3/5): lenient bars (1/2,1/2)={lenient}, strict (4/5,3/4)={strict} (opposite)",
          lenient is True and strict is False)
    check("control (9/10, 9/10) passes both bar pairs",
          two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("control (0, 0) fails both bar pairs",
          not two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage_verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Fixture 2: the 'lab confirmation or expert review' disjunction is
    # unresolved: an expert-only submission passes the OR reading and
    # fails the lab-required reading.
    lab_done, expert_done = Fraction(0), Fraction(1)
    or_reading = lab_done == 1 or expert_done == 1
    lab_required = lab_done == 1
    check(f"expert-only (lab=0, expert=1): OR-reading={or_reading}, lab-required={lab_required} (opposite)",
          or_reading is True and lab_required is False)

    # Fixture 3: unspecified stage weighting flips the ranking of two
    # synthetic submissions.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_screen = lambda p: 9 * p[0] + 1 * p[1]   # screen-heavy: X=82, Y=50
    w_lab = lambda p: 1 * p[0] + 9 * p[1]      # lab-heavy:    X=18, Y=50
    check(f"X(9,1)/Y(5,5): screen-heavy {w_screen(x)}>{w_screen(y)}, lab-heavy {w_lab(x)}<{w_lab(y)} (rank flip)",
          w_screen(x) > w_screen(y) and w_lab(x) < w_lab(y))

    return ok, lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="skip live provider checks; run catalog + synthetic tests only")
    args = parser.parse_args()

    all_ok = True
    if not args.offline:
        ok, lines = live_check()
        print("[live source check]")
        for line in lines:
            print(" ", line)
        all_ok = all_ok and ok
    ok, lines = catalog_checks()
    print("[catalog checks]")
    for line in lines:
        print(" ", line)
    all_ok = all_ok and ok
    ok, lines = offline_tests()
    print("[offline exact test]")
    for line in lines:
        print(" ", line)
    all_ok = all_ok and ok
    print(f"OVERALL: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
