#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22015.

FORM-22015 ("Improved bounds for Erdős' Matching Conjecture", 2013,
DOI 10.1016/j.jcta.2013.01.008) is graded tier1_formal with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation", yet the catalog entry names no conjecture statement,
no bound, and no definitions, and its verifier is pending. This artifact:

  * live mode (default): verifies the source identity (title + year) via
    Crossref and OpenAlex. At least one provider must confirm; HTTP
    429/404 from a provider is treated as SKIP, not failure.
  * --offline mode: checks the catalog record itself (tier, adapter,
    pending verifier, boilerplate statement, zero pinning keys, no
    pinning terms in statement+criteria) and then runs labeled SYNTHETIC
    exact-fraction fixtures showing that, with no pinned target or bar,
    the same submission receives opposite verdicts.

Synthetic fixtures are illustrative only; they make no claim about
Erdős' Matching Conjecture or the 2013 paper. Python 3.12 stdlib only.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.jcta.2013.01.008"
EXPECTED_YEAR = 2013
TITLE_TOKENS = ("matching", "erd")  # Erdős, robust to diacritic rendering
PROBLEM_ID = "FORM-22015"
SHARD_REL = Path("web/data/shards/formal-sciences.json")

results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published", "published-print", "published-online", "issued"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok = all(t in title.lower() for t in TITLE_TOKENS) and year == EXPECTED_YEAR
        if check("Crossref title+year", ok, f"title={title!r} year={year}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            check("Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        print(f"[SKIP] Crossref unavailable: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = all(t in title.lower() for t in TITLE_TOKENS) and year == EXPECTED_YEAR
        if check("OpenAlex title+year", ok, f"title={title!r} year={year}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            check("OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] OpenAlex unavailable: {e}")
    check(">=1 provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / SHARD_REL
        if cand.exists():
            return cand
    return None


def offline():
    shard = find_shard()
    if shard is None:
        check("catalog shard located", False, str(SHARD_REL))
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        check("FORM-22015 record present", False)
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22015",
          str(ver.get("verifier_repo")))
    check("criteria demand formal proof / zero approximation",
          "Formal proof (Lean 4 / Coq)" in criteria and "zero approximation" in criteria)
    check("statement is boilerplate (no problem content)",
          statement.startswith("Peer-reviewed open frontier"), statement[:60] + "...")
    pinning_keys = set(ver.keys()) - {"tier", "adapter", "verifier_repo", "criteria",
                                      "compute_runs_on"}
    check("verification object has zero pinning keys", pinning_keys == set(),
          f"extra={sorted(pinning_keys)}")
    pinning_terms = ["matching", "conjecture", "theorem", "lemma", "hypergraph",
                     "vertex", "bound", "tolerance", "inequality", "definition",
                     "hypothesis", "assumption", "encoding", "refutation",
                     "dataset", "metric", "formal statement", "proof target"]
    text = (statement + " " + criteria).lower()
    found = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", found == [], f"found={found}")

    # ---- SYNTHETIC fixtures (illustrative; no claim about the conjecture) ----
    print("-- SYNTHETIC fixtures (exact fractions; labeled synthetic) --")
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: literal criterion is "a formal proof exists".
    intended_proof = True       # proof of the intended target
    unrelated_proof = True      # proof of an unrelated lemma
    no_proof = False            # control: nothing submitted
    check("SYNTHETIC intended-target proof passes literal criterion", intended_proof)
    check("SYNTHETIC unrelated-lemma proof also passes (target-blind)", unrelated_proof)
    check("SYNTHETIC no-proof control fails", not no_proof)
    # Rank flip under unstated weightings: X(9,1) vs Y(5,5).
    x1 = 9 * Fraction(9, 10) + 1 * Fraction(1, 10)   # 41/5 = 8.2
    y1 = 5 * Fraction(9, 10) + 5 * Fraction(1, 10)   # 5
    x2 = 9 * Fraction(1, 10) + 1 * Fraction(9, 10)   # 9/5 = 1.8
    y2 = 5 * Fraction(1, 10) + 5 * Fraction(9, 10)   # 5
    check("SYNTHETIC rank flip: X>Y under weighting (9/10,1/10)", x1 > y1,
          f"{x1} > {y1}")
    check("SYNTHETIC rank flip: X<Y under weighting (1/10,9/10)", x2 < y2,
          f"{x2} < {y2}")


def main():
    if "--offline" in sys.argv[1:]:
        offline()
    else:
        live()
    ok = all(r[1] for r in results) and len(results) > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
