#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20208.

SOC-20208 ("Conceptual modelling for simulation: Progress and grand
challenges", 2019, DOI 10.1080/17477778.2019.1604466) is graded
tier1_formal demanding a formal proof or exact numeric verification, but
the catalog entry pins no statement, definitions/conventions, proof
system/encoding, or numeric target, and its verifier is pending.

Live mode (default): verifies the source identity (title + year) against
Crossref and OpenAlex. Requires at least one provider to confirm; HTTP
429/404 responses are treated as SKIP (rate limit / unregistered), not
failure.

Offline mode (--offline): checks the catalog record itself (tier,
criteria, pending verifier, absence of pinning terms) and proves with
labeled SYNTHETIC exact-fraction fixtures that the literal criteria
admit opposite verdicts under unstated bars: the same score passes one
plausible bar and fails another, an unrelated-lemma proof passes the
literal criterion identically to an intended-target proof (target-blind),
and submission rankings flip across unstated weightings.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1080/17477778.2019.1604466"
EXPECTED_TITLE = "Conceptual modelling for simulation: Progress and grand challenges"
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20208"
SHARD = Path("web/data/shards/social-sciences.json")

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
SUBJECT_TERMS = ["conceptual", "modelling", "modeling", "simulation"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_title(t):
    return " ".join((t or "").lower().replace("\u2013", "-").split())


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # --- Crossref ---
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = any(
            normalize_title(t) == normalize_title(EXPECTED_TITLE) for t in titles
        )
        years = []
        for key in ("issued", "published", "published-print", "published-online", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("live Crossref title+year", True,
                  f"exact title match, years {years}")
        else:
            failed += 1
            check("live Crossref title+year", False,
                  f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            check("live Crossref title+year", True,
                  f"SKIP (HTTP {e.code}; treated as unregistered/rate-limited)")
        else:
            failed += 1
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc. -> SKIP, never crash
        skipped += 1
        check("live Crossref title+year", True, f"SKIP ({type(e).__name__}: {e})")

    # --- OpenAlex ---
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = fetch_json(url)
        title_ok = normalize_title(data.get("title")) == normalize_title(EXPECTED_TITLE)
        year = data.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check("live OpenAlex title+year", True,
                  f"{data.get('id')} exact title match, year {year}")
        else:
            failed += 1
            check("live OpenAlex title+year", False,
                  f"title={data.get('title')!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            check("live OpenAlex title+year", True,
                  f"SKIP (HTTP {e.code}; treated as unregistered/rate-limited)")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        check("live OpenAlex title+year", True, f"SKIP ({type(e).__name__}: {e})")

    check("live: at least one provider confirms identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: no provider contradicts identity", failed == 0,
          f"failed={failed}")


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD}")


def catalog_checks():
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog: record id/title", rec.get("title") == EXPECTED_TITLE,
          rec.get("title", ""))
    check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal",
          str(ver.get("tier")))
    check("catalog: adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("catalog: criteria demand formal proof / exact numeric verification",
          "Formal proof" in criteria and "exact" in criteria.lower(), criteria)
    check("catalog: verifier still pending",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("catalog: statement is boilerplate (no subject terms)",
          not any(t in statement.lower() for t in SUBJECT_TERMS), statement[:80])
    check("catalog: verification object has no pinning keys",
          set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier",
                              "verifier_repo"},
          f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("catalog: statement+criteria name no pinning terms",
          present == [], f"present={present}")
    check("catalog: entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog: source DOI matches", DOI in src, src)


def synthetic_checks():
    """Labeled SYNTHETIC fixtures: exact fractions only, no real data."""
    # Fixture 1: one exact numeric score, two plausible unstated bars.
    score = Fraction(3, 5)
    lenient = Fraction(1, 2)
    strict = Fraction(7, 10)
    check("SYNTHETIC: score 3/5 passes unstated bar 1/2", score >= lenient,
          f"{score} >= {lenient}")
    check("SYNTHETIC: same score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < strict, f"{score} < {strict}")
    # Controls: extremes agree under both bars.
    check("SYNTHETIC control: 4/5 passes both bars",
          Fraction(4, 5) >= strict and Fraction(4, 5) >= lenient)
    check("SYNTHETIC control: 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)

    # Fixture 2: target-blindness of the literal "formal proof" disjunct.
    # The criteria name no statement, so "a formal proof exists" is the
    # only literal test; a proof of an unrelated true lemma passes it
    # identically to a proof of the intended target.
    def literal_formal_verdict(has_formal_proof):
        return bool(has_formal_proof)  # criteria pin no target statement

    intended = literal_formal_verdict(True)   # proof of the intended target
    unrelated = literal_formal_verdict(True)  # proof of an unrelated lemma
    check("SYNTHETIC: unrelated-lemma proof passes literal criterion "
          "identically to intended-target proof (target-blind)",
          intended == unrelated == True)
    check("SYNTHETIC control: no proof fails literal criterion",
          literal_formal_verdict(False) == False)

    # Fixture 3: rank flip across unstated weightings of two sub-scores.
    # X = (9, 1), Y = (5, 5); weights (9,1) vs (1,9), pass bar 5.
    def weighted(sub, w):
        return (sub[0] * w[0] + sub[1] * w[1]) / (w[0] + w[1])

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    bar = Fraction(5)
    x_w91, y_w91 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x_w19, y_w19 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("SYNTHETIC: under weights (9,1) X passes and outranks Y",
          x_w91 > bar and x_w91 > y_w91, f"X={x_w91} Y={y_w91} bar={bar}")
    check("SYNTHETIC: under weights (1,9) X fails and ranks below Y (rank flip)",
          x_w19 < bar and x_w19 < y_w19, f"X={x_w19} Y={y_w19} bar={bar}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip live provider checks")
    args = ap.parse_args()

    if not args.offline:
        live_checks()
    catalog_checks()
    synthetic_checks()

    total = len(results)
    passed = sum(1 for _, ok, _ in results if ok)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
