#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21082 (Unsolved Science).

Target paper: Culot, Nassimbeni, Orzes & Sartor, "Behind the definition of
Industry 4.0: Analysis and open questions", International Journal of
Production Economics, 2020, DOI 10.1016/j.ijpe.2020.107617.

Catalog entry PHYS-21082 grades this definitional/review paper as
tier2_simulation / docker_benchmark with criteria "Reproducible simulation
or fixed-seed benchmark container objectively beating the public baseline"
and verifier verifiers/pending/phys-21082. The entry names no baseline,
metric, dataset, seed value, task, tolerance, or I/O format.

Modes:
  live (default): verify the paper's identity against Crossref and OpenAlex
      (title + year). HTTP 429 from a provider is treated as SKIP; at least
      one provider must confirm.
  --offline: exact, deterministic checks of the catalog entry plus labeled
      SYNTHETIC fixtures proving the criterion yields opposite verdicts
      depending on the (unnamed) baseline and metric weighting.

Standard library only. No claim about Industry 4.0 itself is made; the
synthetic fixtures are arithmetic demonstrations about the criterion text.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.ijpe.2020.107617"
EXPECTED_TITLE = "Behind the definition of Industry 4.0: Analysis and open questions"
EXPECTED_YEAR = 2020
PROBLEM_ID = "PHYS-21082"
UA = "unsolved-science-spec-audit/1.0 (mailto:audit@example.org)"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def live_check():
    ok = True
    confirmed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = cr.get("title") or []
        year = ((cr.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        title_ok = bool(titles) and norm(titles[0]) == norm(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        print(f"Crossref: title_match={title_ok} year={year} year_match={year_ok}")
        if title_ok and year_ok:
            confirmed += 1
        else:
            ok = False
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("Crossref: HTTP 429 -> SKIP")
        else:
            print(f"Crossref: HTTP {e.code} -> SKIP")
    except Exception as e:  # network failure: skip provider, do not crash
        print(f"Crossref: error {e!r} -> SKIP")
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title_ok = norm(oa.get("title")) == norm(EXPECTED_TITLE)
        year_ok = oa.get("publication_year") == EXPECTED_YEAR
        print(f"OpenAlex: id={oa.get('id')} title_match={title_ok} "
              f"year={oa.get('publication_year')} year_match={year_ok}")
        if title_ok and year_ok:
            confirmed += 1
        else:
            ok = False
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("OpenAlex: HTTP 429 -> SKIP")
        else:
            print(f"OpenAlex: HTTP {e.code} -> SKIP")
    except Exception as e:
        print(f"OpenAlex: error {e!r} -> SKIP")
    if confirmed < 1:
        print("Live identity check: no provider confirmed the DOI identity.")
        ok = False
    print(f"Live identity check: {'PASS' if ok else 'FAIL'} "
          f"({confirmed} provider(s) confirmed)")
    return ok


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if cand.exists():
            return cand
    return None


def catalog_entry():
    shard = find_shard()
    if shard is None:
        raise FileNotFoundError("physical-sciences.json shard not found above artifact")
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise KeyError(f"{PROBLEM_ID} not in shard")


def offline_check():
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    entry = catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog title matches paper", entry.get("title") == EXPECTED_TITLE)
    check("catalog year matches paper", entry.get("publication_year") == EXPECTED_YEAR)
    check("catalog status open", entry.get("status") == "open")
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    check("verifier is pending placeholder",
          ver.get("verifier_repo") == "verifiers/pending/phys-21082")
    check("criteria demand beating 'the public baseline'",
          "beating the public baseline" in criteria)
    check("criteria mention fixed-seed", "fixed-seed" in criteria)

    # Boilerplate statement: template text with no problem-specific content.
    check("statement is boilerplate template",
          statement.startswith("Peer-reviewed open frontier (2020,"))
    check("statement names no benchmark content",
          not any(t in statement.lower() for t in
                  ["baseline", "metric", "dataset", "seed", "task", "container"]))

    # Verification object carries no pinning keys beyond tier/adapter/etc.
    pinning_keys = {"baseline", "baseline_score", "metric", "dataset",
                    "seed", "task", "tolerance", "input_format",
                    "output_format", "threshold", "environment"}
    check("verification object has zero pinning keys",
          not (pinning_keys & set(ver.keys())))

    # Statement + criteria name no pinning terms that would fix the verdict.
    text = (statement + " " + criteria).lower()
    pinning_terms = ["accuracy", "throughput", "latency", "f1", "rmse",
                     "dataset", "seed value", "tolerance", "input format",
                     "output format", "threshold", "score of"]
    found = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(f"statement+criteria name zero pinning terms (found: {found})", not found)

    # --- SYNTHETIC fixtures (exact arithmetic; labeled synthetic) ---
    # Fixture 1: verdict flips with the choice of the unnamed baseline.
    method = Fraction(3, 5)
    weak_baseline = Fraction(1, 2)
    strong_baseline = Fraction(7, 10)
    control = Fraction(4, 5)
    check("SYNTHETIC fixture 1: method 3/5 beats weak baseline 1/2",
          method > weak_baseline)
    check("SYNTHETIC fixture 1: method 3/5 loses to strong baseline 7/10",
          method < strong_baseline)
    check("SYNTHETIC fixture 1: opposite verdicts under same criterion text",
          (method > weak_baseline) != (method > strong_baseline))
    check("SYNTHETIC fixture 1: control 4/5 beats both baselines",
          control > weak_baseline and control > strong_baseline)

    # Fixture 2: verdict flips with the choice of the unnamed metric weighting.
    x = (9, 1)
    y = (5, 5)
    w_a = (9, 1)
    w_b = (1, 9)
    score = lambda v, w: Fraction(v[0] * w[0] + v[1] * w[1])
    check("SYNTHETIC fixture 2: weighting (9,1) ranks X above Y (82 > 50)",
          score(x, w_a) == 82 and score(y, w_a) == 50 and score(x, w_a) > score(y, w_a))
    check("SYNTHETIC fixture 2: weighting (1,9) ranks X below Y (18 < 50)",
          score(x, w_b) == 18 and score(y, w_b) == 50 and score(x, w_b) < score(y, w_b))

    # Fixture 3: zero control beats no positive baseline.
    zero = Fraction(0)
    check("SYNTHETIC fixture 3: zero score beats neither baseline",
          not (zero > weak_baseline) and not (zero > strong_baseline))

    ok = all(c for _, c in results)
    print(f"Offline exact test: {'PASS' if ok else 'FAIL'} "
          f"({sum(c for _, c in results)}/{len(results)} checks)")
    return ok


def main(argv):
    if "--offline" in argv:
        ok = offline_check()
    else:
        ok = live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
