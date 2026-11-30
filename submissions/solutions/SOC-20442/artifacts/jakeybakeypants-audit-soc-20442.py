#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20442 (Unsolved Science).

Catalog entry SOC-20442 grades "A 'Grand Challenge' from the New Editor"
(2008; DOI 10.1097/acm.0b013e3181613b77) as tier3_hybrid_lab requiring
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", while the
entry's statement is boilerplate and the verification object pins no
hypothesis, metric, dataset, threshold, pass bar, protocol, or stage
weighting; the verifier is pending.

Modes:
  live (default): verify the DOI's title and year against Crossref and
    OpenAlex (requires >= 1 provider to confirm; HTTP 429/404 are SKIP).
  --offline: catalog-record checks plus SYNTHETIC exact-fraction fixtures
    (labeled synthetic; they make no claim about the source paper's
    subject matter) proving that the stated criteria admit opposite
    verdicts for identical inputs under unstated pass bars, an unresolved
    lab-vs-expert-review disjunction, and unspecified stage weighting.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1097/acm.0b013e3181613b77"
EXPECTED_TITLE = "A \u201cGrand Challenge\u201d from the New Editor"
EXPECTED_YEAR = 2008
PROBLEM_ID = "SOC-20442"
SHARD = Path("web/data/shards/social-sciences.json")

# Terms whose presence in statement+criteria would pin a testable target.
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "baseline", "seed", "statistical test",
    "confidence interval", "endpoint",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_matches(found, expected):
    if not found:
        return False
    norm = lambda s: " ".join(s.lower().replace("\u201c", '"').replace("\u201d", '"').split())
    return norm(found) == norm(expected)


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = data.get("title") or []
        years = set()
        for key in ("published-print", "published-online", "issued"):
            parts = (data.get(key) or {}).get("date-parts") or []
            for part in parts:
                if part:
                    years.add(part[0])
        ok = any(title_matches(t, EXPECTED_TITLE) for t in titles) and EXPECTED_YEAR in years
        if ok:
            confirmed += 1
            print(f"CONFIRMED  Crossref title+year (years={sorted(years)})")
        else:
            failed += 1
            print(f"FAIL  Crossref title/year mismatch: titles={titles} years={sorted(years)}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"SKIP  Crossref HTTP {exc.code}")
        else:
            failed += 1
            print(f"FAIL  Crossref HTTP {exc.code}")
    except Exception as exc:  # network error etc.
        skipped += 1
        print(f"SKIP  Crossref error: {exc}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        ok = title_matches(data.get("title"), EXPECTED_TITLE) and data.get("publication_year") == EXPECTED_YEAR
        if ok:
            confirmed += 1
            print(f"CONFIRMED  OpenAlex title+year ({data.get('id')}, cited_by={data.get('cited_by_count')})")
        else:
            failed += 1
            print(f"FAIL  OpenAlex mismatch: title={data.get('title')} year={data.get('publication_year')}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"SKIP  OpenAlex HTTP {exc.code}")
        else:
            failed += 1
            print(f"FAIL  OpenAlex HTTP {exc.code}")
    except Exception as exc:
        skipped += 1
        print(f"SKIP  OpenAlex error: {exc}")
    check("live source identity confirmed by >=1 provider", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no provider contradicted identity", failed == 0, f"failed={failed}")


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD}")


def catalog_checks(rec):
    v = rec.get("verification") or {}
    check("catalog id matches", rec.get("id") == PROBLEM_ID)
    check("catalog title matches source title", title_matches(rec.get("title"), EXPECTED_TITLE))
    check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/soc-20442")
    check("criteria demand two-stage validation",
          "Two-stage validation" in (v.get("criteria") or ""))
    check("criteria include lab-confirmation OR expert-review disjunction",
          "lab confirmation or expert review" in (v.get("criteria") or ""))
    pinning_keys = set(v) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys", not pinning_keys, f"extra={sorted(pinning_keys)}")
    haystack = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    check("statement+criteria name no pinning term", not present, f"present={present}")
    check("entry flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)


def verdict(stage1, stage2, bar1, bar2):
    return stage1 >= bar1 and stage2 >= bar2


def synthetic_checks():
    print("--- SYNTHETIC fixtures (exact fractions; no claim about the source paper) ---")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          verdict(s1, s2, *lenient))
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4) -> opposite verdict",
          not verdict(s1, s2, *strict))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          verdict(Fraction(9, 10), Fraction(9, 10), *lenient)
          and verdict(Fraction(9, 10), Fraction(9, 10), *strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not verdict(Fraction(0), Fraction(0), *lenient)
          and not verdict(Fraction(0), Fraction(0), *strict))
    # Disjunction flip: screening 1, lab 0, expert review 1.
    or_reading = Fraction(1) >= lenient[0] and (Fraction(0) >= lenient[1] or Fraction(1) >= lenient[1])
    lab_required = Fraction(1) >= lenient[0] and Fraction(0) >= lenient[1]
    check("SYNTHETIC expert-only submission passes OR-reading (lab OR expert)",
          or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading -> opposite verdict",
          not lab_required)
    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    w1, w2 = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    x_w1 = x[0] * w1[0] + x[1] * w1[1]  # 82
    y_w1 = y[0] * w1[0] + y[1] * w1[1]  # 50
    x_w2 = x[0] * w2[0] + x[1] * w2[1]  # 18
    y_w2 = y[0] * w2[0] + y[1] * w2[1]  # 50
    check("SYNTHETIC rank flip under weighting (9,1): X(82) > Y(50)", x_w1 > y_w1)
    check("SYNTHETIC rank flip under weighting (1,9): X(18) < Y(50) -> opposite ranking",
          x_w2 < y_w2)


def main():
    offline = "--offline" in sys.argv
    if offline:
        catalog_checks(load_record())
        synthetic_checks()
    else:
        live_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    overall = passed == len(RESULTS) and len(RESULTS) > 0
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} ({passed}/{len(RESULTS)} checks)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
