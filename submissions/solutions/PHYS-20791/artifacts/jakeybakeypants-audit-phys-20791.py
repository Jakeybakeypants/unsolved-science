#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-20791 (Unsolved Science).

PHYS-20791 catalogues "Modelling of fuel droplet heating and evaporation:
Recent results and unsolved problems" (2017, DOI 10.1016/j.fuel.2017.01.048)
as tier2_simulation / docker_benchmark with criteria "Reproducible
simulation or fixed-seed benchmark container objectively beating the public
baseline." and verifier verifiers/pending/phys-20791. The record names no
baseline, metric, dataset, split, scoring rule, seed value, or pass margin,
so the same submission can pass or fail depending on unstated choices.

Modes:
  live (default): verify the source identity (title + year) for the DOI via
                  Crossref and OpenAlex. HTTP 429/404 and network errors
                  are SKIP; at least one provider must confirm.
  --offline:      check the catalog record itself and run exact-fraction
                  SYNTHETIC fixtures proving opposite verdicts under
                  unstated baselines, margins, and metric weightings.

The synthetic fixtures are invented numbers used only to demonstrate that
the acceptance criteria are under-specified; they make no claim about the
paper's subject matter. Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-20791"
EXPECTED_TITLE = (
    "Modelling of fuel droplet heating and evaporation: "
    "Recent results and unsolved problems"
)
EXPECTED_YEAR = 2017
DOI = "10.1016/j.fuel.2017.01.048"
SHARD_REL = Path("web/data/shards/physical-sciences.json")

results = []


def record(ok, label, detail=""):
    results.append(ok)
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {label}"
    if detail:
        line += f" -- {detail}"
    print(line)


def normalize_title(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


# ---------------------------------------------------------------- live mode

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"}
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_provider(name, url, extract):
    """Return 'confirm', 'fail', or 'skip' for one provider."""
    try:
        payload = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"[SKIP] {name}: HTTP {exc.code} (treated as skip)")
            return "skip"
        print(f"[SKIP] {name}: HTTP {exc.code} (treated as skip)")
        return "skip"
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"[SKIP] {name}: {type(exc).__name__}: {exc} (treated as skip)")
        return "skip"
    try:
        title, year = extract(payload)
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        print(f"[SKIP] {name}: unexpected payload shape ({exc})")
        return "skip"
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
    if title_ok and year_ok:
        note = "" if year == EXPECTED_YEAR else " (print-vs-online year tolerated)"
        print(f"[PASS] {name}: title and year match (year={year}){note}")
        return "confirm"
    print(
        f"[FAIL] {name}: title_ok={title_ok} year={year} "
        f"(expected title {EXPECTED_TITLE!r}, year {EXPECTED_YEAR})"
    )
    return "fail"


def crossref_extract(payload):
    msg = payload["message"]
    title = msg["title"][0]
    year = None
    for key in ("published-print", "published-online", "published", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    return title, year


def openalex_extract(payload):
    title = payload.get("title") or payload.get("display_name")
    return title, payload.get("publication_year")


def run_live():
    print(f"Live source check for {PROBLEM_ID} (DOI {DOI})")
    outcomes = [
        check_provider(
            "Crossref",
            f"https://api.crossref.org/works/{DOI}",
            crossref_extract,
        ),
        check_provider(
            "OpenAlex",
            f"https://api.openalex.org/works/doi:{DOI}",
            openalex_extract,
        ),
    ]
    confirmed = outcomes.count("confirm")
    failed = outcomes.count("fail")
    record(
        confirmed >= 1 and failed == 0,
        "at least one provider confirms identity, none contradict",
        f"confirmed={confirmed}, failed={failed}, skipped={outcomes.count('skip')}",
    )


# ------------------------------------------------------------- offline mode

def find_shard():
    here = Path(__file__).resolve()
    # artifacts -> PHYS-20791 -> solutions -> submissions -> repo root
    candidates = [here.parents[4] / SHARD_REL]
    for parent in here.parents:
        candidates.append(parent / SHARD_REL)
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", [])
    )
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


PINNING_KEYS = {
    "baseline", "baseline_name", "baseline_version", "baseline_score",
    "metric", "dataset", "datasets", "split", "seed", "random_seed",
    "margin", "pass_bar", "threshold", "tolerance", "scoring",
    "scoring_rule", "container", "image", "weighting", "aggregation",
}

PINNING_TERMS = [
    "dataset", "metric", "split", "scoring", "margin", "threshold",
    "tolerance", "rmse", "mae", "weighting",
]


def run_offline():
    print(f"Offline catalog checks for {PROBLEM_ID}")
    rec = load_record()
    record(rec is not None, "catalog record exists in physical-sciences shard")
    if rec is None:
        return

    ver = rec.get("verification") or {}
    criteria = ver.get("criteria") or ""
    statement = rec.get("statement") or ""

    record(
        ver.get("tier") == "tier2_simulation",
        "tier is tier2_simulation",
        f"tier={ver.get('tier')!r}",
    )
    record(
        ver.get("adapter") == "docker_benchmark",
        "adapter is docker_benchmark",
        f"adapter={ver.get('adapter')!r}",
    )
    record(
        ver.get("verifier_repo") == "verifiers/pending/phys-20791",
        "verifier is still pending",
        f"verifier_repo={ver.get('verifier_repo')!r}",
    )
    record(
        "public baseline" in criteria.lower(),
        "criteria demand beating 'the public baseline'",
        f"criteria={criteria!r}",
    )
    record(
        not (set(ver.keys()) & PINNING_KEYS),
        "verification object has zero pinning keys",
        f"keys={sorted(ver.keys())}",
    )
    record(
        not re.search(r"\d", criteria),
        "criteria pin no numeric seed value, margin, or pass bar",
        "no digits anywhere in the criteria text",
    )
    lowered = statement.lower()
    hits = [
        term for term in PINNING_TERMS
        if re.search(rf"\b{re.escape(term)}\b", lowered)
    ]
    record(
        not hits,
        "boilerplate statement names no dataset/metric/split/scoring term",
        f"hits={hits}",
    )
    record(
        "peer-reviewed open frontier" in lowered,
        "statement is the generic boilerplate, not a pinned problem",
    )

    print("SYNTHETIC exact-fraction fixtures (invented scores; not paper data):")

    score = Fraction(3, 5)
    base_low, base_high = Fraction(1, 2), Fraction(7, 10)
    record(
        score > base_low and score < base_high,
        "SYNTHETIC: score 3/5 beats baseline 1/2 but fails baseline 7/10",
        "same submission, opposite verdicts under two unstated baselines",
    )
    record(
        Fraction(4, 5) > base_high and Fraction(0) < base_low,
        "SYNTHETIC controls: 4/5 beats both baselines, 0 beats neither",
    )
    record(
        score >= base_low + 0 and score < base_low + Fraction(1, 5),
        "SYNTHETIC margin flip: 3/5 vs 1/2 passes margin 0, fails margin 1/5",
        "3/5 < 1/2 + 1/5 = 7/10",
    )

    # Two sub-metrics out of 10; unstated weighting flips the ranking.
    x, y = (9, 1), (5, 5)
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]
    x1, y1 = weighted(x, w1), weighted(y, w1)
    x2, y2 = weighted(x, w2), weighted(y, w2)
    record(
        x1 > y1 and x2 < y2,
        "SYNTHETIC weighting flip: X(9,1) beats Y(5,5) under w=(9/10,1/10), "
        "loses under w=(1/10,9/10)",
        f"{x1}>{y1} vs {x2}<{y2}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="run catalog checks + synthetic fixtures instead of live checks",
    )
    args = parser.parse_args()
    if args.offline:
        run_offline()
    else:
        run_live()
    overall = all(results) and len(results) > 0
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
