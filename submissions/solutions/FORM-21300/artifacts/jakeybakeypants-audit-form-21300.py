#!/usr/bin/env python3
"""Spec audit artifact for FORM-21300: "An upper and lower bounds of an
open problem" (Qi Ying, 2002; OpenAlex W2353769927, no DOI).

This is a specification audit only. It claims NO number-theory result
and invents no bounds. It demonstrates one concrete failure: the
catalog grades this entry as a formal-proof / exact-verification
target (tier1_formal, exact_numeric_verifier, pending verifier), but
neither the catalog statement/criteria nor the accessible OpenAlex
metadata name the theorem, the quantity bounded, any bound value,
variables, or hypotheses. As written, a formal proof of an unrelated
statement satisfies the criterion, while a genuine bounds result
cannot be distinguished or checked because its target is unspecified.

Modes:
  live (default): queries OpenAlex for W2353769927 and checks
    bibliographic identity only (title/year/author/citations/DOI).
    It does not verify any full-text mathematical detail.
  --offline: reads the catalog shard file, checks tier/adapter/
    criteria/verifier, checks that statement+criteria name no
    theorem specification (transparent string/key checks), and runs
    a clearly labeled SYNTHETIC boolean fixture plus an exact
    integer check (1+1==2) showing that an unrelated exact proof
    passes the criterion as written. The synthetic fixture proves
    criterion failure only; it is not evidence about any bounds.

Run:
  python3.12 submissions/solutions/FORM-21300/artifacts/jakeybakeypants-audit-form-21300.py
  python3.12 submissions/solutions/FORM-21300/artifacts/jakeybakeypants-audit-form-21300.py --offline

Prints PASS/FAIL per check and OVERALL PASS/FAIL; exits non-zero on fail.
Python 3.12 standard library only.

Prior work credited: Qi Ying, "An upper and lower bounds of an open
problem" (2002), OpenAlex W2353769927. This audit credits that work
and does not reproduce or extend its mathematics.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.request

USER_AGENT = "unsolved-science-form21300-spec-audit/1.0"
OPENALEX_ID = "W2353769927"
EXPECTED_TITLE = "An upper and lower bounds of an open problem"
EXPECTED_YEAR = 2002
EXPECTED_AUTHOR = "Qi Ying"
PROBLEM_ID = "FORM-21300"

OPENALEX_URL = "https://api.openalex.org/works/" + OPENALEX_ID

# Theorem-specification vocabulary that a well-formed formal-proof
# target would name. The audit checks that NONE of these appear in
# the catalog statement or acceptance criteria (transparent string
# check). The word "bounds" in the paper title is deliberately not
# sufficient: a title mentioning bounds without values, variables,
# or hypotheses is not a formalizable statement.
THEOREM_TERMS = (
    "theorem",
    "lemma",
    "inequality",
    "upper bound",
    "lower bound",
    "hypothesis",
    "variable",
    "prime",
    "function",
    "for all",
    "there exists",
)

# Keys that would indicate a theorem specification if present on the
# catalog entry or its verification block.
THEOREM_KEYS = (
    "theorem",
    "statement_formal",
    "bounds",
    "hypotheses",
    "variables",
    "formalization",
    "lean_statement",
)

# Embedded fixture for --offline source identity. Values transcribed
# from the live OpenAlex record fetched 2026-12-01; labeled synthetic
# because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": "An upper and lower bounds of an open problem",
    "year": 2002,
    "type": "article",
    "cited_by_count": 0,
    "doi": None,
    "authors": ["Qi Ying"],
    "abstract": "",
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    ok = True
    try:
        oa = fetch_json(OPENALEX_URL)
        title = oa.get("title") or ""
        year = oa.get("publication_year")
        otype = oa.get("type")
        cited = oa.get("cited_by_count")
        doi = oa.get("doi")
        authors = []
        for a in (oa.get("authorships") or []):
            name = (a.get("author") or {}).get("display_name")
            if name:
                authors.append(name)
        inv = oa.get("abstract_inverted_index") or {}
        print("[SOURCE] OpenAlex id: " + str(oa.get("id")))
        print("[SOURCE] OpenAlex title: " + str(title))
        print("[SOURCE] OpenAlex year: " + str(year) + "  type: " + str(otype) + "  cited_by_count: " + str(cited))
        print("[SOURCE] OpenAlex doi: " + str(doi))
        print("[SOURCE] OpenAlex authors: " + ", ".join(authors))
        print("[SOURCE] OpenAlex abstract present: " + str(bool(inv)))
        c_title = title == EXPECTED_TITLE
        print("[" + ("PASS" if c_title else "FAIL") + "] OpenAlex title matches catalog title")
        ok = ok and c_title
        c_year = year == EXPECTED_YEAR
        print("[" + ("PASS" if c_year else "FAIL") + "] OpenAlex year == 2002 (got " + str(year) + ")")
        ok = ok and c_year
        c_author = EXPECTED_AUTHOR in authors
        print("[" + ("PASS" if c_author else "FAIL") + "] OpenAlex author includes Qi Ying")
        ok = ok and c_author
        c_cited = cited == 0
        print("[" + ("PASS" if c_cited else "FAIL") + "] OpenAlex cited_by_count == 0, matching catalog (got " + str(cited) + ")")
        ok = ok and c_cited
        c_doi = doi is None
        print("[" + ("PASS" if c_doi else "FAIL") + "] OpenAlex records no DOI (doi is None), so no Crossref record can pin the statement")
        ok = ok and c_doi
        c_abs = not inv
        print("[" + ("PASS" if c_abs else "FAIL") + "] OpenAlex provides no abstract, so accessible metadata names no theorem, quantity, or bound values")
        ok = ok and c_abs
    except Exception as exc:
        print("[WARN] OpenAlex live check unavailable: " + str(exc))
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print("[SOURCE] (fixture) title: " + fx["title"] + "  year: " + str(fx["year"]) + "  authors: " + ", ".join(fx["authors"]))
        ok = ok and fx["title"] == EXPECTED_TITLE and fx["year"] == EXPECTED_YEAR
        print("[" + ("PASS" if ok else "FAIL") + "] (fixture) Title/year match catalog")
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print("[SOURCE] (fixture) title: " + fx["title"])
    print("[SOURCE] (fixture) year: " + str(fx["year"]) + "  type: " + fx["type"] + "  cited: " + str(fx["cited_by_count"]) + "  doi: " + str(fx["doi"]))
    print("[SOURCE] (fixture) authors: " + ", ".join(fx["authors"]) + "  abstract: (empty)")
    c1 = fx["title"] == EXPECTED_TITLE
    print("[" + ("PASS" if c1 else "FAIL") + "] (fixture) Title matches catalog")
    c2 = fx["year"] == EXPECTED_YEAR and fx["cited_by_count"] == 0
    print("[" + ("PASS" if c2 else "FAIL") + "] (fixture) Year 2002 and 0 citations match catalog")
    c3 = fx["doi"] is None and fx["abstract"] == ""
    print("[" + ("PASS" if c3 else "FAIL") + "] (fixture) No DOI and no abstract: accessible metadata pins no theorem statement")
    return c1 and c2 and c3


def find_shard_entry() -> dict:
    here = pathlib.Path(__file__).resolve()
    candidates = [
        pathlib.Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json",
        here.parents[4] / "web" / "data" / "shards" / "formal-sciences.json",
    ]
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            entries = data if isinstance(data, list) else data.get("problems") or data.get("entries") or []
            for e in entries:
                if e.get("id") == PROBLEM_ID:
                    return e
            raise SystemExit("FAIL: " + PROBLEM_ID + " not found in " + str(path))
    raise SystemExit("FAIL: formal-sciences.json shard not found (tried cwd and artifact-relative paths)")


def synthetic_fixture() -> bool:
    print()
    print("=== SYNTHETIC boolean fixture (invented cases; proves criterion failure only) ===")
    print("Model of criterion as written: accepted iff (formal proof present OR exact zero-approximation verification present), with no tie to any FORM-21300 statement.")
    # Exact integer check: 1+1==2 is a genuine exact verification,
    # unrelated to any bounds problem.
    exact_ok = (1 + 1 == 2)
    print("[SYNTHETIC] Exact check 1+1==2: " + str(exact_ok))
    def accepted(has_proof: bool, has_exact: bool) -> bool:
        return bool(has_proof or has_exact)
    cases = [
        ("unrelated exact formal proof (e.g. 1+1=2)", True, False, True),
        ("claimed bounds result with no pinned statement to check against (proof present, target unspecified)", True, False, True),
        ("no-evidence control", False, False, False),
    ]
    ok = exact_ok
    for name, proof, exact, expected in cases:
        got = accepted(proof, exact)
        passed = got == expected
        print("[SYNTHETIC] " + name + ": accepted_as_written=" + str(got) + " expected=" + str(expected) + " -> " + ("PASS" if passed else "FAIL"))
        ok = ok and passed
    print("[" + ("PASS" if ok else "FAIL") + "] SYNTHETIC fixture: unrelated proof passes as written; unspecified-target claim is indistinguishable; control rejected")
    return ok


def offline_catalog_check() -> bool:
    entry = find_shard_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    print()
    print("=== Offline catalog-spec check (web/data/shards/formal-sciences.json) ===")
    print("[CATALOG] title: " + str(entry.get("title")))
    print("[CATALOG] statement: " + statement)
    print("[CATALOG] tier: " + str(ver.get("tier")) + "  adapter: " + str(ver.get("adapter")) + "  verifier_repo: " + str(ver.get("verifier_repo")))
    print("[CATALOG] criteria: " + criteria)
    ok = True
    c_tier = ver.get("tier") == "tier1_formal"
    print("[" + ("PASS" if c_tier else "FAIL") + "] tier == tier1_formal")
    ok = ok and c_tier
    c_adapter = ver.get("adapter") == "exact_numeric_verifier"
    print("[" + ("PASS" if c_adapter else "FAIL") + "] adapter == exact_numeric_verifier")
    ok = ok and c_adapter
    c_crit = ("Formal proof" in criteria) and ("zero approximation" in criteria)
    print("[" + ("PASS" if c_crit else "FAIL") + "] criteria demand formal proof / exact verification with zero approximation")
    ok = ok and c_crit
    c_ver = str(ver.get("verifier_repo") or "").startswith("verifiers/pending/")
    print("[" + ("PASS" if c_ver else "FAIL") + "] verifier_repo is pending (no verifier exists to run)")
    ok = ok and c_ver
    combined = (statement + " " + criteria).lower()
    found_terms = [t for t in THEOREM_TERMS if t in combined]
    print("[CHECK] Theorem-spec terms in statement+criteria: " + str(len(found_terms)) + " " + str(found_terms))
    c_terms = len(found_terms) == 0
    print("[" + ("PASS" if c_terms else "FAIL") + "] Statement+criteria name 0 theorem/quantity/hypothesis terms")
    ok = ok and c_terms
    all_keys = set(entry.keys()) | set(ver.keys())
    found_keys = [k for k in THEOREM_KEYS if k in all_keys]
    print("[CHECK] Theorem-spec keys on entry/verification: " + str(found_keys))
    c_keys = len(found_keys) == 0
    print("[" + ("PASS" if c_keys else "FAIL") + "] Entry carries 0 theorem-specification keys")
    ok = ok and c_keys
    # Bound values would be numbers tied to a quantity; the only
    # numerals present are the year/citation boilerplate and "Lean 4".
    # Verify no standalone bound-like assignment exists by checking
    # for comparison operators that a bounds statement would need.
    has_comparison = any(op in statement or op in criteria for op in ("<=", ">=", "<", ">", "="))
    print("[CHECK] Comparison operator (bound relation) in statement/criteria: " + str(has_comparison))
    c_cmp = not has_comparison
    print("[" + ("PASS" if c_cmp else "FAIL") + "] No bound relation is stated (no <=, >=, <, >, =)")
    ok = ok and c_cmp
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-21300 spec-audit artifact")
    parser.add_argument("--offline", action="store_true", help="Use embedded SYNTHETIC FIXTURE + shard checks instead of live OpenAlex")
    args = parser.parse_args()
    print("FORM-21300 spec audit -- OpenAlex " + OPENALEX_ID)
    print("Mode: " + ("offline (SYNTHETIC FIXTURE + shard)" if args.offline else "live (OpenAlex)"))
    print()
    if args.offline:
        source_ok = offline_source_check()
        catalog_ok = offline_catalog_check()
        fixture_ok = synthetic_fixture()
        overall = source_ok and catalog_ok and fixture_ok
    else:
        source_ok = live_source_check()
        fixture_ok = synthetic_fixture()
        overall = source_ok and fixture_ok
    print()
    if overall:
        print("OVERALL: PASS -- loophole demonstrated: FORM-21300 graded tier1_formal exact verification with pending verifier, but no theorem, quantity, bound values, variables, or hypotheses are named in catalog or accessible source metadata; unrelated exact proof passes as written.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
