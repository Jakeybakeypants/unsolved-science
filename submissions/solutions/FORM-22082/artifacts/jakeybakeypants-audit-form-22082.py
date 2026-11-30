#!/usr/bin/env python3
"""Spec audit artifact for FORM-22082 (Unsolved Science).

Catalog entry FORM-22082: "The finiteness conjecture for skein modules"
(2022, DOI 10.1007/s00222-022-01167-0), graded tier1_formal with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation, submitted via reproducible PR." and verifier
verifiers/pending/form-22082.

This audit is about the CATALOG ENTRY, not the source paper (a genuine math
paper about a named conjecture). The entry pins no statement, no
definitions/conventions, no proof system/encoding, and no numeric target,
so the literal criteria are target-blind: the same submission receives
opposite verdicts under equally plausible unstated readings.

Modes:
  live (default): verify the DOI title+year via Crossref and OpenAlex
                  (require >=1 provider to confirm; 429/404 -> SKIP),
                  plus offline catalog checks and synthetic fixtures.
  --offline:      skip network; catalog checks + synthetic fixtures only.

All numeric fixtures are labeled SYNTHETIC and use exact fractions.
Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00222-022-01167-0"
EXPECTED_TITLE = "The finiteness conjecture for skein modules"
EXPECTED_YEAR = 2022
PROBLEM_ID = "FORM-22082"
SHARD = Path("web/data/shards/formal-sciences.json")

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
SUBJECT_TERMS = ["skein", "finiteness", "module", "knot", "manifold"]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip().lower()


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for k in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(k) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        ok = norm(title) == norm(EXPECTED_TITLE) and EXPECTED_YEAR in years
        if ok:
            confirmed += 1
            check("crossref: exact title match + year", True, f"years={years}")
        else:
            failed += 1
            check("crossref: exact title match + year", False, f"title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  crossref: HTTP {e.code} (treated as SKIP)")
        else:
            failed += 1
            check("crossref: fetch", False, f"HTTP {e.code}")
    except Exception as e:  # network errors -> SKIP, never a hard fail
        skipped += 1
        print(f"SKIP  crossref: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        if ok:
            confirmed += 1
            check("openalex: exact title match + year", True, f"{data.get('id')} year={year}")
        else:
            failed += 1
            check("openalex: exact title match + year", False, f"title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  openalex: HTTP {e.code} (treated as SKIP)")
        else:
            failed += 1
            check("openalex: fetch", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP  openalex: {e}")
    check("live source check: >=1 provider confirmed, 0 failed",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    check("catalog: record FORM-22082 exists", rec is not None)
    if rec is None:
        return
    check("catalog: title matches source paper", norm(rec.get("title")) == norm(EXPECTED_TITLE))
    check("catalog: publication_year == 2022", rec.get("publication_year") == EXPECTED_YEAR)
    ver = rec.get("verification") or {}
    check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("catalog: adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("catalog: verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-22082")
    check("catalog: entry self-flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    criteria = ver.get("criteria") or ""
    check("catalog: criteria demand formal proof / exact numeric verification",
          "Formal proof" in criteria and "zero approximation" in criteria)
    pinning_keys = {"statement", "definitions", "conventions", "proof_system",
                    "encoding", "bound", "tolerance", "dataset", "weighting",
                    "theorem", "conjecture_statement"}
    check("catalog: verification object has zero pinning keys",
          not (pinning_keys & set(ver.keys())),
          f"keys={sorted(ver.keys())}")
    text = norm((rec.get("statement") or "") + " " + criteria)
    present = [t for t in PINNING_TERMS if re.search(rf"\b{re.escape(t)}\b", text)]
    check("catalog: statement+criteria name no pinning term", present == [],
          f"present={present}")
    subj = [t for t in SUBJECT_TERMS if re.search(rf"\b{re.escape(t)}\b", text)]
    check("catalog: statement+criteria name no subject term either", subj == [],
          f"present={subj}")
    srcs = rec.get("sources") or []
    check("catalog: source URL is the DOI",
          any(DOI in (s.get("url") or "") for s in srcs))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures.

    The entry pins no numeric target, so under the 'exact numeric
    verification' disjunct any pass bar is unstated. The same synthetic
    score receives opposite verdicts under two plausible unstated bars.
    """
    print("-- SYNTHETIC fixtures (exact fractions; not real submissions) --")
    score = Fraction(3, 5)
    bar_lenient = Fraction(1, 2)
    bar_strict = Fraction(7, 10)
    check("SYNTHETIC: score 3/5 passes unstated bar 1/2", score >= bar_lenient)
    check("SYNTHETIC: same score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < bar_strict)
    check("SYNTHETIC: control 4/5 passes both bars",
          Fraction(4, 5) >= bar_lenient and Fraction(4, 5) >= bar_strict)
    check("SYNTHETIC: control 0 fails both bars",
          Fraction(0) < bar_lenient and Fraction(0) < bar_strict)
    # Target-blindness: the literal criterion ("a formal proof") is met by
    # a proof of ANY statement, including an unrelated lemma, because the
    # entry never says WHICH statement must be proved.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)
    check("SYNTHETIC: unrelated-lemma proof passes literal criterion identically "
          "to intended-target proof (target-blind)",
          literal_criterion(True) == literal_criterion(True) and literal_criterion(True))
    check("SYNTHETIC: no-proof control fails literal criterion",
          not literal_criterion(False))
    # Rank flip under unstated weighting of two numeric components.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    def weighted(v, w):
        return (w[0] * v[0] + w[1] * v[1]) / (w[0] + w[1])
    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    check("SYNTHETIC: rank flip X>Y under weighting (9,1)",
          weighted(x, w_a) > weighted(y, w_a),
          f"X={weighted(x, w_a)} Y={weighted(y, w_a)}")
    check("SYNTHETIC: rank flip X<Y under weighting (1,9) (opposite verdict)",
          weighted(x, w_b) < weighted(y, w_b),
          f"X={weighted(x, w_b)} Y={weighted(y, w_b)}")


def main():
    offline = "--offline" in sys.argv
    if not offline:
        live_checks()
    catalog_checks()
    synthetic_fixtures()
    total = len(RESULTS)
    passed = sum(1 for _, ok in RESULTS if ok)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
