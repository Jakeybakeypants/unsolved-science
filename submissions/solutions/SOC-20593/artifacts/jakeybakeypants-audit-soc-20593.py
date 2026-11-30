#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20593.

Problem: SOC-20593 - "The state spends first: Logic, facts, fictions,
open questions" (2016, DOI 10.1080/01603477.2016.1147333). The catalog
grades this literature entry as tier2_simulation / docker_benchmark,
whose criteria demand a "Reproducible simulation or fixed-seed
benchmark container objectively beating the public baseline.", but the
catalog entry itself names no baseline (no system, value, or citation),
no metric, no dataset, no seed value, and no simulation task, and its
verifier is still verifiers/pending/soc-20593. The literal criteria
are therefore unfalsifiable: identical submissions receive opposite
verdicts under different unstated baselines/metrics.

Modes:
  live (default): verify the source identity (title + year) against
    Crossref and OpenAlex. HTTP 429/404 from a provider is treated as
    SKIP; at least one provider must confirm. Also runs the offline
    checks.
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
    proving opposite verdicts under unstated baselines/metrics. No
    network access.

Python 3.12 standard library only. Deterministic. Exit 0 iff all
checks pass.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20593"
EXPECTED_TITLE = "The state spends first: Logic, facts, fictions, open questions"
EXPECTED_YEAR = 2016
DOI = "10.1080/01603477.2016.1147333"
SHARD_REL = "web/data/shards/social-sciences.json"

# Concrete macroeconomics task specifics: a pinned simulation task
# derived from the source would name at least one of these (a simulated
# system, quantity, or policy variable). The boilerplate statement
# names only the catalog field labels ("Economics", "Macroeconomics"),
# which are excluded here on purpose.
SPECIFICS = [
    "fiscal", "monetary", "deficit", "debt", "gdp", "inflation",
    "unemployment", "multiplier", "treasury", "spending", "tax",
    "budget", "sovereign", "central bank", "interest rate",
]
EXPECTED_CRITERIA = (
    "Reproducible simulation or fixed-seed benchmark container "
    "objectively beating the public baseline."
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
    check("tier is tier2_simulation", v.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", v.get("adapter") == "docker_benchmark")
    check("verifier is pending",
          v.get("verifier_repo") == "verifiers/pending/soc-20593",
          str(v.get("verifier_repo")))
    check("criteria match expected beat-the-baseline text",
          v.get("criteria") == EXPECTED_CRITERIA)
    pinning_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(v.keys()) <= pinning_keys, f"keys={sorted(v.keys())}")
    statement = (record.get("statement") or "").lower()
    criteria = (v.get("criteria") or "")
    found = [t for t in SPECIFICS if t in statement]
    check("statement names no concrete task specifics", found == [],
          f"found={found}")
    check("criteria contain no pinned numeric value (no baseline value, "
          "threshold, or seed value)",
          not any(ch.isdigit() for ch in criteria), repr(criteria))
    check("statement is generic boilerplate",
          "peer-reviewed open frontier" in statement)


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")
    print("SYNTHETIC fixtures use invented scores only to test the "
          "criterion's logic; they assert nothing about macroeconomics.")

    # Fixture 1: one candidate, two plausible unnamed baselines.
    # Candidate 3/5 beats weak baseline 1/2, loses to strong 7/10.
    cand = Fraction(3, 5)
    weak = Fraction(1, 2)
    strong = Fraction(7, 10)
    check("SYNTHETIC candidate 3/5 beats weak baseline 1/2", cand > weak)
    check("SYNTHETIC candidate 3/5 loses to strong baseline 7/10",
          not (cand > strong))
    check("SYNTHETIC verdict flips on baseline choice alone",
          (cand > weak) != (cand > strong))

    # Controls behave identically against both baselines.
    hi = Fraction(9, 10)
    lo = Fraction(0)
    check("SYNTHETIC control 9/10 beats both baselines",
          hi > weak and hi > strong)
    check("SYNTHETIC control 0 beats neither baseline",
          not (lo > weak) and not (lo > strong))

    # Fixture 2: two candidates, rank flips with metric weights.
    # X=(9,1), Y=(5,5). W1=(9,1): X=82 > Y=50. W2=(1,9): X=18 < Y=50.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    x1 = x[0] * w1[0] + x[1] * w1[1]
    y1 = y[0] * w1[0] + y[1] * w1[1]
    x2 = x[0] * w2[0] + x[1] * w2[1]
    y2 = y[0] * w2[0] + y[1] * w2[1]
    check("SYNTHETIC rank under W1=(9,1): X(82) > Y(50)",
          x1 == 82 and y1 == 50 and x1 > y1)
    check("SYNTHETIC rank under W2=(1,9): X(18) < Y(50)",
          x2 == 18 and y2 == 50 and x2 < y2)
    check("SYNTHETIC ranking flips on metric choice alone",
          (x1 > y1) != (x2 > y2))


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
