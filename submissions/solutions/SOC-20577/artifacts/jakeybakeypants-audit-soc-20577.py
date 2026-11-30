#!/usr/bin/env python3
"""Spec audit artifact for SOC-20577 (Unsolved Science).

Checks the catalog record for SOC-20577 ("Character strengths-based
interventions: Open questions and ideas for future research", 2020,
DOI 10.1080/17439760.2020.1789700) and demonstrates that the entry's
tier3_hybrid_lab / protocol_peer_review grading is ungradeable: the
statement and criteria name no hypothesis, metric, dataset, threshold,
pass bar, protocol, sample size, effect size, stage weighting, or
baseline, and the verifier is pending. Exact-fraction fixtures (labeled
SYNTHETIC) show opposite verdicts under different unstated readings.

Modes:
  live (default): verify DOI title+year via Crossref and OpenAlex
    (require >=1 provider confirm; 429/404 counts as SKIP), then run
    the offline catalog checks and synthetic fixtures.
  --offline: catalog checks and synthetic fixtures only.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20577"
DOI = "10.1080/17439760.2020.1789700"
EXPECTED_TITLE = (
    "Character strengths-based interventions: Open questions and ideas "
    "for future research"
)
EXPECTED_YEAR = 2020

WORKTREE = Path(__file__).resolve().parents[4]
SHARD = WORKTREE / "web" / "data" / "shards" / "social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population",
]

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    record("catalog record exists", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    record("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab",
           f"tier={v.get('tier')}")
    record("adapter is protocol_peer_review",
           v.get("adapter") == "protocol_peer_review",
           f"adapter={v.get('adapter')}")
    record("verifier is pending",
           v.get("verifier_repo") == "verifiers/pending/soc-20577",
           f"verifier_repo={v.get('verifier_repo')}")
    record("criteria are the tier3 two-stage text",
           v.get("criteria") == (
               "Two-stage validation: reproducible in-silico / analytical "
               "screening followed by experimental lab confirmation or "
               "expert review."),
           f"criteria={v.get('criteria')!r}")
    record("verification object has no pinning keys",
           set(v.keys()) == {"adapter", "compute_runs_on", "criteria",
                             "tier", "verifier_repo"},
           f"keys={sorted(v.keys())}")
    statement = rec.get("statement") or ""
    record("statement is boilerplate",
           statement.startswith("Peer-reviewed open frontier (2020,"),
           f"statement={statement[:60]!r}")
    haystack = (statement + " " + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    record("statement+criteria name no pinning terms", present == [],
           f"present={present}")
    record("entry self-flags community_audit_needed",
           rec.get("spec_audit") == "community_audit_needed",
           f"spec_audit={rec.get('spec_audit')}")
    record("catalog year is 2020", rec.get("publication_year") == EXPECTED_YEAR,
           f"year={rec.get('publication_year')}")
    record("catalog source is the DOI",
           (rec.get("sources") or [{}])[0].get("url")
           == f"https://doi.org/{DOI}",
           f"url={(rec.get('sources') or [{}])[0].get('url')}")


def fixture_checks():
    """Labeled SYNTHETIC exact-fraction fixtures: opposite verdicts."""
    # Fixture 1: same stage scores, lenient vs strict bars.
    stage1, stage2 = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    record("SYNTHETIC fixture: scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
           stage1 >= lenient[0] and stage2 >= lenient[1])
    record("SYNTHETIC fixture: same scores fail strict bars (4/5, 3/4)",
           not (stage1 >= strict[0] and stage2 >= strict[1]))
    # Controls: extreme scores agree under both readings.
    record("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
           Fraction(9, 10) >= strict[0] and Fraction(9, 10) >= strict[1])
    record("SYNTHETIC control: (0, 0) fails both bar sets",
           not (Fraction(0) >= lenient[0] and Fraction(0) >= lenient[1]))
    # Fixture 2: the unresolved lab-vs-expert-review disjunction.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2)
                                                  or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    record("SYNTHETIC fixture: expert-only submission passes OR-reading",
           or_reading)
    record("SYNTHETIC fixture: same submission fails lab-required reading",
           not lab_required)
    # Fixture 3: unspecified stage weighting flips the ranking.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(5, 10), Fraction(5, 10))
    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    score = lambda s, w: s[0] * w[0] + s[1] * w[1]
    record("SYNTHETIC fixture: X outranks Y under weighting (9/10, 1/10)",
           score(x, w_a) > score(y, w_a),
           f"{score(x, w_a)} > {score(y, w_a)}")
    record("SYNTHETIC fixture: X is outranked by Y under weighting (1/10, 9/10)",
           score(x, w_b) < score(y, w_b),
           f"{score(x, w_b)} < {score(y, w_b)}")


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        d = http_get_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = d.get("title") or []
        years = []
        for k in ("published", "published-print", "published-online", "issued"):
            dp = (d.get(k) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        if titles and titles[0].strip().lower() == EXPECTED_TITLE.lower() \
                and EXPECTED_YEAR in years:
            confirmed += 1
            print(f"[LIVE] Crossref CONFIRMED title={titles[0]!r} years={years}")
        else:
            failed += 1
            print(f"[LIVE] Crossref MISMATCH titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[LIVE] Crossref SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"[LIVE] Crossref FAIL (HTTP {e.code})")
    except Exception as e:  # network errors count as skip, not confirm
        skipped += 1
        print(f"[LIVE] Crossref SKIP ({type(e).__name__}: {e})")
    # OpenAlex
    try:
        d = http_get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = d.get("title") or ""
        year = d.get("publication_year")
        if title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"[LIVE] OpenAlex CONFIRMED id={d.get('id')} title={title!r} year={year}")
        else:
            failed += 1
            print(f"[LIVE] OpenAlex MISMATCH title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[LIVE] OpenAlex SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"[LIVE] OpenAlex FAIL (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"[LIVE] OpenAlex SKIP ({type(e).__name__}: {e})")
    print(f"[LIVE] confirmed={confirmed} skipped={skipped} failed={failed}")
    record("live source check: >=1 provider confirms DOI title+year",
           confirmed >= 1 and failed == 0,
           f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    if not offline:
        live_checks()
    catalog_checks()
    fixture_checks()
    failed = [n for n, ok, _ in RESULTS if not ok]
    print(f"OVERALL: {'PASS' if not failed else 'FAIL'} "
          f"({len(RESULTS) - len(failed)}/{len(RESULTS)} checks)")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
