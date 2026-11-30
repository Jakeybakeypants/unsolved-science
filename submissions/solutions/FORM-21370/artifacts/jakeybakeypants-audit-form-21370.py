#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21370 (Unsolved Science).

FORM-21370 catalogs "MathDL: mathematical deep learning for D3R Grand
Challenge 4" (2019, DOI 10.1007/s10822-019-00237-5) as tier1_formal with
criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR."

This artifact demonstrates that the catalog ENTRY pins no formalizable
statement, definitions/conventions, proof system/encoding, dataset, metric,
bound, or tolerance, and that the verifier is still pending
(verifiers/pending/form-21370). The audit is about the catalog entry, not
about the source paper: the paper is a genuine machine-learning study of
the D3R Grand Challenge 4 drug-design benchmark.

Modes:
  live (default): verify the DOI's identity (exact title + year) against
    Crossref and OpenAlex. Requires >= 1 provider to CONFIRM; HTTP
    429/404 are treated as SKIP. Also runs the offline catalog checks.
  --offline: catalog checks only, plus labeled SYNTHETIC exact-fraction
    fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-21370"
DOI = "10.1007/s10822-019-00237-5"
EXPECTED_TITLE = "MathDL: mathematical deep learning for D3R Grand Challenge 4"
CATALOG_YEAR = 2019

REPO_ROOT = Path(__file__).resolve().parents[4]
SHARD = REPO_ROOT / "web" / "data" / "shards" / "formal-sciences.json"

# Terms whose presence in statement+criteria would pin down a formal target.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
# Subject terms of the source paper; the boilerplate statement names none.
SUBJECT_TERMS = [
    "mathdl", "deep learning", "d3r", "drug", "affinity", "binding",
    "pose", "grand challenge",
]
# Keys that would pin a verification target if present in the verification
# object (beyond the boilerplate adapter/compute_runs_on/criteria/tier/
# verifier_repo).
PINNING_KEYS = [
    "statement", "theorem", "conjecture", "lemma", "model", "dataset",
    "metric", "bound", "tolerance", "encoding", "proof_system",
    "weighting", "threshold", "target", "expected",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"record {PROBLEM_ID} not found in {SHARD}")


def catalog_checks(record):
    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""
    blob = (statement + " " + criteria).lower()

    check("catalog title matches source paper title",
          record.get("title") == EXPECTED_TITLE,
          f"title={record.get('title')!r}")
    check("catalog year is 2019", record.get("publication_year") == CATALOG_YEAR,
          f"year={record.get('publication_year')}")
    check("catalog source URL is the DOI",
          (record.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
          f"source={(record.get('sources') or [{}])[0].get('url')}")
    check("entry itself flags spec_audit: community_audit_needed",
          record.get("spec_audit") == "community_audit_needed",
          f"spec_audit={record.get('spec_audit')}")
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
          f"tier={ver.get('tier')}")
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier",
          f"adapter={ver.get('adapter')}")
    check("criteria demand a formal proof / zero-approximation verification",
          "Formal proof (Lean 4 / Coq)" in criteria
          and "zero approximation" in criteria,
          f"criteria={criteria!r}")
    check("verifier is still pending (no verifier implemented)",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          f"verifier_repo={ver.get('verifier_repo')}")
    present_keys = [k for k in PINNING_KEYS if k in ver]
    check("verification object has zero pinning keys", present_keys == [],
          f"keys={sorted(ver)} present={present_keys}")
    present_terms = [t for t in PINNING_TERMS if t in blob]
    check("statement+criteria name no pinning term", present_terms == [],
          f"present={present_terms}")
    present_subject = [t for t in SUBJECT_TERMS if t in blob]
    check("statement+criteria name no subject term either", present_subject == [],
          f"present={present_subject}")
    check("statement is boilerplate (no paper-specific content)",
          "Peer-reviewed open frontier" in statement
          and "Ready for anti-loophole formalization" in statement,
          f"statement={statement!r}")


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures.

    These prove that the literal tier1_formal criteria, as written in the
    catalog entry, give opposite verdicts under unstated bars: the entry
    names no bar, so any bar a reviewer invents decides pass/fail.
    """
    print("\n-- SYNTHETIC fixtures (exact fractions, not paper data) --")

    # A score of 3/5 passes an unstated bar of 1/2 but fails 7/10.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2),
          f"3/5 >= 1/2 -> {score >= Fraction(1, 2)}")
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10),
          f"3/5 < 7/10 -> {score < Fraction(7, 10)}")
    # Controls: 4/5 passes both bars; 0 fails both.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion ("a formal proof exists")
    # cannot distinguish a proof of the intended statement from a proof of
    # an unrelated lemma, because the entry pins no statement.
    def literal_criterion(proof_of):
        # proof_of: the statement a submitted proof actually establishes,
        # or None if no proof was submitted. The entry pins no target, so
        # the criterion only tests that some proof exists.
        return proof_of is not None

    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion("intended statement"))
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_criterion("unrelated lemma"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(None))

    # Rank flip under unstated metric weighting: X=(9,1), Y=(5,5).
    x, y = (9, 1), (5, 5)
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]
    check("SYNTHETIC weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flips)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def http_get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def year_verdict(years):
    """CONFIRM if catalog year present or within 1 (print-vs-online)."""
    if not years:
        return None
    if CATALOG_YEAR in years or min(abs(y - CATALOG_YEAR) for y in years) <= 1:
        return True
    return False


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = http_get_json(url)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
            return "SKIP"
        print(f"[SKIP] Crossref HTTP {e.code}")
        return "SKIP"
    except Exception as e:  # network hiccup: SKIP, OpenAlex may confirm
        print(f"[SKIP] Crossref error: {e}")
        return "SKIP"
    titles = msg.get("title") or []
    title_ok = EXPECTED_TITLE in titles
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    yv = year_verdict(years)
    if title_ok and yv:
        print(f"[CONFIRMED] Crossref exact title, years={years}")
        return "CONFIRMED"
    if title_ok and yv is False:
        print(f"[SKIP] Crossref title matches but years={years} far from {CATALOG_YEAR}")
        return "SKIP"
    print(f"[FAIL] Crossref titles={titles} years={years}")
    return "FAIL"


def openalex_check():
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        work = http_get_json(url)
    except urllib.error.HTTPError as e:
        print(f"[SKIP] OpenAlex HTTP {e.code}")
        return "SKIP"
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")
        return "SKIP"
    title_ok = work.get("title") == EXPECTED_TITLE
    year = work.get("publication_year")
    yv = year_verdict([year] if year else [])
    if title_ok and yv:
        print(f"[CONFIRMED] OpenAlex exact title, year={year}, id={work.get('id')}")
        return "CONFIRMED"
    if title_ok and yv is False:
        print(f"[SKIP] OpenAlex title matches but year={year} far from {CATALOG_YEAR}")
        return "SKIP"
    print(f"[FAIL] OpenAlex title={work.get('title')!r} year={year}")
    return "FAIL"


def main():
    offline = "--offline" in sys.argv[1:]
    record = load_record()

    print(f"== Catalog checks for {PROBLEM_ID} ==")
    catalog_checks(record)

    synthetic_fixtures()

    if not offline:
        print("\n== Live source identity checks ==")
        results = [crossref_check(), openalex_check()]
        confirmed = results.count("CONFIRMED")
        skipped = results.count("SKIP")
        failed = results.count("FAIL")
        check("at least one provider confirms the DOI identity",
              confirmed >= 1, f"confirmed={confirmed} skipped={skipped} failed={failed}")
        check("no provider contradicts the DOI identity", failed == 0,
              f"failed={failed}")

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"\nOVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"\nOVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
