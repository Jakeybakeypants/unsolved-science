#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20050.

Demonstrates that the catalog entry for HUM-20050 ("The Major Unsolved
Problem in Biology", Scientific American, 2004, DOI
10.1038/scientificamerican0304-103) is graded tier3_hybrid_lab /
protocol_peer_review requiring "experimental lab confirmation or expert
review", while naming no hypothesis, metric, dataset, or protocol, with
verifier verifiers/pending/hum-20050. The two-stage criteria therefore
admit opposite verdicts under unstated pass bars, and the "lab
confirmation OR expert review" disjunction is itself ambiguous.

Live mode (default): verifies the source identity against Crossref and
OpenAlex (title + year). A provider returning HTTP 429 is treated as SKIP;
at least one provider must confirm.

Offline mode (--offline): exact-fraction synthetic fixtures, labeled
SYNTHETIC. No biology claim is made.

Stdlib only. Prints "OVERALL: PASS" and exits 0 on success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1038/scientificamerican0304-103"
EXPECTED_TITLE = "The Major Unsolved Problem in Biology"
EXPECTED_YEAR = 2004
PROBLEM_ID = "HUM-20050"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)


def http_get_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "UnsolvedScience-audit/1.0 "
            "(mailto:jakeybakeypants@users.noreply.github.com)"
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def live_check():
    confirmed = 0
    # Crossref
    try:
        data = http_get_json(
            "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        )
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and titles[0].strip() == EXPECTED_TITLE
        parts = (
            (msg.get("published-print") or msg.get("published") or msg.get("issued") or {})
            .get("date-parts", [[None]])
        )
        year = parts[0][0] if parts and parts[0] else None
        year_ok = year == EXPECTED_YEAR
        check("Crossref title match", title_ok, f"title={titles!r}")
        check("Crossref year match", year_ok, f"year={year!r}")
        if title_ok and year_ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] Crossref rate-limited (429)")
        else:
            check("Crossref reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("Crossref reachable", False, repr(e))

    # OpenAlex
    try:
        data = http_get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = (data.get("title") or "").strip() == EXPECTED_TITLE
        year_ok = data.get("publication_year") == EXPECTED_YEAR
        check("OpenAlex title match", title_ok, f"title={data.get('title')!r}")
        check("OpenAlex year match", year_ok, f"year={data.get('publication_year')!r}")
        print(f"       OpenAlex id: {data.get('id')}, type: {data.get('type')}, "
              f"cited_by_count: {data.get('cited_by_count')}")
        if title_ok and year_ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] OpenAlex rate-limited (429)")
        else:
            check("OpenAlex reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("OpenAlex reachable", False, repr(e))

    check("At least one provider confirms identity", confirmed >= 1,
          f"confirmed={confirmed}")


def find_catalog_entry():
    # Walk up from this file to the repo root and read the shard.
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "arts-humanities.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def catalog_checks():
    entry = find_catalog_entry()
    check("Catalog entry found", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    check("Catalog title match", entry.get("title") == EXPECTED_TITLE,
          repr(entry.get("title")))
    check("Catalog status open", entry.get("status") == "open")
    check("Catalog year match", entry.get("publication_year") == EXPECTED_YEAR)
    check("Tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          repr(ver.get("tier")))
    check("Adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", repr(ver.get("adapter")))
    check("Verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/hum-20050",
          repr(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("Criteria demand lab confirmation or expert review",
          "lab confirmation or expert review" in criteria, criteria)
    statement = entry.get("statement") or ""
    check("Statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "hypothesis", "dataset", "metric", "threshold", "assay",
        "endpoint", "sample size", "pass bar", "success criterion",
        "control group", "effect size", "p-value",
    ]
    present = [t for t in pinning_terms if t in text]
    check("No pinning terms in statement+criteria", present == [],
          f"present={present}")
    pinning_keys = [
        k for k in ver
        if k not in {"tier", "adapter", "verifier_repo", "criteria",
                     "compute_runs_on"}
    ]
    check("No pinning keys in verification object", pinning_keys == [],
          f"keys={sorted(ver)}")


def offline_fixtures():
    print("SYNTHETIC fixtures (exact fractions; no biology claim):")

    def two_stage(screen, lab, screen_bar, lab_bar):
        return screen >= screen_bar and lab >= lab_bar

    # Fixture 1: same submission, opposite verdicts under unstated bars.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(screen, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(screen, lab, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC 7/10+3/5 passes lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC 7/10+3/5 fails strict bars (4/5, 3/4)", strict is False)
    check("SYNTHETIC opposite verdicts for identical submission",
          lenient != strict)

    # Control: zero submission fails both readings.
    zero_lenient = two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
    zero_strict = two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC zero control fails both bar sets",
          zero_lenient is False and zero_strict is False)

    # Fixture 2: the "lab confirmation OR expert review" disjunction.
    # An expert-review-only submission passes the OR reading and fails the
    # lab-required reading; the catalog does not say which applies.
    def or_reading(has_lab, has_expert):
        return has_lab or has_expert

    def lab_required_reading(has_lab, has_expert):
        return has_lab

    expert_only_or = or_reading(False, True)
    expert_only_lab = lab_required_reading(False, True)
    check("SYNTHETIC expert-only passes OR reading", expert_only_or is True)
    check("SYNTHETIC expert-only fails lab-required reading",
          expert_only_lab is False)
    check("SYNTHETIC disjunction admits opposite verdicts",
          expert_only_or != expert_only_lab)

    # Control: lab-backed submission passes both readings.
    check("SYNTHETIC lab-backed passes both readings",
          or_reading(True, False) is True
          and lab_required_reading(True, False) is True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true",
                        help="run catalog checks + synthetic fixtures only")
    args = parser.parse_args()

    if args.offline:
        catalog_checks()
        offline_fixtures()
    else:
        live_check()
        catalog_checks()
        offline_fixtures()

    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failures: {FAILURES})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
