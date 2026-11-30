#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20690 (Unsolved Science).

Demonstrates that the SOC-20690 catalog entry is graded tier3_hybrid_lab
("Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review") while naming
no hypothesis, metric, dataset, threshold, pass bar, protocol, or stage
weighting, with a pending verifier. The literal criteria therefore admit
opposite verdicts under unstated bars.

Modes:
  (default)  Live source check: verify DOI 10.1177/17456916231185298
             title + year via Crossref and OpenAlex. Requires >=1
             provider to confirm; HTTP 429/404 count as SKIP.
  --offline  Catalog checks + labeled SYNTHETIC exact-fraction fixtures
             proving opposite verdicts under unstated bars.

All fixtures are SYNTHETIC and illustrative only; no claim is made about
the source paper's subject matter. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20690"
DOI = "10.1177/17456916231185298"
EXPECTED_TITLE = (
    "How Do Pandemic Policies and Communication Shape Intergroup Outcomes? "
    "Initial Findings From the COVID-19 Pandemic and Open Questions for "
    "Research and Policy"
)
EXPECTED_YEAR = 2023
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20690"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population",
]
ALLOWED_VERIFICATION_KEYS = {
    "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
}

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def find_shard():
    """Locate web/data/shards/social-sciences.json relative to this file
    (artifacts/ -> SOC-20690/ -> solutions/ -> submissions/ -> repo root),
    falling back to the current working directory."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "social-sciences.json"
        if cand.exists():
            return cand
    cand = Path.cwd() / "web" / "data" / "shards" / "social-sciences.json"
    return cand if cand.exists() else None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record present", rec is not None, PROBLEM_ID):
        return
    check("record id", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    check("record title", rec.get("title") == EXPECTED_TITLE)
    check("record year", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("spec_audit flag", rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    ver = rec.get("verification") or {}
    check("tier", ver.get("tier") == EXPECTED_TIER, str(ver.get("tier")))
    check("adapter", ver.get("adapter") == EXPECTED_ADAPTER, str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == EXPECTED_VERIFIER,
          str(ver.get("verifier_repo")))
    check("criteria text", ver.get("criteria") == EXPECTED_CRITERIA)
    check("verification object has zero pinning keys",
          set(ver.keys()) <= ALLOWED_VERIFICATION_KEYS,
          f"keys={sorted(ver.keys())}")
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")


def fixture_checks():
    print("-- SYNTHETIC exact-fraction fixtures (illustrative only) --")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    mid = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC mid scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage(mid, lenient))
    check("SYNTHETIC mid scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not two_stage(mid, strict))
    hi = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(hi, lenient) and two_stage(hi, strict))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(lo, lenient) and not two_stage(lo, strict))

    # Expert-only submission: screening 1, lab 0, expert review 1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading of 'lab or expert review'",
          or_reading)
    check("SYNTHETIC expert-only fails lab-required reading", not lab_required)

    # Stage-weighting rank flip: X=(9,1), Y=(5,5).
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC rank flip: weights (9,1) give X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip: weights (1,9) give X=18 < Y=50",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", (t or "").lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.request.quote(DOI, safe="")
    try:
        msg = fetch_json(url)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
            return "SKIP"
        print(f"[FAIL] Crossref HTTP {e.code}")
        return "FAIL"
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] Crossref error: {e}")
        return "FAIL"
    titles = msg.get("title") or []
    title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
    years = []
    for field in ("published", "published-print", "published-online", "issued"):
        parts = ((msg.get(field) or {}).get("date-parts") or [[]])[0]
        if parts:
            years.append(parts[0])
    year_ok = EXPECTED_YEAR in years
    print(f"Crossref title: {titles[0] if titles else None!r} years={years}")
    if title_ok and year_ok:
        print("[PASS] Crossref CONFIRMED")
        return "CONFIRMED"
    print("[FAIL] Crossref mismatch")
    return "FAIL"


def openalex_check():
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        work = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
            return "SKIP"
        print(f"[FAIL] OpenAlex HTTP {e.code}")
        return "FAIL"
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] OpenAlex error: {e}")
        return "FAIL"
    title_ok = norm_title(work.get("title")) == norm_title(EXPECTED_TITLE)
    year_ok = work.get("publication_year") == EXPECTED_YEAR
    print(f"OpenAlex {work.get('id')} title: {work.get('title')!r} "
          f"year={work.get('publication_year')}")
    if title_ok and year_ok:
        print("[PASS] OpenAlex CONFIRMED")
        return "CONFIRMED"
    print("[FAIL] OpenAlex mismatch")
    return "FAIL"


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        catalog_checks()
        fixture_checks()
        total = len(RESULTS)
        passed = sum(1 for _, ok in RESULTS if ok)
        ok = passed == total
        print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
        return 0 if ok else 1
    outcomes = [crossref_check(), openalex_check()]
    confirmed = outcomes.count("CONFIRMED")
    skipped = outcomes.count("SKIP")
    failed = outcomes.count("FAIL")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"(confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
