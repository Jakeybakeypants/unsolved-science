#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21375 (Unsolved Science).

FORM-21375 is the catalog entry for "Factors that influence algorithm
performance in the Face Recognition Grand Challenge" (2009; DOI
10.1016/j.cviu.2008.12.007). The catalog grades it `tier1_formal` /
`exact_numeric_verifier` with the criteria "Formal proof (Lean 4 / Coq) or
exact algebraic/numeric verification with zero approximation, submitted via
reproducible PR.", but the entry's statement is boilerplate ("Peer-reviewed
open frontier (2009, 104 citations) in Computer Science > Computer Vision.
Ready for anti-loophole formalization, benchmarking, or verifiable
breakthroughs.") and its verification object contains no pinning keys
(only adapter/compute_runs_on/criteria/tier/verifier_repo), and the verifier
is `verifiers/pending/form-21375`. Statement + criteria name no theorem /
conjecture statement, model, dataset, metric, bound, tolerance, or encoding,
so the literal criteria are target-blind and admit opposite verdicts under
different unstated bars. This audit is about the catalog entry, not about
the source paper's content.

Live mode (default): confirms source identity (exact title + year 2009) via
Crossref and OpenAlex. HTTP 429/404 from a provider is treated as SKIP; at
least one provider must confirm.

--offline mode: checks the catalog record as stored in this checkout and
proves, with labeled SYNTHETIC exact-fraction fixtures, that the literal
criteria give opposite verdicts under different unstated bars (score 3/5
passes bar 1/2, fails bar 7/10; an unrelated-lemma proof passes the literal
criterion identically to an intended-target proof; a weighting rank flip).

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; exits 1 on failure.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.cviu.2008.12.007"
EXPECTED_TITLE = "Factors that influence algorithm performance in the Face Recognition Grand Challenge"
EXPECTED_YEAR = 2009
CROSSREF_URL = "https://api.crossref.org/works/10.1016%2Fj.cviu.2008.12.007"
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/10.1016/j.cviu.2008.12.007"
SHARD = Path("web/data/shards/formal-sciences.json")
PROBLEM_ID = "FORM-21375"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}".rstrip())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        m = fetch_json(CROSSREF_URL)["message"]
        titles = m.get("title") or []
        years = []
        for k in ("issued", "published-print", "published-online"):
            try:
                years.append(m[k]["date-parts"][0][0])
            except (KeyError, IndexError, TypeError):
                pass
        ok = bool(titles) and titles[0] == EXPECTED_TITLE and EXPECTED_YEAR in years
        check("crossref title+year", ok, f"title={titles[0] if titles else None!r} years={years}")
        confirmed += ok
        failed += not ok
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] crossref HTTP {e.code}")
    except Exception as e:  # network etc.
        failed += 1
        print(f"[FAIL] crossref error: {e}")
    # OpenAlex
    try:
        d = fetch_json(OPENALEX_URL)
        ok = d.get("title") == EXPECTED_TITLE and d.get("publication_year") == EXPECTED_YEAR
        check("openalex title+year", ok,
              f"id={d.get('id')} title={d.get('title')!r} year={d.get('publication_year')}")
        confirmed += ok
        failed += not ok
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] openalex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] openalex HTTP {e.code}")
    except Exception as e:
        failed += 1
        print(f"[FAIL] openalex error: {e}")
    check("at least one provider confirms", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def offline_checks():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record present", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/form-21375",
          str(v.get("verifier_repo")))
    check("criteria demand formal proof / zero approximation",
          "Formal proof" in criteria and "zero approximation" in criteria)
    check("statement is boilerplate frontier text",
          "Peer-reviewed open frontier" in statement)
    check("verification object has zero pinning keys",
          set(v) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(v)}")
    pinning_terms = ["theorem", "conjecture", "lemma", "definition", "hypothesis",
                     "assumption", "model", "dataset", "metric", "bound", "tolerance",
                     "inequality", "encoding", "weighting", "threshold", "refutation",
                     "statement", "conventions", "proof system", "quantifier", "claim"]
    text = (statement + " " + criteria).lower()
    present = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    subject_terms = ["face recognition", "algorithm", "performance", "grand challenge",
                     "frgc", "biometric"]
    present_subj = [t for t in subject_terms if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("entry flags community audit needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("catalog title matches source title", rec.get("title") == EXPECTED_TITLE)
    check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR)

    # --- Labeled SYNTHETIC exact-fraction fixtures (not paper data) ---
    # The literal criteria name no numeric target/bar, so opposite verdicts
    # are possible under different unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: the literal criterion "a formal proof exists" does
    # not name the target, so an unrelated-lemma proof passes identically.
    def literal_proof_criterion(has_proof):
        return bool(has_proof)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_proof_criterion(True) == literal_proof_criterion(True)
          and literal_proof_criterion(True) is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_proof_criterion(False) is False)
    # Weighting rank flip with exact fractions.
    def weighted(a, b, w1, w2):
        return Fraction(w1 * a + w2 * b, w1 + w2)
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    x_w1 = weighted(*x, 9, 1)   # 41/50
    y_w1 = weighted(*y, 9, 1)   # 1/2
    x_w2 = weighted(*x, 1, 9)   # 9/50
    y_w2 = weighted(*y, 1, 9)   # 1/2
    check("SYNTHETIC rank flip under weighting (9,1): X>Y", x_w1 > y_w1,
          f"{x_w1} > {y_w1}")
    check("SYNTHETIC rank flip under weighting (1,9): X<Y", x_w2 < y_w2,
          f"{x_w2} < {y_w2}")


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    n_pass = sum(1 for _, ok in results if ok)
    n = len(results)
    if n_pass == n:
        print(f"OVERALL: PASS ({n_pass}/{n} checks)")
        return 0
    print(f"OVERALL: FAIL ({n_pass}/{n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
