#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20248 (Unsolved Science).

Catalog entry: SOC-20248 - "Tackling Grand Challenges: Insights and
Contributions From Practice Theories" (2025, DOI 10.1177/10564926241292262).
The entry is graded tier3_hybrid_lab / protocol_peer_review with the
criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review." and
verifier verifiers/pending/soc-20248. The catalog statement is boilerplate
and the entry pins no hypothesis, metric, dataset, pass bar, protocol, or
stage weighting, so the literal criteria are unfalsifiable: identical
evidence receives opposite verdicts under unstated bars.

This artifact:
  * LIVE mode (default): verifies the source identity (title + year) via
    Crossref and OpenAlex. HTTP 429/404 from a provider counts as SKIP;
    at least one provider must confirm. Also runs the catalog checks.
  * --offline mode: runs only the catalog checks plus labeled SYNTHETIC
    exact-fraction fixtures proving opposite verdicts. No network.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; exits 1 on any failed check.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20248"
DOI = "10.1177/10564926241292262"
EXPECTED_TITLE = "Tackling Grand Challenges: Insights and Contributions From Practice Theories"
EXPECTED_YEAR = 2025
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20248"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "grand challenge", "practice theor", "practice", "tackling",
    "grand challenges",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    suffix = f" ({detail})" if detail else ""
    print(f"[{status}] {name}{suffix}")
    return bool(ok)


def find_repo_root():
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "web" / "data" / "shards" / "social-sciences.json").exists():
            return parent
    return None


def load_record():
    root = find_repo_root()
    if root is None:
        return None
    data = json.loads((root / "web" / "data" / "shards" / "social-sciences.json").read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    if rec is None:
        check("catalog record SOC-20248 present", False)
        return
    check("catalog record SOC-20248 present", True)
    check("title matches expected", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    check("publication_year is 2025", rec.get("publication_year") == EXPECTED_YEAR)
    check("status is open", rec.get("status") == "open")
    check("spec_audit flag is community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    sources = rec.get("sources") or [{}]
    check("source URL carries the DOI", DOI in (sources[0].get("url") or ""))

    ver = rec.get("verification") or {}
    check("verification tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER)
    check("verification adapter is protocol_peer_review", ver.get("adapter") == EXPECTED_ADAPTER)
    check("verifier is pending", ver.get("verifier_repo") == EXPECTED_VERIFIER)
    check("criteria are the two-stage validation text", ver.get("criteria") == EXPECTED_CRITERIA)
    pinning_keys = sorted(set(ver) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"})
    check("verification object has zero pinning keys", pinning_keys == [], f"extra={pinning_keys}")

    statement = rec.get("statement") or ""
    check("statement is boilerplate frontier text", "Peer-reviewed open frontier" in statement)
    text = (statement + " " + (ver.get("criteria") or "")).lower()
    present_pinning = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present_pinning == [],
          f"present={present_pinning}")
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subject == [],
          f"present={present_subject}")


def normalize_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", (t or "").lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:  # network errors count as SKIP
        print(f"  fetch error for {url}: {e}")
        return None, None


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created", "deposited"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])
        if parts and parts[0] and parts[0][0]:
            years.append(parts[0][0])
    return years


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(url)
    if status in (429, 404) or payload is None:
        print(f"Crossref: SKIP (HTTP {status})")
        skipped += 1
    else:
        msg = payload.get("message") or {}
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize_title(titles[0]) == expected_norm
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years
        year_near = any(abs(y - EXPECTED_YEAR) == 1 for y in years)
        ok = title_ok and (year_ok or year_near)
        note = f"years={years}"
        if not year_ok and year_near:
            note += " (print-vs-online off-by-one tolerated)"
        check("Crossref confirms title+year", ok, note)
        if ok:
            confirmed += 1
        else:
            failed += 1

    # OpenAlex
    url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(url)
    if status in (429, 404) or payload is None:
        print(f"OpenAlex: SKIP (HTTP {status})")
        skipped += 1
    else:
        title_ok = normalize_title(payload.get("title") or payload.get("display_name")) == expected_norm
        year = payload.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        year_near = isinstance(year, int) and abs(year - EXPECTED_YEAR) == 1
        ok = title_ok and (year_ok or year_near)
        note = f"year={year} id={payload.get('id')}"
        if not year_ok and year_near:
            note += " (print-vs-online off-by-one tolerated)"
        check("OpenAlex confirms title+year", ok, note)
        if ok:
            confirmed += 1
        else:
            failed += 1

    print(f"live providers: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirmed the source", confirmed >= 1)


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures. These are not measurements;
    they demonstrate that the catalog criteria, which state no pass bars,
    stage weighting, or disjunction resolution, assign opposite verdicts to
    identical evidence under different unstated bars."""
    print("--- SYNTHETIC fixtures (labeled synthetic; not real data) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    evidence = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage(evidence, lenient))
    check("SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not two_stage(evidence, strict))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
          and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage((Fraction(0), Fraction(0)), lenient)
          and not two_stage((Fraction(0), Fraction(0)), strict))

    # Disjunction flip: "lab confirmation or expert review"
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading", not lab_required)

    # Stage-weighting rank flip
    def weighted(scores, weights):
        return (scores[0] * weights[0] + scores[1] * weights[1]) / (weights[0] + weights[1])

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    x_w91 = weighted(x, (Fraction(9), Fraction(1)))
    y_w91 = weighted(y, (Fraction(9), Fraction(1)))
    x_w19 = weighted(x, (Fraction(1), Fraction(9)))
    y_w19 = weighted(y, (Fraction(1), Fraction(9)))
    check("SYNTHETIC rank: X>Y under weighting (9,1) (41/50 > 1/2)",
          x_w91 == Fraction(41, 50) and y_w91 == Fraction(1, 2) and x_w91 > y_w91)
    check("SYNTHETIC rank: X<Y under weighting (1,9) (9/50 < 1/2)",
          x_w19 == Fraction(9, 50) and y_w19 == Fraction(1, 2) and x_w19 < y_w19)


def main():
    offline = "--offline" in sys.argv
    rec = load_record()
    catalog_checks(rec)
    if not offline:
        live_checks()
    else:
        print("offline mode: skipping live provider checks")
    synthetic_fixtures()

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
