#!/usr/bin/env python3
"""Spec audit artifact for SOC-20161.

SOC-20161 catalogs "Defense-related R&D as a model for 'Grand Challenges'
technology policies" (Research Policy, 2012, DOI 10.1016/j.respol.2012.03.027)
as tier2_simulation / docker_benchmark, requiring a reproducible simulation
or fixed-seed benchmark container "objectively beating the public baseline",
with verifier verifiers/pending/soc-20161. The boilerplate statement names no
baseline, metric, dataset, seed value, or task, so the acceptance criterion
admits opposite verdicts on the same submission depending on unstated choices.

Live mode (default): verifies the source identity against Crossref and
OpenAlex (title + year). A provider returning HTTP 429 is treated as SKIP;
at least one provider must confirm.

Offline mode (--offline): checks the catalog entry text (title, status,
tier, adapter, baseline criterion, pending verifier, zero pinning terms or
keys) and runs labeled SYNTHETIC exact-arithmetic fixtures showing the
verdict flips on baseline/metric choice alone. The synthetic fixtures prove
nothing about defense R&D or innovation policy; they only demonstrate that
the criterion as written is underdetermined.

Python 3.12 standard library only. Deterministic in offline mode.
"""

import html
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.respol.2012.03.027"
EXPECTED_TITLE = "Defense-related R&D as a model for “Grand Challenges” technology policies"
EXPECTED_YEAR = 2012
PROBLEM_ID = "SOC-20161"

failures = []


def check(label, ok):
    print(f"{'PASS' if ok else 'FAIL'}: {label}")
    if not ok:
        failures.append(label)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_title(t):
    t = html.unescape(t or "")
    t = t.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    return re.sub(r"\s+", " ", t).strip().lower()


def live_check():
    confirmed = 0
    # Crossref
    try:
        d = fetch_json("https://api.crossref.org/works/" + urllib.request.quote(DOI, safe=""))["message"]
        titles = d.get("title") or [""]
        issued = (d.get("issued") or d.get("published") or {}).get("date-parts", [[None]])
        year = issued[0][0]
        ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check(f"Crossref title/year match ({titles[0]!r}, {year})", ok)
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: Crossref rate-limited (429)")
        else:
            check(f"Crossref fetch (HTTP {e.code})", False)
    except Exception as e:  # noqa: BLE001
        check(f"Crossref fetch ({e})", False)
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        ok = normalize_title(d.get("display_name")) == normalize_title(EXPECTED_TITLE) and d.get("publication_year") == EXPECTED_YEAR
        check(f"OpenAlex title/year match ({d.get('display_name')!r}, {d.get('publication_year')})", ok)
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: OpenAlex rate-limited (429)")
        else:
            check(f"OpenAlex fetch (HTTP {e.code})", False)
    except Exception as e:  # noqa: BLE001
        check(f"OpenAlex fetch ({e})", False)
    check("at least one provider confirmed identity", confirmed >= 1)


def find_catalog_entry():
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "social-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_check():
    entry = find_catalog_entry()
    check("catalog entry SOC-20161 found", entry is not None)
    if entry is None:
        return
    v = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = v.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches", normalize_title(entry.get("title")) == normalize_title(EXPECTED_TITLE))
    check("catalog status open", entry.get("status") == "open")
    check("catalog year 2012", entry.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier2_simulation", v.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", v.get("adapter") == "docker_benchmark")
    check("criteria require beating the public baseline", "beating the public baseline" in criteria.lower())
    check("criteria mention fixed-seed benchmark", "fixed-seed" in criteria.lower())
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/soc-20161")
    check("statement is boilerplate (open frontier)", "peer-reviewed open frontier" in statement.lower())

    pinning_keys = [k for k in v if k not in {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}]
    check(f"verification object has no pinning keys (extra: {pinning_keys})", pinning_keys == [])

    pinning_terms = [
        "baseline score", "baseline =", "metric:", "dataset:", "seed =", "seed:",
        "tolerance", "threshold", "accuracy", "rmse", "objective function",
        "task:", "input format", "output format", "darpa", "defense budget",
        "spending", "procurement", "innovation output", "patent count",
    ]
    present = [t for t in pinning_terms if t in text]
    check(f"statement+criteria name no pinned baseline/metric/dataset/seed/task (found: {present})", present == [])

    # --- Labeled SYNTHETIC fixtures (exact arithmetic; prove no policy claim) ---
    # Fixture 1: one fixed method score beats a weak unstated baseline and
    # loses to a strong one. The criterion names no baseline, so both
    # verdicts are compliant readings.
    method = Fraction(3, 5)
    weak_baseline = Fraction(1, 2)
    strong_baseline = Fraction(7, 10)
    check("SYNTHETIC fixture 1: method 3/5 beats weak baseline 1/2", method > weak_baseline)
    check("SYNTHETIC fixture 1: method 3/5 loses to strong baseline 7/10 (verdict flips)", method < strong_baseline)
    control = Fraction(4, 5)
    check("SYNTHETIC fixture 1 control: 4/5 beats both baselines", control > weak_baseline and control > strong_baseline)

    # Fixture 2: two methods rank-flip across two plausible metric weightings,
    # so "objectively beating" is undefined without a named metric.
    x = (9, 1)
    y = (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    score = lambda m, w: m[0] * w[0] + m[1] * w[1]
    check("SYNTHETIC fixture 2: X beats Y under weighting (9,1) [82 > 50]", score(x, w1) == 82 and score(y, w1) == 50 and score(x, w1) > score(y, w1))
    check("SYNTHETIC fixture 2: X loses to Y under weighting (1,9) [18 < 50] (rank flips)", score(x, w2) == 18 and score(y, w2) == 50 and score(x, w2) < score(y, w2))

    # Fixture 3: zero control fails under every baseline reading.
    zero = Fraction(0, 1)
    check("SYNTHETIC fixture 3: zero score beats no baseline", not (zero > weak_baseline) and not (zero > strong_baseline))


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
