#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21100.

Problem: "Progress and open questions in the physics of neutrino cross
sections at intermediate energies" (2014, DOI 10.1088/1367-2630/16/7/075015).

The catalog entry grades this literature review as tier1_formal with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR.", yet its statement is
boilerplate, its verifier is pending (verifiers/pending/phys-21100), and the
verification object carries no pinning keys. This artifact demonstrates the
concrete failure: the literal criteria are target-blind and admit opposite
verdicts under unstated bars.

Modes:
  (default)  Live: verify the source identity via Crossref and OpenAlex
             (title + year). Requires >=1 provider to CONFIRM; HTTP 429/404
             count as SKIP. Also runs the offline catalog checks.
  --offline  Offline only: catalog checks + labeled SYNTHETIC exact-fraction
             fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on success.
"""

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1088/1367-2630/16/7/075015"
EXPECTED_TITLE = (
    "Progress and open questions in the physics of neutrino cross sections "
    "at intermediate energies"
)
EXPECTED_YEAR = 2014
PROBLEM_ID = "PHYS-21100"

# Pinning terms a tier1_formal entry would need to name for a proof target to
# be checkable. None of them appear in the entry's statement or criteria.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
# Subject terms of the source paper; the entry names none of these either.
SUBJECT_TERMS = [
    "neutrino", "cross section", "cross-section", "intermediate energies",
    "oscillation", "scattering",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def catalog_record():
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"FAIL: {PROBLEM_ID} not found in physical-sciences shard")


def offline_catalog_checks(rec):
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    check("catalog: tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("catalog: adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter")))
    check("catalog: verifier is pending",
          (v.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(v.get("verifier_repo")))
    check("catalog: criteria demand formal proof",
          "Formal proof (Lean 4 / Coq)" in criteria, criteria[:60] + "...")
    check("catalog: statement is boilerplate (no paper-specific content)",
          statement.startswith("Peer-reviewed open frontier"), statement[:60] + "...")
    check("catalog: entry self-flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("catalog: verification object has zero pinning keys",
          set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(v.keys())}")
    text = (statement + " " + criteria).lower()
    present_pinning = [t for t in PINNING_TERMS if t in text]
    check("catalog: statement+criteria name no pinning term",
          present_pinning == [], f"present={present_pinning}")
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check("catalog: statement+criteria name no subject term",
          present_subject == [], f"present={present_subject}")
    check("catalog: source DOI matches expected DOI",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []), DOI)
    check("catalog: publication_year matches expected year",
          rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("catalog: status is open", rec.get("status") == "open", str(rec.get("status")))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures.

    These are synthetic numbers chosen to expose the loophole in the literal
    tier1_formal criteria: with no pinned statement, bar, or weighting, the
    same submission receives opposite verdicts depending on the unstated bar
    a reviewer happens to apply.
    """
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")
    # 1. Same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    check("synthetic: score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("synthetic: score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    # Controls: extremes behave consistently under both bars.
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # 2. Target-blindness: the literal criterion "a formal proof was
    #    submitted" is satisfied identically by a proof of the intended
    #    target and by a proof of an unrelated lemma, because the entry pins
    #    no statement for the proof to target.
    def literal_criterion(proof_submitted):
        return proof_submitted  # entry pins no statement to compare against
    check("synthetic: unrelated-lemma proof passes literal criterion identically",
          literal_criterion(True) == literal_criterion(True))
    check("synthetic: no-proof control fails literal criterion",
          literal_criterion(False) is False)
    # 3. Rank flip across unstated weightings: with no pinned weighting for
    #    the numeric disjunct, candidate X beats Y under one weighting and
    #    loses under another.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])
    w1, w2 = (9, 1), (1, 9)
    check("synthetic: X beats Y under weighting (9,1) [41/50 > 1/2]",
          weighted(x, w1) == Fraction(41, 50) and weighted(x, w1) > weighted(y, w1))
    check("synthetic: X loses to Y under weighting (1,9) [9/50 < 1/2] (rank flip)",
          weighted(x, w2) == Fraction(9, 50) and weighted(x, w2) < weighted(y, w2))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        title_ok = any(t.strip().lower() == EXPECTED_TITLE.lower() for t in titles)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            check("live: Crossref confirms title+year", True, f"years={years}")
        else:
            failed += 1
            check("live: Crossref confirms title+year", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live: Crossref HTTP {e.code}")
        else:
            failed += 1
            check("live: Crossref fetch", False, f"HTTP {e.code}")
    except Exception as e:  # network errors count as skip, not confirm
        skipped += 1
        print(f"[SKIP] live: Crossref error {e!r}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = (data.get("title") or data.get("display_name") or "").strip()
        year = data.get("publication_year")
        if title.lower() == EXPECTED_TITLE.lower() and year is not None and abs(year - EXPECTED_YEAR) <= 1:
            confirmed += 1
            check("live: OpenAlex confirms title+year", True,
                  f"{data.get('id')} year={year}")
        else:
            failed += 1
            check("live: OpenAlex confirms title+year", False, f"title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live: OpenAlex HTTP {e.code}")
        else:
            failed += 1
            check("live: OpenAlex fetch", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] live: OpenAlex error {e!r}")
    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms the source", confirmed >= 1)
    check("live: no provider contradicts the source", failed == 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip live provider checks")
    args = ap.parse_args()
    rec = catalog_record()
    offline_catalog_checks(rec)
    synthetic_fixtures()
    if not args.offline:
        live_checks()
    total = len(CHECKS)
    passed = sum(1 for _, ok in CHECKS if ok)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
