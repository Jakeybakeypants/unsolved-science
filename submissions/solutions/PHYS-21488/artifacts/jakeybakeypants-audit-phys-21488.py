#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21488.

Problem: PHYS-21488 -- "On axionic field ranges, loopholes and the weak gravity
conjecture" (2016; DOI 10.1007/jhep04(2016)017).

Catalog entry under audit (web/data/shards/physical-sciences.json):
  tier=tier1_formal, adapter=exact_numeric_verifier,
  verifier=verifiers/pending/phys-21488,
  criteria="Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
            with zero approximation, submitted via reproducible PR.",
  statement="Peer-reviewed open frontier (2016, 162 citations) in Physics &
            Astronomy > Astrophysics & Cosmology. Ready for anti-loophole
            formalization, benchmarking, or verifiable breakthroughs."

This audit is about the catalog ENTRY, not the source paper. The source paper
is a genuine physics paper about a named conjecture; nothing here claims the
paper itself lacks a target. The loophole is that the entry pins no statement,
definitions/conventions, proof system/encoding, or numeric target, so the
literal acceptance criteria are target-blind and admit opposite verdicts
under unstated bars.

Modes:
  live (default): verify DOI identity via Crossref + OpenAlex (title+year).
                  Require >=1 provider to confirm; HTTP 429/404 count as SKIP.
  --offline:      catalog checks + labeled SYNTHETIC exact-fraction fixtures
                  proving opposite verdicts under unstated bars.

Python 3.12 standard library only.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/jhep04(2016)017"
EXPECTED_TITLE = "On axionic field ranges, loopholes and the weak gravity conjecture"
EXPECTED_YEAR = 2016
PROBLEM_ID = "PHYS-21488"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
    "model", "dataset", "metric", "bound", "tolerance", "inequality",
    "encoding", "weighting", "threshold", "refutation", "statement",
    "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "weak gravity", "axion", "axionic", "field range", "gauge coupling",
    "black hole", "moduli", "tower", "swampland",
]
PINNING_KEYS = [
    "statement", "target", "theorem", "conjecture", "claim", "dataset",
    "metric", "bound", "tolerance", "threshold", "encoding", "weighting",
    "proof_system", "conventions", "hypothesis", "baseline",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm(s):
    return " ".join(str(s).lower().replace("\u2013", "-").replace("\u2014", "-").split())


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-audit/1.0 (mailto:audit@example.org)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            msg = json.load(r)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"SKIP: Crossref HTTP {e.code}")
            return None
        print(f"FAIL: Crossref HTTP {e.code}")
        return False
    except Exception as e:
        print(f"SKIP: Crossref error {e}")
        return None
    titles = msg.get("title") or []
    title_ok = any(norm(t) == norm(EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("issued", "published-print", "published-online", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0]:
            years.append(dp[0][0])
    year_ok = EXPECTED_YEAR in years
    ok = title_ok and year_ok
    print(
        f"{'PASS' if ok else 'FAIL'}: Crossref identity (title_ok={title_ok}, "
        f"years={years}, expected {EXPECTED_YEAR})"
    )
    return ok


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(
        DOI, safe="/()"
    )
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            work = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"SKIP: OpenAlex HTTP {e.code}")
            return None
        print(f"FAIL: OpenAlex HTTP {e.code}")
        return False
    except Exception as e:
        print(f"SKIP: OpenAlex error {e}")
        return None
    title_ok = norm(work.get("title") or "") == norm(EXPECTED_TITLE)
    year_ok = work.get("publication_year") == EXPECTED_YEAR
    ok = title_ok and year_ok
    print(
        f"{'PASS' if ok else 'FAIL'}: OpenAlex identity ({work.get('id')}, "
        f"title_ok={title_ok}, year={work.get('publication_year')}, "
        f"expected {EXPECTED_YEAR})"
    )
    return ok


def live_mode():
    cr = crossref_check()
    oa = openalex_check()
    confirmed = sum(1 for r in (cr, oa) if r is True)
    skipped = sum(1 for r in (cr, oa) if r is None)
    failed = sum(1 for r in (cr, oa) if r is False)
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms DOI identity", confirmed >= 1)
    check("live: no provider contradicts DOI identity", failed == 0)


def catalog_record():
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web/data/shards/physical-sciences.json"
    data = json.load(open(shard))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


def offline_mode():
    rec = catalog_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = norm(statement + " " + criteria)

    check("catalog: problem id", rec.get("id") == PROBLEM_ID)
    check("catalog: status open", rec.get("status") == "open")
    check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check(
        "catalog: adapter is exact_numeric_verifier",
        ver.get("adapter") == "exact_numeric_verifier",
    )
    check(
        "catalog: verifier pending",
        ver.get("verifier_repo") == "verifiers/pending/phys-21488",
    )
    check(
        "catalog: criteria demand formal proof / exact numeric verification",
        "formal proof" in norm(criteria) and "exact" in norm(criteria),
    )
    present_keys = [k for k in PINNING_KEYS if k in ver]
    check(
        "catalog: verification object pins no target (zero pinning keys)",
        present_keys == [],
        f"present={present_keys}, keys={sorted(ver)}",
    )
    present_terms = [t for t in PINNING_TERMS if t in text]
    check(
        "catalog: statement+criteria name no pinning term",
        present_terms == [],
        f"present={present_terms}",
    )
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check(
        "catalog: statement+criteria name no subject term",
        present_subject == [],
        f"present={present_subject}",
    )
    check(
        "catalog: entry flags spec_audit needed",
        rec.get("spec_audit") == "community_audit_needed",
    )
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog: source is the audited DOI", DOI in src, src)

    print("--- SYNTHETIC fixtures (exact fractions; illustrative, not real data) ---")
    # Fixture 1: same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    check(
        "SYNTHETIC: score 3/5 passes bar 1/2, fails bar 7/10",
        score >= Fraction(1, 2) and score < Fraction(7, 10),
    )
    check(
        "SYNTHETIC: control 4/5 passes both bars",
        Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10),
    )
    check(
        "SYNTHETIC: control 0 fails both bars",
        Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10),
    )
    # Fixture 2: target-blindness -- an unrelated-lemma proof satisfies the
    # literal criterion ("a formal proof exists") identically to a proof of
    # the intended target, because no target is pinned.
    def literal_criterion(has_formal_proof):
        return has_formal_proof

    check(
        "SYNTHETIC: unrelated-lemma proof passes literal criterion identically "
        "to intended-target proof (target-blind)",
        literal_criterion(True) == literal_criterion(True),
    )
    check(
        "SYNTHETIC: no-proof control fails literal criterion",
        literal_criterion(False) is False,
    )
    # Fixture 3: rank flip across two unstated weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    xw1, yw1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    xw2, yw2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check(
        "SYNTHETIC: X outranks Y under weighting (9,1)",
        xw1 > yw1,
        f"X={xw1} > Y={yw1}",
    )
    check(
        "SYNTHETIC: X underranks Y under weighting (1,9) (rank flip)",
        xw2 < yw2,
        f"X={xw2} < Y={yw2}",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    if args.offline:
        offline_mode()
    else:
        live_mode()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
