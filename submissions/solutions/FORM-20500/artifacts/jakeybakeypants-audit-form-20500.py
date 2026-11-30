#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-20500 — Several open problems in operator theory.

This script audits the CATALOG entry, not operator theory itself. The
source (OpenAlex W2403455819, Extracta Mathematicae, 2013) poses
SEVERAL open problems, but the catalog collapses them to one ID with a
boilerplate statement naming zero problems and a singular,
quantifier-free formal-proof criterion, graded by an
exact_numeric_verifier with a pending verifier.

Live mode (default): verifies source identity against OpenAlex
(title match, year 2013; the work has no DOI, so no Crossref check is
attempted — that absence is reported honestly), then runs offline
checks.
Offline mode (--offline): no network; checks the catalog text and
demonstrates with a clearly labeled SYNTHETIC fixture (exact
integers) that "solve 1 of N" passes under an "any" reading and fails
under an "all" reading, i.e. the criterion as written does not decide
the verdict.

All synthetic claims are fixtures invented for this audit. They prove
nothing about operator theory; they prove the acceptance criterion is
ambiguous. Credit: the 2013 source authors posed the problems; this
audit claims no operator-theory result.
"""
from __future__ import annotations
import argparse, json, pathlib, re, sys, urllib.request
from fractions import Fraction

WORK_ID = "W2403455819"
EXPECTED_TITLE = "Several open problems in operator theory"
EXPECTED_YEAR = 2013
USER_AGENT = "UnsolvedScience-Audit/1.0 (Jakeybakeypants; Python urllib; spec-audit FORM-20500)"

def normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())

def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def live_checks() -> bool:
    ok = True
    print("=== LIVE SOURCE CHECKS ===")
    url = f"https://api.openalex.org/works/{WORK_ID}"
    try:
        oa = fetch_json(url)
        title = oa.get("title") or oa.get("display_name") or ""
        year = oa.get("publication_year")
        doi = oa.get("doi")
        print(f"OpenAlex URL: {url}")
        print(f"OpenAlex title: {title!r}")
        print(f"OpenAlex year: {year}")
        print(f"OpenAlex doi: {doi!r} (None expected; no Crossref check attempted)")
        if normalize_title(title) == normalize_title(EXPECTED_TITLE):
            print("PASS: OpenAlex title matches expected title")
        else:
            print("FAIL: OpenAlex title does not match expected title"); ok = False
        if "several" in normalize_title(title):
            print('PASS: OpenAlex title contains "Several" (plural problems)')
        else:
            print('FAIL: OpenAlex title does not contain "Several"'); ok = False
        if year == EXPECTED_YEAR:
            print("PASS: OpenAlex year == 2013")
        else:
            print(f"FAIL: OpenAlex year {year} != 2013"); ok = False
        if doi is None:
            print("PASS: OpenAlex reports no DOI (Crossref check honestly skipped)")
        else:
            print(f"NOTE: OpenAlex now reports DOI {doi!r}; catalog still cites no DOI")
    except Exception as exc:
        print(f"FAIL: OpenAlex fetch failed: {exc!r}"); ok = False
    return ok

def load_catalog_entry() -> dict:
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if isinstance(it, dict) and it.get("id") == "FORM-20500":
            return it
    raise SystemExit("FORM-20500 not found in catalog shard")

def offline_checks() -> bool:
    ok = True
    print("=== OFFLINE CATALOG CHECKS ===")
    e = load_catalog_entry()
    title = e.get("title", "")
    stmt = e.get("statement", "")
    ver = e.get("verification", {})
    crit = ver.get("criteria", "")
    text = (stmt + " " + crit).lower()
    if "several" in title.lower():
        print('PASS: catalog title contains "Several" (plural problems, one ID)')
    else:
        print('FAIL: catalog title lacks "Several"'); ok = False
    if e.get("status") == "open":
        print('PASS: catalog status is "open"')
    else:
        print(f"FAIL: status {e.get('status')!r} != open"); ok = False
    # Statement names no specific problem/operator content.
    terms = ["operator", "spectrum", "spectral", "hilbert", "banach", "c*-algebra",
             "von neumann", "invariant subspace", "theorem", "conjecture", "problem 1", "problem 2"]
    found = [t for t in terms if t in stmt.lower()]
    if not found:
        print(f"PASS: statement names none of {terms} (zero problems named)")
    else:
        print(f"FAIL: statement unexpectedly names {found}"); ok = False
    # Criterion is singular and quantifier-free.
    if "formal proof" in crit.lower():
        print('PASS: criteria mention singular "Formal proof"')
    else:
        print('FAIL: criteria lack "Formal proof"'); ok = False
    quants = [q for q in ["any one", "any of", "each", "all of", "every", "at least one", "for all"] if q in crit.lower()]
    if not quants:
        print("PASS: criteria contain no quantifier (any/each/all/at least one) — 1-vs-all undecided")
    else:
        print(f"FAIL: criteria unexpectedly contain quantifiers {quants}"); ok = False
    # Adapter mismatch + pending verifier.
    if ver.get("adapter") == "exact_numeric_verifier":
        print("PASS: adapter is exact_numeric_verifier (mismatched to Lean/Coq operator-theory proofs)")
    else:
        print(f"FAIL: adapter {ver.get('adapter')!r} != exact_numeric_verifier"); ok = False
    if ver.get("verifier_repo") == "verifiers/pending/form-20500":
        print("PASS: verifier_repo is verifiers/pending/form-20500 (pending)")
    else:
        print(f"FAIL: verifier_repo {ver.get('verifier_repo')!r} unexpected"); ok = False
    # No enumeration of the several problems anywhere in entry text.
    enum_keys = [k for k in ("problems", "sub_problems", "subproblems", "targets", "theorems") if k in e]
    if not enum_keys:
        print("PASS: entry has no enumeration keys (problems/sub_problems/targets/theorems)")
    else:
        print(f"FAIL: entry unexpectedly enumerates via {enum_keys}"); ok = False

    print("=== SYNTHETIC FIXTURE (labeled synthetic; exact integers) ===")
    # N=3 synthetic problems; a submission solving exactly 1.
    N, solved = 3, 1
    frac = Fraction(solved, N)
    passes_any = solved >= 1          # "prove any one" reading
    passes_all = solved == N          # "prove all" reading
    print(f"SYNTHETIC: N={N} problems, solved={solved}, coverage={frac} ({float(frac):.4f})")
    print(f"SYNTHETIC: passes under ANY reading: {passes_any}; passes under ALL reading: {passes_all}")
    if passes_any and not passes_all:
        print("PASS: same submission passes ANY and fails ALL — criterion as written is ambiguous")
    else:
        print("FAIL: synthetic ambiguity demonstration failed"); ok = False
    # Control: solving 0 fails both; solving all passes both.
    if not (0 >= 1) and not (0 == N) and (N >= 1) and (N == N):
        print("PASS: controls behave (0 fails both readings, N passes both)")
    else:
        print("FAIL: control check failed"); ok = False
    return ok

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip network checks")
    args = ap.parse_args()
    ok = offline_checks() if args.offline else (live_checks() and offline_checks())
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
