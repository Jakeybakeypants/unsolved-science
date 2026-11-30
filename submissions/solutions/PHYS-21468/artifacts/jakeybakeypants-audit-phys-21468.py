#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21468 (Unsolved Science).

Checks that the catalog entry for PHYS-21468 is internally undecidable:
it is graded tier1_formal / exact_numeric_verifier (demanding a formal
proof or exact algebraic/numeric verification) while its statement is
boilerplate, its verifier is pending, and neither statement nor criteria
pin any theorem/statement, definitions/conventions, proof system/encoding,
or numeric target. The offline fixtures prove the same submission receives
opposite verdicts under unstated bars, and that the literal criterion is
target-blind.

Modes:
  (default)  live source check (Crossref + OpenAlex) + offline checks
  --offline  offline checks only

Python 3.12 standard library only. Exit 0 and "OVERALL: PASS" on success.
All numeric fixtures are SYNTHETIC (labeled) and use exact fractions.
"""

import json
import sys
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21468"
EXPECTED_TITLE = "Constraints on axion inflation from the weak gravity conjecture"
EXPECTED_YEAR = 2015
DOI = "10.1088/1475-7516/2015/09/020"
SHARD_REL = "web/data/shards/physical-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
SUBJECT_TERMS = ["axion", "inflation", "weak gravity", "gravity"]
PINNING_KEYS = {
    "theorem", "statement", "dataset", "metric", "bound", "tolerance",
    "encoding", "proof_system", "weighting", "threshold", "target",
    "hypothesis", "model",
}

checks = []


def record(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def load_record():
    root = Path(__file__).resolve().parents[4]
    data = json.loads((root / SHARD_REL).read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD_REL}")


def catalog_checks(rec):
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    record("id matches", rec.get("id") == PROBLEM_ID, rec.get("id"))
    record("title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title"))
    record("year matches", rec.get("publication_year") == EXPECTED_YEAR,
           str(rec.get("publication_year")))
    record("tier is tier1_formal", v.get("tier") == "tier1_formal", v.get("tier"))
    record("adapter is exact_numeric_verifier",
           v.get("adapter") == "exact_numeric_verifier", v.get("adapter"))
    record("criteria demand formal proof / exact verification",
           "Formal proof (Lean 4 / Coq)" in criteria
           and "exact algebraic/numeric verification with zero approximation" in criteria,
           criteria)
    record("verifier is pending",
           (v.get("verifier_repo") or "").startswith("verifiers/pending/"),
           v.get("verifier_repo"))
    record("statement is boilerplate",
           statement.startswith("Peer-reviewed open frontier")
           and "Ready for anti-loophole formalization" in statement,
           statement)
    present = [t for t in PINNING_TERMS if t in (statement + " " + criteria).lower()]
    record("no pinning terms in statement+criteria", present == [],
           f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in (statement + " " + criteria).lower()]
    record("no subject terms in statement+criteria", subj == [],
           f"present={subj}")
    extra_keys = sorted(set(v) & PINNING_KEYS)
    record("verification object has zero pinning keys", extra_keys == [],
           f"keys={sorted(v)}")
    record("entry flags spec_audit needed",
           rec.get("spec_audit") == "community_audit_needed", rec.get("spec_audit"))


def fixture_checks():
    # SYNTHETIC fixtures (labeled): exact fractions only.
    # 1. Same score, opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    record("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    record("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    record("SYNTHETIC control 4/5 passes both bars",
           Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    record("SYNTHETIC control 0 fails both bars",
           Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # 2. Target-blind: the literal criterion checks only "a formal proof
    # exists", so an unrelated lemma and the intended target score alike.
    def literal_verdict(proof_of):
        return proof_of is not None  # "Formal proof (Lean 4 / Coq)" literal reading
    record("SYNTHETIC unrelated-lemma proof passes literal criterion",
           literal_verdict("SYNTHETIC unrelated lemma") is True)
    record("SYNTHETIC intended-target proof passes identically (target-blind)",
           literal_verdict("SYNTHETIC intended target") is True)
    record("SYNTHETIC no-proof control fails literal criterion",
           literal_verdict(None) is False)
    # 3. Rank flip under unstated weightings (numeric disjunct).
    x, y = (9, 1), (5, 5)
    def weighted(pair, w):
        return w[0] * pair[0] + w[1] * pair[1]
    record("SYNTHETIC rank flip: X>Y under weighting (9,1)",
           weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
           and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    record("SYNTHETIC rank flip: X<Y under weighting (1,9)",
           weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
           and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def live_checks():
    confirmed = skipped = failed = 0
    enc = urllib.parse.quote(DOI, safe="")
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{enc}")["message"]
        titles = msg.get("title") or []
        years = []
        for k in ("published-print", "published-online", "issued", "created"):
            dp = (msg.get(k) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        if titles and titles[0].strip() == EXPECTED_TITLE and EXPECTED_YEAR in years:
            print(f"CONFIRMED Crossref exact title match, years {years}")
            confirmed += 1
        elif titles and titles[0].strip() == EXPECTED_TITLE and any(abs(y - EXPECTED_YEAR) == 1 for y in years):
            print(f"SKIP Crossref year off-by-one (catalog {EXPECTED_YEAR}, years {years})")
            skipped += 1
        else:
            print(f"FAILED Crossref title/year mismatch: titles={titles} years={years}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"SKIP Crossref HTTP {e.code}")
            skipped += 1
        else:
            print(f"FAILED Crossref HTTP {e.code}")
            failed += 1
    except Exception as e:  # network errors are treated as SKIP
        print(f"SKIP Crossref error: {e}")
        skipped += 1
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/doi:{enc}")
        if (work.get("title") or "").strip() == EXPECTED_TITLE and work.get("publication_year") == EXPECTED_YEAR:
            print(f"CONFIRMED OpenAlex ({work.get('id')}) exact title match, year {work.get('publication_year')}")
            confirmed += 1
        elif (work.get("title") or "").strip() == EXPECTED_TITLE and abs((work.get("publication_year") or 0) - EXPECTED_YEAR) == 1:
            print(f"SKIP OpenAlex year off-by-one (catalog {EXPECTED_YEAR}, got {work.get('publication_year')})")
            skipped += 1
        else:
            print(f"FAILED OpenAlex title/year mismatch: title={work.get('title')!r} year={work.get('publication_year')}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"SKIP OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            print(f"FAILED OpenAlex HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"SKIP OpenAlex error: {e}")
        skipped += 1
    record("live source check: >=1 provider confirms, none fail",
           confirmed >= 1 and failed == 0,
           f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    rec = load_record()
    catalog_checks(rec)
    fixture_checks()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in checks if ok)
    ok_all = passed == len(checks)
    print(f"OVERALL: {'PASS' if ok_all else 'FAIL'} ({passed}/{len(checks)} checks)")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
