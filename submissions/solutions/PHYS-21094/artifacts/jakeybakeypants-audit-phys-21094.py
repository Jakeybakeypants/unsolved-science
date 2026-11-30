#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21094.

Catalog entry: "Vapor Phase Growth of Semiconductor Nanowires: Key
Developments and Open Questions" (2019, DOI 10.1021/acs.chemrev.8b00649),
graded tier3_hybrid_lab / protocol_peer_review with verifier
verifiers/pending/phys-21094.

Live mode (default): verifies the source identity (exact title + year 2019)
against Crossref and OpenAlex. Requires >=1 provider to CONFIRM; HTTP
429/404 responses are counted as SKIP, not failure.

Offline mode (--offline): re-reads the catalog record and proves, with
labeled SYNTHETIC exact-fraction fixtures, that the literal tier3 criteria
admit opposite verdicts under unstated pass bars and under the unresolved
lab-vs-expert-review disjunction. No claim is made about the source review's
subject matter; the audit concerns only the catalog entry, which pins no
claim, metric, materials system, or pass bar.

Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1021/acs.chemrev.8b00649"
EXPECTED_TITLE = (
    "Vapor Phase Growth of Semiconductor Nanowires: "
    "Key Developments and Open Questions"
)
EXPECTED_YEAR = 2019
PROBLEM_ID = "PHYS-21094"

CHECKS = []  # (name, ok)


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return bool(ok)


def normalize_title(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def fetch_json(url):
    """Return (status, payload). status: 'ok' | 'skip' | 'error'."""
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return "skip", None
        return "error", None
    except Exception:
        return "error", None


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            years.append(int(parts[0]))
    return years


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    quoted = urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(f"https://api.crossref.org/works/{quoted}")
    if status == "skip":
        skipped += 1
        print("[SKIP] Crossref: HTTP 404/429 (counted as skip)")
    elif status == "error" or payload is None:
        failed += 1
        print("[FAIL] Crossref: request error")
    else:
        msg = payload.get("message") or {}
        titles = msg.get("title") or []
        subtitles = msg.get("subtitle") or []
        full = " ".join(titles + subtitles)
        years = crossref_years(msg)
        title_ok = normalize_title(full) == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        print(f"[INFO] Crossref title={full!r} years={years}")
        if title_ok and year_ok:
            confirmed += 1
            print("[PASS] Crossref confirms exact title and year 2019")
        else:
            failed += 1
            print("[FAIL] Crossref title/year mismatch")

    status, payload = fetch_json(f"https://api.openalex.org/works/doi:{quoted}")
    if status == "skip":
        skipped += 1
        print("[SKIP] OpenAlex: HTTP 404/429 (counted as skip)")
    elif status == "error" or payload is None:
        failed += 1
        print("[FAIL] OpenAlex: request error")
    else:
        title = payload.get("title") or payload.get("display_name") or ""
        year = payload.get("publication_year")
        print(f"[INFO] OpenAlex title={title!r} year={year} id={payload.get('id')}")
        if normalize_title(title) == normalize_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
            confirmed += 1
            print("[PASS] OpenAlex confirms exact title and year 2019")
        else:
            failed += 1
            print("[FAIL] OpenAlex title/year mismatch")

    print(f"[INFO] confirmed={confirmed} skipped={skipped} failed={failed}")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "measurement", "materials system",
    "nanowire", "semiconductor", "vapor", "growth", "catalyst",
    "temperature", "pressure", "precursor", "control group", "effect size",
    "tolerance", "baseline", "seed", "endpoint", "significance",
    "intervention", "outcome", "assay", "stage weighting", "weighting",
]

PINNING_KEYS = {
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass_bar",
    "protocol", "sample_size", "measurement", "materials_system",
    "baseline", "seed", "weighting", "tolerance", "endpoint",
}


def load_record():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


def offline_checks():
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog title matches expected", rec.get("title") == EXPECTED_TITLE)
    check("catalog year is 2019", rec.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check(
        "criteria is the two-stage boilerplate",
        criteria == "Two-stage validation: reproducible in-silico / analytical "
                    "screening followed by experimental lab confirmation or expert review.",
    )
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21094")
    check("entry flags community audit needed", rec.get("spec_audit") == "community_audit_needed")
    check(
        "statement is boilerplate with no pinned claim",
        statement.startswith("Peer-reviewed open frontier"),
    )
    extra_keys = set(ver.keys()) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check(f"verification object has zero pinning keys (extra={sorted(extra_keys)})", not extra_keys)
    check("verification object has no pinning keys by name", not (set(ver.keys()) & PINNING_KEYS))

    blob = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in blob]
    check(f"statement+criteria name no pinning terms (present={present})", not present)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    print("[INFO] SYNTHETIC fixtures below are illustrative only; no real data.")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    mid = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC mid scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage(mid, lenient))
    check("SYNTHETIC mid scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not two_stage(mid, strict))
    high = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(high, lenient) and two_stage(high, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    def or_reading(screen, lab, expert):
        return screen >= 1 and (lab >= 1 or expert >= 1)

    def lab_required(screen, lab, expert):
        return screen >= 1 and lab >= 1

    check("SYNTHETIC expert-only submission passes OR-reading of the disjunction",
          or_reading(1, 0, 1))
    check("SYNTHETIC expert-only submission fails lab-required reading",
          not lab_required(1, 0, 1))

    def weighted(x, y, w):
        return w[0] * x + w[1] * y

    X = (9, 1)
    Y = (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    check("SYNTHETIC rank flip: X beats Y under weighting (9,1): 82 > 50",
          weighted(*X, w1) == 82 and weighted(*Y, w1) == 50 and weighted(*X, w1) > weighted(*Y, w1))
    check("SYNTHETIC rank flip: X loses to Y under weighting (1,9): 18 < 50",
          weighted(*X, w2) == 18 and weighted(*Y, w2) == 50 and weighted(*X, w2) < weighted(*Y, w2))

    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description="PHYS-21094 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="run catalog checks + synthetic fixtures only")
    args = parser.parse_args()
    if args.offline:
        return offline_checks()
    return live_checks()


if __name__ == "__main__":
    sys.exit(main())
