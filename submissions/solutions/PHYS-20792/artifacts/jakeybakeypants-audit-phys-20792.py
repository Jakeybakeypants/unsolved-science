#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20792.

Catalog entry PHYS-20792 ("The Rising Tide of Ocean Diseases: Unsolved
Problems and Research Priorities", 2004, DOI 10.2307/3868363) is graded
tier2_simulation / docker_benchmark with criteria "Reproducible simulation
or fixed-seed benchmark container objectively beating the public baseline."
and verifier verifiers/pending/phys-20792. This artifact demonstrates that
the entry pins no baseline, metric, dataset, split, scoring rule, seed
value, or pass bar, so the literal criteria admit opposite verdicts.

Live mode (default): checks the DOI title+year via Crossref and OpenAlex
(requires >=1 provider to confirm; HTTP 429/404 are treated as SKIP).

Offline mode (--offline): catalog checks plus labeled SYNTHETIC
exact-fraction fixtures proving verdict flips under unstated
baselines/bars/margins/weightings.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.2307/3868363"
EXPECTED_TITLE = "The Rising Tide of Ocean Diseases: Unsolved Problems and Research Priorities"
EXPECTED_YEAR = 2004

CATALOG_PATH = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"
PROBLEM_ID = "PHYS-20792"


def normalize(text):
    return " ".join(text.lower().split()).strip(" .")


def title_matches(found, expected):
    a, b = normalize(found), normalize(expected)
    return a == b or a in b or b in a


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    failed = 0
    skipped = 0
    # Crossref
    try:
        data = http_get_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years or (years and abs(years[0] - EXPECTED_YEAR) <= 1)
        if title_matches(title, EXPECTED_TITLE) and year_ok:
            print(f"Crossref: title match, years={years} -- CONFIRMED")
            confirmed += 1
        else:
            print(f"Crossref: title={title!r} years={years} -- MISMATCH")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"Crossref: HTTP {e.code} -- SKIP")
            skipped += 1
        else:
            print(f"Crossref: HTTP {e.code} -- SKIP")
            skipped += 1
    except Exception as e:  # network etc.
        print(f"Crossref: error {e!r} -- SKIP")
        skipped += 1
    # OpenAlex
    try:
        data = http_get_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        if title_matches(title, EXPECTED_TITLE) and year == EXPECTED_YEAR:
            print(f"OpenAlex: title match, year={year}, id={data.get('id')} -- CONFIRMED")
            confirmed += 1
        else:
            print(f"OpenAlex: title={title!r} year={year} -- MISMATCH")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"OpenAlex: HTTP {e.code} -- SKIP")
            skipped += 1
        else:
            print(f"OpenAlex: HTTP {e.code} -- SKIP")
            skipped += 1
    except Exception as e:
        print(f"OpenAlex: error {e!r} -- SKIP")
        skipped += 1
    ok = confirmed >= 1 and failed == 0
    print(f"Live source check: confirmed={confirmed} failed={failed} skipped={skipped}")
    return ok


def load_record():
    data = json.load(open(CATALOG_PATH))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in catalog")


def offline_check():
    checks = []
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    checks.append(("tier is tier2_simulation", ver.get("tier") == "tier2_simulation"))
    checks.append(("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark"))
    checks.append((
        "criteria is the generic 'beating the public baseline' text",
        criteria == "Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.",
    ))
    checks.append(("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-20792"))
    pinning_keys = {"baseline", "metric", "dataset", "split", "scoring", "seed",
                    "threshold", "margin", "tolerance", "container"}
    checks.append((
        "verification object has zero pinning keys",
        not (set(ver.keys()) & pinning_keys),
    ))
    checks.append((
        "statement is boilerplate (no task content)",
        statement.startswith("Peer-reviewed open frontier (2004, 348 citations)"),
    ))
    text = (statement + " " + criteria).lower()
    # Terms that would pin a specific benchmark element. The generic word
    # "baseline" appears in the criteria but names no specific baseline.
    pin_terms = ["dataset", "metric", "split", "seed=", "seed value", "scoring",
                 "margin", "tolerance", "threshold", "rmse", "accuracy",
                 "train", "test set", "weighting", "pass bar"]
    named = [t for t in pin_terms if t in text]
    checks.append((f"statement+criteria name no pinning term (found: {named})", not named))
    checks.append((
        "generic word 'baseline' present but no named baseline",
        "baseline" in text and not named,
    ))
    checks.append(("entry explicitly requests community audit", rec.get("spec_audit") == "community_audit_needed"))

    # ---- SYNTHETIC fixtures (exact fractions; not data about the paper) ----
    def beats(score, baseline, margin=Fraction(0)):
        return score > baseline + margin

    s = Fraction(3, 5)
    checks.append(("SYNTHETIC: score 3/5 beats baseline 1/2", beats(s, Fraction(1, 2))))
    checks.append(("SYNTHETIC: score 3/5 fails baseline 7/10 (opposite verdict)", not beats(s, Fraction(7, 10))))
    checks.append(("SYNTHETIC control: 4/5 beats both baselines", beats(Fraction(4, 5), Fraction(1, 2)) and beats(Fraction(4, 5), Fraction(7, 10))))
    checks.append(("SYNTHETIC control: 0 beats neither baseline", not beats(Fraction(0), Fraction(1, 2)) and not beats(Fraction(0), Fraction(7, 10))))
    checks.append(("SYNTHETIC: 3/5 vs 1/2 passes margin 0", beats(s, Fraction(1, 2), Fraction(0))))
    checks.append(("SYNTHETIC: 3/5 vs 1/2 fails margin 1/5 (margin flip)", not beats(s, Fraction(1, 2), Fraction(1, 5))))

    # Metric-weighting rank flip: X=(9,1), Y=(5,5); weights (9,1) vs (1,9).
    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    x1, y1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x2, y2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    checks.append((f"SYNTHETIC: weighting (9,1) ranks X>Y ({x1} > {y1})", x1 > y1))
    checks.append((f"SYNTHETIC: weighting (1,9) ranks X<Y ({x2} < {y2}) (rank flip)", x2 < y2))

    all_ok = True
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}")
        all_ok = all_ok and ok
    print(f"Offline checks: {sum(1 for _, ok in checks if ok)}/{len(checks)} passed")
    return all_ok


def main():
    if "--offline" in sys.argv:
        ok = offline_check()
    else:
        ok = live_check()
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
