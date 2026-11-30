#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20418 (Unsolved Science).

Problem: SOC-20418 — "Policy Recommendations for Meeting the Grand
Challenge to Achieve Equal Opportunity and Justice" (2017,
DOI 10.7936/k7qz29hm).

Audit claim (about the CATALOG ENTRY, not the source paper): the entry is
graded tier2_simulation / docker_benchmark with criteria "Reproducible
simulation or fixed-seed benchmark container objectively beating the public
baseline", verifier verifiers/pending/soc-20418, and a boilerplate statement
that names no baseline, metric, dataset, split, scoring rule, seed value, or
pass margin. Because none of those are pinned, the same synthetic submission
receives opposite verdicts under different (equally compatible) readings of
the criteria.

Modes:
  live (default): verify the source identity (title + year) for
      DOI 10.7936/k7qz29hm via Crossref and OpenAlex. At least one provider
      must confirm; HTTP 429/404 from a provider is treated as SKIP.
  --offline: run catalog checks against the local shard record plus labeled
      SYNTHETIC exact-fraction fixtures proving the verdict flips.

All fixtures are SYNTHETIC and make no claim about the source paper's
subject matter. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.7936/k7qz29hm"
EXPECTED_TITLE = (
    "Policy Recommendations for Meeting the Grand Challenge to Achieve "
    "Equal Opportunity and Justice"
)
EXPECTED_YEAR = 2017
PROBLEM_ID = "SOC-20418"
SHARD_REL = Path("web/data/shards/social-sciences.json")

# Terms that would pin a benchmark target if present in statement+criteria.
PINNING_TERMS = [
    "baseline score",
    "metric",
    "dataset",
    "split",
    "scoring rule",
    "seed value",
    "margin",
    "tolerance",
    "threshold",
    "accuracy",
    "f1",
    "rmse",
    "mae",
    "test set",
    "training set",
    "weighting",
    "container image",
]

results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-spec-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"[PASS] Crossref title+year for {DOI} (years={years}) — CONFIRMED")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch: titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} for {DOI}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code} for {DOI}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"[PASS] OpenAlex title+year for {DOI} ({data.get('id')}) — CONFIRMED")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch: title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} for {DOI}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code} for {DOI}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    ok = confirmed >= 1 and failed == 0
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def load_record():
    # Artifact lives at submissions/solutions/SOC-20418/artifacts/; repo root
    # is four levels up. Fall back to cwd if needed.
    here = Path(__file__).resolve()
    for base in [here.parents[4], Path.cwd()]:
        shard = base / SHARD_REL
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", [])
            )
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_check():
    rec = load_record()
    check("catalog record found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation",
          str(ver.get("tier")))
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark",
          str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20418",
          str(ver.get("verifier_repo")))
    check("criteria demand beating 'the public baseline'",
          "public baseline" in criteria.lower(), criteria[:80])
    check("criteria say 'fixed-seed' but pin no seed value",
          "fixed-seed" in criteria.lower()
          and not re.search(r"seed[^.]*\d", criteria.lower()))
    check("statement is boilerplate (no subject terms)",
          "open frontier" in statement.lower()
          and "equal opportunity" not in statement.lower())
    pinning_keys = {"baseline", "metric", "dataset", "split", "scoring_rule",
                    "seed", "margin", "tolerance", "threshold", "weighting"}
    check("verification object has zero pinning keys",
          pinning_keys.isdisjoint(ver.keys()),
          f"keys={sorted(ver.keys())}")
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", not present,
          f"present={present}")
    check("entry flags community audit needed",
          rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    check("record year is 2017", rec.get("publication_year") == EXPECTED_YEAR)

    # --- Labeled SYNTHETIC exact-fraction fixtures ---------------------------
    # A synthetic benchmark score of 3/5 "beats the public baseline" under a
    # lenient baseline of 1/2 but fails under a strict baseline of 7/10; the
    # entry names neither. Controls: 4/5 beats both, 0 beats neither.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 beats baseline 1/2", score > lenient)
    check("SYNTHETIC score 3/5 fails baseline 7/10", not (score > strict))
    check("SYNTHETIC control 4/5 beats both baselines",
          Fraction(4, 5) > lenient and Fraction(4, 5) > strict)
    check("SYNTHETIC control 0 beats neither baseline",
          not (Fraction(0) > lenient) and not (Fraction(0) > strict))

    # Margin flip: beating baseline 1/2 by any amount vs by margin 1/5.
    check("SYNTHETIC 3/5 vs 1/2 passes margin 0",
          score - lenient > Fraction(0))
    check("SYNTHETIC 3/5 vs 1/2 fails margin 1/5",
          not (score - lenient > Fraction(1, 5)))

    # Metric-weighting rank flip: submissions X(9,1) and Y(5,5) on two
    # unnamed sub-metrics swap order under weightings (9,1) vs (1,9).
    def weighted(x, y, w1, w2):
        return Fraction(w1 * x + w2 * y, w1 + w2)
    x_a = weighted(9, 1, 9, 1)
    y_a = weighted(5, 5, 9, 1)
    x_b = weighted(9, 1, 1, 9)
    y_b = weighted(5, 5, 1, 9)
    check("SYNTHETIC weighting (9,1): X=41/5 beats Y=5", x_a > y_a,
          f"X={x_a} Y={y_a}")
    check("SYNTHETIC weighting (1,9): X=9/5 loses to Y=5", x_b < y_b,
          f"X={x_b} Y={y_b}")

    passed = sum(1 for _, ok in results if ok)
    ok = passed == len(results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(results)} checks)")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_check()
    return live_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
