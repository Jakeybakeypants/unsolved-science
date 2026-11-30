#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21206 (Unsolved Science).

Problem: "An Open Question on the Origin of Life: The First Forms of
Metabolism" (DOI 10.1002/cbdv.201200281, 2012), catalogued as
tier2_simulation / docker_benchmark whose criterion is "objectively
beating the public baseline" -- with no baseline, metric, dataset, seed,
or simulation task named anywhere in the entry, and verifier pending.

Modes:
  (default)  Live bibliographic identity check via Crossref + OpenAlex
             (stdlib urllib). Verifies title/year only; makes no claim
             about origin-of-life science.
  --offline  Exact catalog-text checks on
             web/data/shards/physical-sciences.json plus two labeled
             SYNTHETIC fixtures (exact Fractions/integers, invented
             units -- not metabolism data) proving the criterion as
             written admits opposite verdicts for the same submission.

Exit code 0 iff OVERALL: PASS. Python 3.12 standard library only.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1002/cbdv.201200281"
EXPECTED_TITLE = "An Open Question on the Origin of Life: The First Forms of Metabolism"
EXPECTED_YEAR = 2012
PROBLEM_ID = "PHYS-21206"
SHARD = "web/data/shards/physical-sciences.json"


def norm(s):
    return " ".join(str(s).lower().split())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def live_checks():
    ok = True
    crossref = fetch_json(f"https://api.crossref.org/works/{DOI}")
    msg = crossref["message"]
    cr_title = (msg.get("title") or [""])[0]
    cr_year = msg["issued"]["date-parts"][0][0]
    print(f"Crossref title: {cr_title!r}, year: {cr_year}")
    c1 = norm(cr_title) == norm(EXPECTED_TITLE)
    c2 = cr_year == EXPECTED_YEAR
    print(f"  title match: {'PASS' if c1 else 'FAIL'}; year=={EXPECTED_YEAR}: {'PASS' if c2 else 'FAIL'}")
    ok = ok and c1 and c2

    oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    oa_title = oa.get("title") or ""
    oa_year = oa.get("publication_year")
    print(f"OpenAlex title: {oa_title!r}, year: {oa_year}")
    c3 = norm(oa_title) == norm(EXPECTED_TITLE)
    c4 = oa_year == EXPECTED_YEAR
    c5 = norm(cr_title) == norm(oa_title)
    print(f"  title match: {'PASS' if c3 else 'FAIL'}; year=={EXPECTED_YEAR}: {'PASS' if c4 else 'FAIL'}; titles agree: {'PASS' if c5 else 'FAIL'}")
    ok = ok and c3 and c4 and c5
    return ok


def find_shard():
    # Artifact lives at submissions/solutions/PHYS-21206/artifacts/;
    # repo root is four levels up. Also allow running from repo root.
    here = Path(__file__).resolve()
    for base in [Path.cwd(), here.parents[4] if len(here.parents) > 4 else here]:
        p = base / SHARD
        if p.exists():
            return p
    return Path.cwd() / SHARD


def offline_checks():
    ok = True
    data = json.loads(find_shard().read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if entry is None:
        print(f"{PROBLEM_ID} not found in shard: FAIL")
        return False
    title = entry.get("title", "")
    statement = entry.get("statement", "")
    ver = entry.get("verification") or {}
    criteria = ver.get("criteria", "")
    text = norm(statement + " " + criteria)

    def chk(label, cond):
        nonlocal ok
        print(f"  {label}: {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    print("Catalog checks:")
    chk('title contains "Open Question"', "open question" in norm(title))
    chk("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    chk("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    chk('criteria mention "public baseline"', "public baseline" in norm(criteria))
    chk("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-21206")
    # No pinned benchmark spec anywhere in the entry: no extra keys that
    # could pin a baseline/metric/dataset/seed/task/tolerance, and the
    # prose names none of them concretely.
    pin_keys = {"baseline", "metric", "dataset", "seed", "task", "tolerance", "benchmark"}
    chk("no pinning keys in entry/verification",
        not (pin_keys & set(entry)) and not (pin_keys & set(ver)))
    chk("no concrete metric/dataset/seed named in statement+criteria",
        all(t not in text for t in ["metric:", "dataset:", "seed:", "tolerance:",
                                     "accuracy", "rmse", "f1-score", "benchmark dataset"]))

    print("SYNTHETIC fixture 1 (baseline shopping; invented units, not metabolism data):")
    method = Fraction(3, 5)
    weak, strong = Fraction(1, 2), Fraction(7, 10)
    beats_weak, beats_strong = method > weak, method > strong
    print(f"  method {method} beats weak {weak}: {beats_weak}; beats strong {strong}: {beats_strong}")
    chk("same method passes vs weak baseline, fails vs strong (verdict flip)",
        beats_weak and not beats_strong)

    print("SYNTHETIC fixture 2 (metric weighting flip; invented models, not metabolism data):")
    # X: high yield, low stability. Y: balanced. No weighting is pinned,
    # so both weightings are admissible readings of "beating the baseline".
    x = {"yield": 9, "stability": 1}
    y = {"yield": 5, "stability": 5}
    w1 = (9, 1)  # yield-heavy
    w2 = (1, 9)  # stability-heavy
    s1x, s1y = w1[0] * x["yield"] + w1[1] * x["stability"], w1[0] * y["yield"] + w1[1] * y["stability"]
    s2x, s2y = w2[0] * x["yield"] + w2[1] * x["stability"], w2[0] * y["yield"] + w2[1] * y["stability"]
    print(f"  W1 yield-heavy: X={s1x} vs Y={s1y} (X wins: {s1x > s1y}); W2 stability-heavy: X={s2x} vs Y={s2y} (Y wins: {s2y > s2x})")
    chk("winner flips under two admissible weightings (verdict flip)",
        s1x > s1y and s2y > s2x)
    return ok


def main():
    if "--offline" in sys.argv:
        ok = offline_checks()
    else:
        ok = live_checks()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
