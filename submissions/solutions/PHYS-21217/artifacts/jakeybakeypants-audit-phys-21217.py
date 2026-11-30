#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21217 (Unsolved Science).

Problem: PHYS-21217 -- "OPEN QUESTIONS IN ORIGIN OF LIFE: EXPERIMENTAL
STUDIES ON THE ORIGIN OF NUCLEIC ACIDS AND PROTEINS WITH SPECIFIC AND
FUNCTIONAL SEQUENCES BY A CHEMICAL SYNTHETIC BIOLOGY APPROACH"
(Adamala et al., Computational and Structural Biotechnology Journal,
2014; DOI 10.5936/csbj.201402004; OpenAlex W2150072745).

Claim audited: the catalog grades this open-questions review as
tier2_simulation / docker_benchmark with the criterion "Reproducible
simulation or fixed-seed benchmark container objectively beating the
public baseline", but the entry names no baseline, metric, dataset,
seed, tolerance, or simulation task, and the verifier is still
verifiers/pending/phys-21217. Because the "public baseline" and the
metric are both unstated, the same submission can pass or fail
depending only on choices the specification never makes.

Modes:
  (default)  Live source check: Crossref + OpenAlex for the DOI must
             agree with the catalog title and year.
  --offline  Exact offline test against the checked-out catalog shard,
             plus labeled SYNTHETIC fixtures that prove opposite
             verdicts under two readings of the same criterion.

Python 3.12 standard library only. Deterministic. The synthetic
fixtures are labeled synthetic and prove no origin-of-life claim;
they demonstrate only that the acceptance criterion, as written,
admits opposite verdicts for one fixed submission.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.5936/csbj.201402004"
EXPECTED_TITLE = (
    "OPEN QUESTIONS IN ORIGIN OF LIFE: EXPERIMENTAL STUDIES ON THE ORIGIN "
    "OF NUCLEIC ACIDS AND PROTEINS WITH SPECIFIC AND FUNCTIONAL SEQUENCES "
    "BY A CHEMICAL SYNTHETIC BIOLOGY APPROACH"
)
EXPECTED_YEAR = 2014
PROBLEM_ID = "PHYS-21217"

failures = []


def check(label, ok):
    print(f"{'PASS' if ok else 'FAIL'}: {label}")
    if not ok:
        failures.append(label)
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Muse/1.0 spec-audit artifact"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def live_check():
    print("== Live source check (Crossref + OpenAlex) ==")
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}").get("message", {})
        cr_title = (cr.get("title") or [""])[0]
        cr_year = (((cr.get("issued") or {}).get("date-parts") or [[None]])[0][0])
        print(f"Crossref title: {cr_title!r}")
        print(f"Crossref year: {cr_year}")
        check("Crossref title matches catalog", cr_title == EXPECTED_TITLE)
        check("Crossref year matches catalog", cr_year == EXPECTED_YEAR)
    except Exception as exc:  # network/API failure is a hard failure here
        check(f"Crossref fetch ({exc})", False)
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        oa_title = oa.get("title") or ""
        oa_year = oa.get("publication_year")
        print(f"OpenAlex title: {oa_title!r}")
        print(f"OpenAlex year: {oa_year} | type: {oa.get('type')}")
        check("OpenAlex title matches catalog", oa_title == EXPECTED_TITLE)
        check("OpenAlex year matches catalog", oa_year == EXPECTED_YEAR)
    except Exception as exc:
        check(f"OpenAlex fetch ({exc})", False)


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if cand.is_file():
            return cand
    return None


def offline_check():
    print("== Offline exact test (catalog shard + synthetic fixtures) ==")
    shard = find_shard()
    check("catalog shard found", shard is not None)
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("PHYS-21217 present in shard", entry is not None)
    if entry is None:
        return

    check("catalog title matches", entry.get("title") == EXPECTED_TITLE)
    check("status is open", entry.get("status") == "open")
    ver = entry.get("verification") or {}
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    criteria = ver.get("criteria") or ""
    check("criterion requires beating the public baseline",
          "beating the public baseline" in criteria)
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/phys-21217")

    # The criterion can only be applied if a baseline, metric, dataset,
    # seed, tolerance, and task are pinned. None of them are named
    # anywhere in the statement + criteria text.
    text = ((entry.get("statement") or "") + " " + criteria).lower()
    # Note: the criterion's phrase "fixed-seed" mentions a seed but pins
    # no seed value, so only value-pinning spellings count as pins.
    pinning_terms = [
        "baseline named", "metric:", "dataset:", "seed:", "seed =",
        "tolerance", "nucleotide", "sequence length", "yield",
        "rate constant", "concentration", "temperature", "ph ",
        "task:", "input format", "output format",
    ]
    named = [t for t in pinning_terms if t in text]
    check(f"no pinning terms in statement+criteria (found: {named})", not named)
    check("statement is generic boilerplate (no task specifics)",
          "open frontier" in text and "biophysics" in text)

    # --- Labeled SYNTHETIC fixtures (exact arithmetic) -----------------
    # These numbers are invented for this audit. They model one fixed
    # submission judged against two different choices the specification
    # leaves open. They assert nothing about origin-of-life chemistry.

    # Fixture 1: verdict flips on which unnamed "public baseline" is used.
    score = Fraction(3, 5)
    weak_baseline = Fraction(1, 2)
    strong_baseline = Fraction(7, 10)
    passes_weak = score > weak_baseline
    passes_strong = score > strong_baseline
    print(f"SYNTHETIC fixture 1: score 3/5 vs weak baseline 1/2 -> "
          f"{'PASS' if passes_weak else 'FAIL'}; vs strong baseline 7/10 -> "
          f"{'PASS' if passes_strong else 'FAIL'}")
    check("SYNTHETIC fixture 1 flips on baseline choice",
          passes_weak and not passes_strong)

    # Fixture 2: ranking flips on which unnamed metric weighting is used.
    x = (9, 1)
    y = (5, 5)

    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]

    w1, w2 = (9, 1), (1, 9)
    x_beats_y_w1 = weighted(x, w1) > weighted(y, w1)
    x_beats_y_w2 = weighted(x, w2) > weighted(y, w2)
    print(f"SYNTHETIC fixture 2: X(9,1) vs Y(5,5) under W1(9,1): "
          f"{weighted(x, w1)} vs {weighted(y, w1)}; under W2(1,9): "
          f"{weighted(x, w2)} vs {weighted(y, w2)}")
    check("SYNTHETIC fixture 2 flips on metric weighting",
          x_beats_y_w1 and not x_beats_y_w2)

    # Control: a zero submission fails under every reading, so the flip
    # above is a property of the criterion, not of the fixtures.
    zero = Fraction(0)
    check("SYNTHETIC zero control fails both baselines",
          not (zero > weak_baseline) and not (zero > strong_baseline))


def main(argv):
    if "--offline" in argv:
        offline_check()
    else:
        live_check()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
