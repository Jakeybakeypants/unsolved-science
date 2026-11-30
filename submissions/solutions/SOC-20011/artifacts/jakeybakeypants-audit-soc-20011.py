#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20011 (Unsolved Science).

Problem: SOC-20011 -- "Friction in fiction. A study of the importance of
open problems for literary conversations" (2019, DOI
10.17239/l1esll-2019.19.01.07).

The catalog grades this literature entry tier3_hybrid_lab /
protocol_peer_review ("Two-stage validation: reproducible in-silico /
analytical screening followed by experimental lab confirmation or expert
review.") but pins no hypothesis, metric, dataset, threshold, pass bar,
protocol, or stage weighting, and the verifier is still pending. This
artifact demonstrates that the literal acceptance criteria therefore
return opposite verdicts on the same (synthetic) evidence under
different, equally unstated bars, and that the lab-vs-expert-review
disjunction and unspecified stage weighting also flip outcomes.

Modes:
  live (default): verifies the source identity (title + year) against
    Crossref and OpenAlex. HTTP 429/404 from a provider is treated as
    SKIP; at least one provider must CONFIRM.
  --offline: catalog checks against the shard record plus labeled
    SYNTHETIC exact-fraction fixtures proving the verdict flips.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20011"
DOI = "10.17239/l1esll-2019.19.01.07"
EXPECTED_TITLE = (
    "Friction in fiction. A study of the importance of open problems "
    "for literary conversations"
)
EXPECTED_YEAR = 2019
SHARD_REL = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = ["friction", "fiction", "open problem", "literary conversation"]

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def load_record():
    candidates = [
        Path.cwd() / SHARD_REL,
        Path(__file__).resolve().parents[4] / SHARD_REL,
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text())
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", [])
            )
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
    return None


def catalog_checks():
    rec = load_record()
    check("catalog record exists", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20011",
          str(ver.get("verifier_repo")))
    check("criteria is the two-stage boilerplate",
          "Two-stage validation" in (ver.get("criteria") or ""))
    keys = set(ver.keys())
    check("verification object has zero pinning keys",
          keys == {"adapter", "compute_runs_on", "criteria", "tier",
                   "verifier_repo"},
          f"keys={sorted(keys)}")
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    check("catalog year is 2019", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))


def synthetic_checks():
    # All fixtures below are SYNTHETIC and labeled as such; they are exact
    # fractions used only to show that the unstated bars flip verdicts.
    print("SYNTHETIC fixtures (exact fractions, not real data):")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    mid = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC mid evidence passes lenient bars",
          two_stage(mid, lenient) is True, "scores (7/10, 3/5) vs (1/2, 1/2)")
    check("SYNTHETIC mid evidence fails strict bars",
          two_stage(mid, strict) is False, "scores (7/10, 3/5) vs (4/5, 3/4)")
    check("SYNTHETIC strong control passes both bar sets",
          two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
          and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC zero control fails both bar sets",
          not two_stage((Fraction(0), Fraction(0)), lenient)
          and not two_stage((Fraction(0), Fraction(0)), strict))

    def or_reading(screening, lab, expert):
        return screening and (lab or expert)

    def lab_required(screening, lab, expert):
        return screening and lab

    check("SYNTHETIC expert-only passes the 'or expert review' OR-reading",
          or_reading(True, False, True) is True)
    check("SYNTHETIC expert-only fails the lab-required reading",
          lab_required(True, False, True) is False)

    def weighted(scores, weights):
        return (scores[0] * weights[0] + scores[1] * weights[1]) / (
            weights[0] + weights[1]
        )

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC rank flip under stage weightings (9,1) vs (1,9)",
          weighted(x, (9, 1)) == Fraction(41, 50)
          and weighted(y, (9, 1)) == Fraction(1, 2)
          and weighted(x, (9, 1)) > weighted(y, (9, 1))
          and weighted(x, (1, 9)) == Fraction(9, 50)
          and weighted(x, (1, 9)) < weighted(y, (1, 9)),
          "X=41/50>1/2 under (9,1); X=9/50<1/2 under (1,9)")


def norm_title(s):
    return re.sub(r"[^a-z0-9 ]+", "", (s or "").lower()).split()


def titles_match(a, b):
    return norm_title(a) == norm_title(b)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "muse-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def year_ok(years):
    years = [y for y in years if isinstance(y, int)]
    if EXPECTED_YEAR in years:
        return True, ""
    for y in years:
        if abs(y - EXPECTED_YEAR) == 1:
            return True, f"year off by one ({y} vs {EXPECTED_YEAR}; print/online)"
    return False, f"years={years}"


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("issued", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        ok_title = titles_match(title, EXPECTED_TITLE)
        ok_year, note = year_ok(years)
        if ok_title and ok_year:
            confirmed += 1
            check("Crossref identity CONFIRMED", True,
                  f"title match, years={years}" + (f" ({note})" if note else ""))
        else:
            failed += 1
            check("Crossref identity CONFIRMED", False,
                  f"title_ok={ok_title} year_ok={ok_year} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            check("Crossref identity CONFIRMED", False, f"HTTP {e.code}")
    except Exception as e:  # network error -> skip provider
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        years = [data.get("publication_year")]
        ok_title = titles_match(title, EXPECTED_TITLE)
        ok_year, note = year_ok(years)
        if ok_title and ok_year:
            confirmed += 1
            check("OpenAlex identity CONFIRMED", True,
                  f"id={data.get('id')} year={years[0]}"
                  + (f" ({note})" if note else ""))
        else:
            failed += 1
            check("OpenAlex identity CONFIRMED", False,
                  f"title_ok={ok_title} year_ok={ok_year} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            check("OpenAlex identity CONFIRMED", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")
    check("at least one provider confirms", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    synthetic_checks()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
