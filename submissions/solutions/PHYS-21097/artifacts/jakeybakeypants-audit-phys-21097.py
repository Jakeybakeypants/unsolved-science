#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21097 (Unsolved Science).

Entry under audit: PHYS-21097, "Bio-Inspired Design: An Overview
Investigating Open Questions From the Broader Field of
Design-by-Analogy" (2014, DOI 10.1115/1.4028289), graded
tier2_simulation / docker_benchmark with a pending verifier.

What this artifact does:
  * Offline catalog checks: reads the PHYS-21097 record from
    web/data/shards/physical-sciences.json and shows the entry pins no
    baseline, metric, dataset, split, scoring rule, pass bar/margin,
    seed value, or container spec.
  * Offline exact fixtures: labeled SYNTHETIC exact-fraction fixtures
    proving that, with those pins missing, the same submission gets
    opposite verdicts under different unstated baselines/bars/metrics/
    weightings/seeds. The fixtures model the missing pins only; they
    are not measurements of the source paper's subject matter.
  * Live source check (default mode): verifies the DOI's title and
    year against Crossref and OpenAlex. Requires >=1 provider to
    confirm; HTTP 429/404 count as SKIP. Use --offline to skip the
    network entirely.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; exits 1 on any failure.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21097"
DOI = "10.1115/1.4028289"
EXPECTED_TITLE = (
    "Bio-Inspired Design: An Overview Investigating Open Questions "
    "From the Broader Field of Design-by-Analogy"
)
EXPECTED_YEAR = 2014
EXPECTED_TIER = "tier2_simulation"
EXPECTED_ADAPTER = "docker_benchmark"
EXPECTED_VERIFIER = "verifiers/pending/phys-21097"
EXPECTED_CRITERIA = (
    "Reproducible simulation or fixed-seed benchmark container "
    "objectively beating the public baseline."
)
SHARD = Path("web/data/shards/physical-sciences.json")

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    print("== Catalog checks (offline) ==")
    rec = load_record()
    if not check("record PHYS-21097 exists in shard", rec is not None):
        return
    check("status is open", rec.get("status") == "open", f"status={rec.get('status')!r}")
    check("title matches expected", rec.get("title") == EXPECTED_TITLE)
    check("publication_year is 2014", rec.get("publication_year") == EXPECTED_YEAR)
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}", src_url)
    check(
        "entry flags spec_audit community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        f"spec_audit={rec.get('spec_audit')!r}",
    )

    ver = rec.get("verification") or {}
    check("tier is tier2_simulation", ver.get("tier") == EXPECTED_TIER, f"tier={ver.get('tier')!r}")
    check("adapter is docker_benchmark", ver.get("adapter") == EXPECTED_ADAPTER)
    check(
        "verifier still pending",
        ver.get("verifier_repo") == EXPECTED_VERIFIER,
        f"verifier_repo={ver.get('verifier_repo')!r}",
    )
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) <= allowed_keys,
        f"keys={sorted(ver.keys())}",
    )
    criteria = ver.get("criteria", "")
    check("criteria text is the tier2 boilerplate", criteria == EXPECTED_CRITERIA)
    check(
        "criteria contain no digits (no seed value / numeric bar pinned)",
        not re.search(r"\d", criteria),
        f"criteria={criteria!r}",
    )

    statement = rec.get("statement", "")
    check(
        "statement is boilerplate frontier text",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:60] + "...",
    )

    text = (statement + " " + criteria).lower()
    # Pinning *values* the entry would need to name. (The criteria do
    # contain the bare words "baseline"/"fixed-seed"/"container", but
    # no named baseline, reference score, seed value, or container
    # specification; the checks below target those missing values.)
    pin_terms = [
        "dataset", "split", "threshold", "tolerance", "weighting",
        "margin", "scoring rule", "reference score", "pass bar",
        "dockerfile", "container image", "entry point",
        "resource limit", "version", "metric",
    ]
    present = [t for t in pin_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(
        "statement+criteria name no pinning values",
        present == [],
        f"present={present}",
    )
    subject_terms = ["bio-inspired", "bioinspired", "analogy", "design-by-analogy"]
    present_subj = [t for t in subject_terms if t in text]
    check(
        "statement+criteria name no subject terms",
        present_subj == [],
        f"present={present_subj}",
    )


def fixture_checks():
    print("== SYNTHETIC exact-fraction fixtures (offline) ==")
    print("   (Labeled SYNTHETIC: these model the entry's missing pins,")
    print("    not the source paper's subject matter.)")

    def beats(score, baseline):
        return score > baseline

    # One submission, two unstated baselines -> opposite verdicts.
    s = Fraction(3, 5)
    check("SYNTHETIC score 3/5 beats unstated baseline 1/2", beats(s, Fraction(1, 2)))
    check("SYNTHETIC score 3/5 fails unstated baseline 7/10", not beats(s, Fraction(7, 10)))
    # Controls behave identically under both baselines.
    check("SYNTHETIC control 4/5 beats both baselines",
          beats(Fraction(4, 5), Fraction(1, 2)) and beats(Fraction(4, 5), Fraction(7, 10)))
    check("SYNTHETIC control 0 beats neither baseline",
          not beats(Fraction(0), Fraction(1, 2)) and not beats(Fraction(0), Fraction(7, 10)))

    # Metric-choice flip: winner depends on the unstated metric.
    x = {"metric_a": Fraction(4, 5), "metric_b": Fraction(2, 5)}
    y = {"metric_a": Fraction(2, 5), "metric_b": Fraction(4, 5)}
    check("SYNTHETIC metric-choice flip: X wins under metric_a", x["metric_a"] > y["metric_a"])
    check("SYNTHETIC metric-choice flip: Y wins under metric_b", y["metric_b"] > x["metric_b"])

    # Weighting rank flip: X(9/10,1/10) vs Y(1/2,1/2).
    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    xp = (Fraction(9, 10), Fraction(1, 10))
    yp = (Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC rank flip: X>Y under weighting (9,1) (41/50 > 1/2)",
          weighted(xp, (9, 1)) == Fraction(41, 50) and weighted(xp, (9, 1)) > weighted(yp, (9, 1)))
    check("SYNTHETIC rank flip: X<Y under weighting (1,9) (9/50 < 1/2)",
          weighted(xp, (1, 9)) == Fraction(9, 50) and weighted(xp, (1, 9)) < weighted(yp, (1, 9)))

    # Seed straddle: two runs of one container under different
    # unpinned seeds straddle the bar 1/2.
    check("SYNTHETIC seed straddle: seed-A score 3/5 passes bar 1/2",
          beats(Fraction(3, 5), Fraction(1, 2)))
    check("SYNTHETIC seed straddle: seed-B score 2/5 fails bar 1/2",
          not beats(Fraction(2, 5), Fraction(1, 2)))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def norm_title(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    return re.sub(r"\s+", " ", t).strip().lower()


def live_checks():
    print("== Live source check ==")
    confirmed = skipped = failed = 0

    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message", {})
        titles = m.get("title") or [""]
        title_ok = norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = []
        for key in ("issued", "published-print", "published-online", "created"):
            parts = (m.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                years.append(parts[0][0])
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref title+year match (years={years})")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:  # network error -> treat as skip, other provider may confirm
        skipped += 1
        print(f"[SKIP] Crossref error {type(e).__name__}: {e}")

    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = norm_title(d.get("title")) == norm_title(EXPECTED_TITLE)
        year = d.get("publication_year")
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex title+year match ({d.get('id')}, year={year})")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error {type(e).__name__}: {e}")

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live check: >=1 provider confirms and none fail", confirmed >= 1 and failed == 0)


def main():
    offline = "--offline" in sys.argv[1:]
    catalog_checks()
    fixture_checks()
    if offline:
        print("== Live source check skipped (--offline) ==")
    else:
        live_checks()
    total = len(RESULTS)
    passed = sum(RESULTS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks passed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
