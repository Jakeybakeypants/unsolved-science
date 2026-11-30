#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20250.

Problem: SOC-20250 - "Mobilizing landscapes of practice to address grand challenges"
(2023, DOI 10.1177/00187267221137884). The catalog grades this literature entry
as tier3_hybrid_lab / protocol_peer_review, whose criteria demand two-stage
validation (in-silico screening followed by experimental lab confirmation or
expert review), but the catalog entry itself pins no claim, metric, dataset,
pass bars, protocol, or stage weighting, and its verifier is still
verifiers/pending/soc-20250. The literal criteria are therefore unfalsifiable:
identical submissions receive opposite verdicts under different unstated bars.

Modes:
  live (default): verify the source identity (title + year) against Crossref
    and OpenAlex. HTTP 429/404 from a provider is treated as SKIP; at least
    one provider must confirm. Also runs the offline checks.
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
    proving opposite verdicts under unstated bars. No network access.

Python 3.12 standard library only. Deterministic. Exit 0 iff all checks pass.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20250"
EXPECTED_TITLE = "Mobilizing landscapes of practice to address grand challenges"
EXPECTED_YEAR = 2023
DOI = "10.1177/00187267221137884"
SHARD_REL = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "landscape", "practice", "grand challenge", "mobiliz",
]
# Note: the boilerplate statement names only the catalog field labels
# ("Education", "Curriculum & Instruction"), not any subject matter from
# the paper's title; those taxonomy labels are excluded above on purpose.
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

PASS_COUNT = 0
FAIL_COUNT = 0


def check(name, condition, detail=""):
    global PASS_COUNT, FAIL_COUNT
    if condition:
        PASS_COUNT += 1
        print(f"PASS {name}" + (f" ({detail})" if detail else ""))
    else:
        FAIL_COUNT += 1
        print(f"FAIL {name}" + (f" ({detail})" if detail else ""))


def load_record():
    root = Path(__file__).resolve().parents[4]
    data = json.loads((root / SHARD_REL).read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(record):
    check("catalog record exists", record is not None)
    if record is None:
        return
    check("catalog title matches", record.get("title") == EXPECTED_TITLE,
          record.get("title", ""))
    check("catalog year matches", record.get("publication_year") == EXPECTED_YEAR,
          str(record.get("publication_year")))
    check("catalog status open", record.get("status") == "open")
    check("catalog flags community_audit_needed",
          record.get("spec_audit") == "community_audit_needed")
    v = record.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    check("verifier is pending",
          v.get("verifier_repo") == "verifiers/pending/soc-20250",
          str(v.get("verifier_repo")))
    check("criteria match expected two-stage text",
          v.get("criteria") == EXPECTED_CRITERIA)
    pinning_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(v.keys()) <= pinning_keys, f"keys={sorted(v.keys())}")
    statement = (record.get("statement") or "").lower()
    criteria = (v.get("criteria") or "").lower()
    combined = statement + " " + criteria
    present_pinning = [t for t in PINNING_TERMS if t in combined]
    check("statement+criteria name no pinning term", present_pinning == [],
          f"present={present_pinning}")
    present_subject = [t for t in SUBJECT_TERMS if t in combined]
    check("statement+criteria name no subject term", present_subject == [],
          f"present={present_subject}")
    check("statement is generic boilerplate",
          "peer-reviewed open frontier" in statement)


def two_stage_verdict(stage1, stage2, bar1, bar2):
    """Literal two-stage reading: both stages must clear their pass bars."""
    return stage1 >= bar1 and stage2 >= bar2


def or_verdict(stage1, lab, expert, bar1, bar2):
    """OR-reading: stage 2 satisfied by lab confirmation OR expert review."""
    return stage1 >= bar1 and (lab >= bar2 or expert >= bar2)


def lab_required_verdict(stage1, lab, expert, bar1, bar2):
    """Lab-required reading: expert review alone cannot satisfy stage 2."""
    return stage1 >= bar1 and lab >= bar2


def weighted(stage1, stage2, w1, w2):
    return (w1 * stage1 + w2 * stage2) / (w1 + w2)


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # Same submission, opposite verdicts under unstated bars.
    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage_verdict(s[0], s[1], *lenient))
    check("SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not two_stage_verdict(s[0], s[1], *strict))

    # Controls behave identically under both bar sets.
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage_verdict(hi[0], hi[1], *lenient)
          and two_stage_verdict(hi[0], hi[1], *strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage_verdict(lo[0], lo[1], *lenient)
          and not two_stage_verdict(lo[0], lo[1], *strict))

    # Disjunction ambiguity: expert-only submission.
    e1, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    check("SYNTHETIC expert-only passes OR-reading (lab or expert review)",
          or_verdict(e1, lab, expert, Fraction(1, 2), Fraction(1, 2)))
    check("SYNTHETIC expert-only fails lab-required reading",
          not lab_required_verdict(e1, lab, expert, Fraction(1, 2), Fraction(1, 2)))

    # Stage-weighting rank flip: X(9/10, 1/10) vs Y(1/2, 1/2).
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    wx = weighted(x[0], x[1], Fraction(9), Fraction(1))
    wy = weighted(y[0], y[1], Fraction(9), Fraction(1))
    check("SYNTHETIC rank flip under (9,1) weighting: X(41/50) > Y(1/2)",
          wx == Fraction(41, 50) and wy == Fraction(1, 2) and wx > wy,
          f"X={wx} Y={wy}")
    wx2 = weighted(x[0], x[1], Fraction(1), Fraction(9))
    wy2 = weighted(y[0], y[1], Fraction(1), Fraction(9))
    check("SYNTHETIC rank flip under (1,9) weighting: X(9/50) < Y(1/2)",
          wx2 == Fraction(9, 50) and wy2 == Fraction(1, 2) and wx2 < wy2,
          f"X={wx2} Y={wy2}")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return ("OK", json.loads(resp.read().decode("utf-8")))
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            return (f"SKIP HTTP {exc.code}", None)
        return (f"ERROR HTTP {exc.code}", None)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return (f"ERROR {exc}", None)


def normalize_title(text):
    return " ".join((text or "").lower().replace("?", " ").split())


def crossref_years(work):
    years = []
    for key in ("published-print", "published-online", "issued", "created", "deposited"):
        parts = ((work.get(key) or {}).get("date-parts") or [[None]])
        if parts and parts[0] and parts[0][0]:
            years.append(parts[0][0])
    return years


def live_checks():
    print("--- live source check ---")
    confirmed = 0
    skipped = 0
    failed = 0

    status, work = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(DOI, safe='')}")
    if status.startswith("SKIP"):
        print(f"SKIP crossref ({status})")
        skipped += 1
    elif status != "OK":
        print(f"FAIL crossref ({status})")
        failed += 1
    else:
        msg = work.get("message") or {}
        titles = msg.get("title") or [""]
        title_ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            print(f"CONFIRMED crossref title+year years={years}")
            confirmed += 1
        else:
            print(f"FAIL crossref title_ok={title_ok} years={years}")
            failed += 1

    status, work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status.startswith("SKIP"):
        print(f"SKIP openalex ({status})")
        skipped += 1
    elif status != "OK":
        print(f"FAIL openalex ({status})")
        failed += 1
    else:
        title_ok = normalize_title(work.get("title")) == normalize_title(EXPECTED_TITLE)
        year_ok = work.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            print(f"CONFIRMED openalex title+year id={work.get('id')}")
            confirmed += 1
        else:
            print(f"FAIL openalex title_ok={title_ok} year={work.get('publication_year')}")
            failed += 1

    check("live check: >=1 provider confirms, none fail",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline_only = "--offline" in sys.argv[1:]
    record = load_record()
    catalog_checks(record)
    synthetic_fixtures()
    if not offline_only:
        live_checks()
    total = PASS_COUNT + FAIL_COUNT
    mode = "offline" if offline_only else "live+offline"
    if FAIL_COUNT == 0:
        print(f"OVERALL: PASS ({mode}, {PASS_COUNT}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({mode}, {FAIL_COUNT} failed of {total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
