#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21964 (Unsolved Science).

FORM-21964 catalogs 'Viewpoint: High-frequency phone surveys on COVID-19:
Good practices, open questions' (2021; DOI 10.1016/j.foodpol.2021.102153)
as tier2_simulation / docker_benchmark with criteria demanding a container
'objectively beating the public baseline', while naming no baseline, metric,
dataset, split, scoring rule, seed value, or container spec, and with the
verifier still pending.

Modes:
  (default)  live source check: verify DOI title+year via Crossref and
             OpenAlex (>=1 provider must confirm; HTTP 429/404 -> SKIP),
             plus the offline catalog checks.
  --offline  catalog checks + labeled SYNTHETIC exact-fraction fixtures
             proving opposite verdicts under unstated baselines/metrics/
             weightings. No network, no real benchmark data.

Python 3.12 standard library only. Prints 'OVERALL: PASS' and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.foodpol.2021.102153"
EXPECTED_TITLE = (
    "Viewpoint: High-frequency phone surveys on COVID-19: "
    "Good practices, open questions"
)
EXPECTED_YEAR = 2021
PROBLEM_ID = "FORM-21964"

checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def repo_root():
    # submissions/solutions/FORM-21964/artifacts/<this file> -> repo root
    return Path(__file__).resolve().parents[4]


def load_record():
    shard = repo_root() / "web" / "data" / "shards" / "formal-sciences.json"
    with open(shard, encoding="utf-8") as f:
        data = json.load(f)
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record FORM-21964 exists", rec is not None):
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("status is open", rec.get("status") == "open", str(rec.get("status")))
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation", str(ver.get("tier")))
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark", str(ver.get("adapter")))
    check(
        "verifier is pending",
        "pending" in (ver.get("verifier_repo") or ""),
        str(ver.get("verifier_repo")),
    )
    check(
        "criteria demand beating 'the public baseline'",
        "beating the public baseline" in criteria.lower(),
        criteria,
    )
    check(
        "criteria say 'fixed-seed' but pin no seed value",
        "fixed-seed" in criteria.lower() and "seed=" not in text and "seed value" not in text,
    )
    pinning_keys = set(ver) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys", not pinning_keys, f"extra={sorted(pinning_keys)}")
    pinning_terms = [
        "dataset", "split", "threshold", "tolerance", "weighting", "margin",
        "scoring rule", "reference score", "dockerfile", "container image",
        "entry point", "resource limit", "version", "named baseline",
    ]
    present = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", not present, f"present={present}")
    subject_terms = ["phone", "covid", "respondent", "household", "questionnaire"]
    present_subject = [t for t in subject_terms if t in text]
    check(
        "statement+criteria name no subject term (boilerplate)",
        not present_subject,
        f"present={present_subject}",
    )
    check(
        "entry self-flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )
    sources = rec.get("sources") or [{}]
    check(
        "source URL is the DOI",
        (sources[0].get("url") or "").endswith(DOI),
        str(sources[0].get("url")),
    )
    check(
        "catalog year matches expected",
        rec.get("publication_year") == EXPECTED_YEAR,
        str(rec.get("publication_year")),
    )


def norm_title(t):
    return " ".join((t or "").lower().replace(":", " ").replace("-", " ").split())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science/1.0 (mailto:jakemba7@gmail.com)"}
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message") or {}
        title = (m.get("title") or [""])[0]
        years = []
        for k in ("published", "published-print", "published-online", "issued"):
            dp = (m.get(k) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) == 1 for y in years)
        note = f"title_match={title_ok} years={years}"
        if title_ok and year_ok:
            if EXPECTED_YEAR not in years:
                note += " (print/online off-by-one tolerated)"
            confirmed += 1
            check("Crossref confirms DOI title+year", True, note)
        else:
            failed += 1
            check("Crossref confirms DOI title+year", False, note)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} (treated as SKIP)")
        else:
            failed += 1
            check("Crossref confirms DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network error -> SKIP, other provider may confirm
        skipped += 1
        print(f"[SKIP] Crossref error {type(e).__name__}: {str(e)[:80]}")

    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = d.get("display_name") or ""
        year = d.get("publication_year")
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) == 1)
        note = f"id={d.get('id')} title_match={title_ok} year={year}"
        if title_ok and year_ok:
            if year != EXPECTED_YEAR:
                note += " (print/online off-by-one tolerated)"
            confirmed += 1
            check("OpenAlex confirms DOI title+year", True, note)
        else:
            failed += 1
            check("OpenAlex confirms DOI title+year", False, note)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} (treated as SKIP)")
        else:
            failed += 1
            check("OpenAlex confirms DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error {type(e).__name__}: {str(e)[:80]}")

    check(
        "at least one provider confirms source identity",
        confirmed >= 1,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; no real benchmark data) ---")

    # 1. Baseline flip: one fixed score, two unstated baselines.
    score = Fraction(3, 5)
    check(
        "SYNTHETIC score 3/5 beats unstated baseline 1/2",
        score > Fraction(1, 2),
        f"{score} > 1/2",
    )
    check(
        "SYNTHETIC score 3/5 fails unstated baseline 7/10",
        score < Fraction(7, 10),
        f"{score} < 7/10 (opposite verdict)",
    )

    # 2. Controls: verdicts that agree under both baselines.
    check("SYNTHETIC control 4/5 beats both baselines", Fraction(4, 5) > Fraction(7, 10) > Fraction(1, 2))
    check("SYNTHETIC control 0 beats neither baseline", Fraction(0) < Fraction(1, 2))

    # 3. Metric-choice flip: same submission, two unstated metrics.
    sub = {"accuracy": Fraction(3, 5), "coverage": Fraction(2, 5)}
    base = {"accuracy": Fraction(1, 2), "coverage": Fraction(1, 2)}
    check(
        "SYNTHETIC submission passes under accuracy-only metric",
        sub["accuracy"] > base["accuracy"],
        f"{sub['accuracy']} > {base['accuracy']}",
    )
    check(
        "SYNTHETIC submission fails under coverage-only metric",
        sub["coverage"] < base["coverage"],
        f"{sub['coverage']} < {base['coverage']} (opposite verdict)",
    )

    # 4. Rank flip under unstated metric weighting.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(v, w):
        return (w[0] * v[0] + w[1] * v[1]) / (w[0] + w[1])

    x1, y1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x2, y2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check(
        "SYNTHETIC X outranks Y under weighting (9,1)",
        x1 > y1,
        f"X={x1} Y={y1}",
    )
    check(
        "SYNTHETIC X ranks below Y under weighting (1,9)",
        x2 < y2,
        f"X={x2} Y={y2} (rank flip)",
    )


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        print("Mode: offline (catalog checks + synthetic fixtures)")
        catalog_checks()
        synthetic_fixtures()
    else:
        print("Mode: live (source check + catalog checks + synthetic fixtures)")
        live_checks()
        catalog_checks()
        synthetic_fixtures()
    passed = sum(1 for _, ok in checks if ok)
    total = len(checks)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks passed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
