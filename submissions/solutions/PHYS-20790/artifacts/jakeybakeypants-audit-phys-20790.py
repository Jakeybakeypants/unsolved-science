#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20790 (Unsolved Science).

PHYS-20790 grades the 2003 paper "Phytoextraction crop disposal-an unsolved
problem" (DOI 10.1016/j.envpol.2003.09.012) as tier2_simulation /
docker_benchmark whose criterion requires "objectively beating the public
baseline", but the catalog record names no baseline, metric, dataset, split,
scoring rule, seed value, or pass margin, and the verifier is pending.

Modes:
  live (default): verify the source identity (title + year) via Crossref
      and OpenAlex. HTTP 429/404 from a provider is treated as SKIP; at
      least one provider must confirm. Crossref print year (2004) vs
      online/catalog year (2003) is accepted with a note.
  --offline: catalog-record checks plus labeled SYNTHETIC exact-fraction
      fixtures proving that the same submission passes or fails depending
      on unstated baseline / margin / metric-weighting choices.

All fixtures are SYNTHETIC. No claim is made about the paper's subject
matter. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.envpol.2003.09.012"
EXPECTED_TITLE = "phytoextraction crop disposal an unsolved problem"
EXPECTED_YEAR = 2003
PROBLEM_ID = "PHYS-20790"

RESULTS = []


def report(name, status, detail=""):
    RESULTS.append((name, status))
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)


def normalize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = data.get("title") or []
        title_ok = bool(titles) and normalize(titles[0]) == EXPECTED_TITLE
        year = None
        for key in ("published-online", "issued", "published-print", "published"):
            parts = (data.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        # Catalog/OpenAlex year is 2003 (online); Crossref print year is 2004.
        year_ok = year in (EXPECTED_YEAR, EXPECTED_YEAR + 1)
        if title_ok and year_ok:
            report("Crossref title+year", "PASS", f"title={titles[0]!r} year={year}")
            confirmed += 1
        else:
            report("Crossref title+year", "FAIL", f"title={titles!r} year={year}")
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            report("Crossref title+year", "SKIP", f"HTTP {exc.code}")
        else:
            report("Crossref title+year", "FAIL", f"HTTP {exc.code}")
            failed += 1
    except Exception as exc:  # network error etc. -> treat as SKIP
        report("Crossref title+year", "SKIP", f"{type(exc).__name__}: {exc}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize(title) == EXPECTED_TITLE
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            report("OpenAlex title+year", "PASS", f"id={data.get('id')} title={title!r} year={year}")
            confirmed += 1
        else:
            report("OpenAlex title+year", "FAIL", f"title={title!r} year={year}")
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            report("OpenAlex title+year", "SKIP", f"HTTP {exc.code}")
        else:
            report("OpenAlex title+year", "FAIL", f"HTTP {exc.code}")
            failed += 1
    except Exception as exc:
        report("OpenAlex title+year", "SKIP", f"{type(exc).__name__}: {exc}")

    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, failed={failed})")
    return 0 if ok else 1


def load_record():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "web/data/shards/physical-sciences.json",
        Path.cwd() / "web/data/shards/physical-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
    return None


def offline_check():
    ok = True

    rec = load_record()
    if rec is None:
        report("catalog record present", "FAIL", f"{PROBLEM_ID} not found in physical-sciences shard")
        print("OVERALL: FAIL")
        return 1
    report("catalog record present", "PASS", f"status={rec.get('status')}")

    ver = rec.get("verification") or {}
    checks = [
        ("tier is tier2_simulation", ver.get("tier") == "tier2_simulation", str(ver.get("tier"))),
        ("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark", str(ver.get("adapter"))),
        ("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-20790", str(ver.get("verifier_repo"))),
        ("criteria demand beating 'the public baseline'", "public baseline" in (ver.get("criteria") or ""), (ver.get("criteria") or "")[:80]),
    ]
    for name, passed, detail in checks:
        report(name, "PASS" if passed else "FAIL", detail)
        ok = ok and passed

    pinning_keys = set(ver.keys()) - {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    passed = not pinning_keys
    report("verification object has zero pinning keys", "PASS" if passed else "FAIL", f"extra keys: {sorted(pinning_keys)}")
    ok = ok and passed

    text = normalize((rec.get("statement") or "") + " " + (ver.get("criteria") or ""))
    pinning_terms = [
        "named baseline", "baseline score", "metric", "dataset", "split",
        "margin", "threshold", "accuracy", "f1 score", "rmse", "weighting",
        "scoring rule", "pass bar", "seed value", "random state", "dockerfile",
    ]
    found = [t for t in pinning_terms if t in text]
    passed = not found
    report("statement+criteria name no baseline/metric/dataset/margin/seed", "PASS" if passed else "FAIL", f"found: {found}")
    ok = ok and passed

    src = ((rec.get("sources") or [{}])[0].get("url") or "")
    passed = DOI in src
    report("source URL is the DOI", "PASS" if passed else "FAIL", src)
    ok = ok and passed

    # --- SYNTHETIC fixtures (exact fractions; no subject-matter claim) ---
    print("--- SYNTHETIC fixtures (exact fractions) ---")

    score = Fraction(3, 5)
    beats_low = score > Fraction(1, 2)
    beats_high = score > Fraction(7, 10)
    passed = beats_low and not beats_high
    report("SYNTHETIC score 3/5 beats baseline 1/2 but fails baseline 7/10 (opposite verdicts)",
           "PASS" if passed else "FAIL", f"3/5>1/2={beats_low}, 3/5>7/10={beats_high}")
    ok = ok and passed

    ctrl_high = Fraction(4, 5)
    ctrl_zero = Fraction(0)
    passed = (ctrl_high > Fraction(1, 2) and ctrl_high > Fraction(7, 10)
              and not (ctrl_zero > Fraction(1, 2)) and not (ctrl_zero > Fraction(7, 10)))
    report("SYNTHETIC controls: 4/5 beats both baselines, 0 beats neither",
           "PASS" if passed else "FAIL")
    ok = ok and passed

    baseline = Fraction(1, 2)
    margin0 = (score - baseline) >= Fraction(0)
    margin_big = (score - baseline) >= Fraction(1, 5)
    passed = margin0 and not margin_big
    report("SYNTHETIC margin flip: 3/5 vs 1/2 passes margin 0, fails margin 1/5",
           "PASS" if passed else "FAIL", f"diff={score - baseline}")
    ok = ok and passed

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    x1, y1 = weighted(x, w1), weighted(y, w1)
    x2, y2 = weighted(x, w2), weighted(y, w2)
    passed = (x1 > y1) and (x2 < y2)
    report("SYNTHETIC weighting rank flip: X(9,1) vs Y(5,5)",
           "PASS" if passed else "FAIL",
           f"w=(9/10,1/10): X={x1} > Y={y1}; w=(1/10,9/10): X={x2} < Y={y2}")
    ok = ok and passed

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_check()
    return live_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
