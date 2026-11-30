#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21475 (Unsolved Science).

Audits the CATALOG ENTRY for PHYS-21475, not the source paper's physics.
The entry grades "Positivity of Amplitudes, Weak Gravity Conjecture, and
Modified Gravity" (2019, Physical Review Letters) as tier1_formal demanding
a formal proof, but pins no statement/definitions/model/numeric target and
its verifier is still pending.

Modes:
  (default)  Live: verify source identity (title + year) for the DOI via
             Crossref and OpenAlex. HTTP 429/404 are treated as SKIP;
             at least one provider must CONFIRM and none may FAIL.
  --offline  Exact offline test: catalog-record checks plus labeled
             SYNTHETIC exact-fraction fixtures showing opposite verdicts
             under unstated bars, target-blindness, and a rank flip.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; exits nonzero on failure.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1103/physrevlett.123.251103"
EXPECTED_TITLE = "Positivity of Amplitudes, Weak Gravity Conjecture, and Modified Gravity"
EXPECTED_YEAR = 2019
PROBLEM_ID = "PHYS-21475"
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"

CHECKS = []  # (name, ok)


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def normalize_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", t.lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "UnsolvedScience-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = data["message"]
        titles = m.get("title") or [""]
        years = []
        for k in ("published", "published-print", "published-online", "issued"):
            v = m.get(k)
            if v and v.get("date-parts"):
                years.append(v["date-parts"][0][0])
        title_ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED  Crossref exact title match, years={years}")
        else:
            failed += 1
            print(f"FAILED     Crossref title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP       Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED     Crossref HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"SKIP       Crossref error: {e}")

    # OpenAlex
    try:
        status, data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED  OpenAlex ({data.get('id')}) exact title match, year={year}")
        else:
            failed += 1
            print(f"FAILED     OpenAlex title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP       OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED     OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP       OpenAlex error: {e}")

    check("live: >=1 provider confirms DOI identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: 0 providers fail DOI identity", failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def offline_check():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems") or data.get("items") or []
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog: record exists", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog: tier is tier1_formal", v.get("tier") == "tier1_formal")
    check("catalog: adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier")
    check("catalog: verifier is pending",
          v.get("verifier_repo") == "verifiers/pending/phys-21475")
    check("catalog: statement is boilerplate (no problem content)",
          statement.startswith("Peer-reviewed open frontier"))
    check("catalog: entry self-flags spec_audit needed",
          rec.get("spec_audit") == "community_audit_needed")
    pinning_keys = {"statement", "theorem", "conjecture", "model", "dataset",
                    "metric", "bound", "tolerance", "encoding", "proof_system",
                    "target", "weighting", "seed", "baseline", "threshold"}
    check("catalog: verification object has zero pinning keys",
          pinning_keys.isdisjoint(v.keys()), f"keys={sorted(v.keys())}")

    pinning_terms = ["theorem", "conjecture statement", "lemma", "definition",
                     "hypothesis", "assumption", "dataset", "metric", "bound",
                     "tolerance", "inequality", "encoding", "weighting",
                     "threshold", "refutation", "conventions", "proof system"]
    present = [t for t in pinning_terms if t in text]
    check("catalog: statement+criteria name no pinning term",
          present == [], f"present={present}")
    subject_terms = ["positivity", "amplitude", "weak gravity", "swampland",
                     "modified gravity", "graviton", "scattering"]
    present_subj = [t for t in subject_terms if t in text]
    check("catalog: statement+criteria name no subject term either",
          present_subj == [], f"present={present_subj}")
    check("catalog: DOI source matches audited paper",
          (rec.get("sources") or [{}])[0].get("url", "").endswith(DOI))

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("--- SYNTHETIC fixtures (exact fractions, not real data) ---")
    score = Fraction(3, 5)
    check("synthetic: score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("synthetic: same score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: literal criterion accepts ANY formal proof.
    def literal_criterion(has_formal_proof, proof_targets_pinned_statement):
        # The entry pins no statement, so the second argument is uncheckable
        # and cannot affect the verdict under the literal text.
        return has_formal_proof

    check("synthetic: unrelated-lemma proof passes literal criterion identically to intended-target proof",
          literal_criterion(True, False) == literal_criterion(True, True) == True)
    check("synthetic: no-proof control fails literal criterion",
          literal_criterion(False, True) == False)

    # Rank flip under unstated weighting: X(9,1) vs Y(5,5).
    def weighted(pair, w):
        return Fraction(w[0] * pair[0] + w[1] * pair[1], w[0] + w[1])

    x, y = (9, 1), (5, 5)
    check("synthetic: weighting (9,1) ranks X above Y (41/5 > 5)",
          weighted(x, (9, 1)) == Fraction(41, 5) and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("synthetic: weighting (1,9) ranks Y above X (9/5 < 5) — rank flip",
          weighted(x, (1, 9)) == Fraction(9, 5) and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
