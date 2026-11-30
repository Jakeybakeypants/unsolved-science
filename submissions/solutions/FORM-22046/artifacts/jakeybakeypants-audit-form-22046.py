#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22046 (Unsolved Science).

FORM-22046 is graded tier1_formal / exact_numeric_verifier with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation", but the catalog entry pins no formalizable target:
no statement, definitions, conventions, proof system/encoding, or numeric
bound/tolerance/dataset, and its verifier is pending.

This artifact demonstrates that concrete failure in two modes:

  live (default): verify the source identity (DOI 10.1112/plms/pdq050,
    title + year) against Crossref and OpenAlex. Requires >= 1 provider
    to confirm; HTTP 429/404 are treated as SKIP, never as confirmation.

  --offline: catalog checks read from the shard itself, plus labeled
    SYNTHETIC exact-fraction fixtures proving that the literal criteria
    admit opposite verdicts under unstated bars/weightings and are
    target-blind (a proof of an unrelated lemma passes the literal text
    exactly like a proof of the intended target).

All fixtures are SYNTHETIC and labeled as such. No claim is made about
the subject matter of the source paper; the source paper is a genuine
mathematics paper about a named conjecture, and this audit concerns
only the catalog entry, which does not pin which statement a proof
must target.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22046"
DOI = "10.1112/plms/pdq050"
EXPECTED_TITLE = "Generalized tensor idempotents and the telescope conjecture"
EXPECTED_YEAR = 2011
SHARD_REL = "web/data/shards/formal-sciences.json"
USER_AGENT = "Muse-SpecAudit/1.0 (Unsolved Science FORM-22046 spec audit)"


def find_shard() -> Path:
    """Locate the formal-sciences shard from cwd or from this file."""
    candidates = [
        Path.cwd() / SHARD_REL,
        Path(__file__).resolve().parents[4] / SHARD_REL,
    ]
    for cand in candidates:
        if cand.exists():
            return cand
    raise FileNotFoundError(f"could not locate {SHARD_REL}")


def load_record() -> dict:
    data = json.loads(find_shard().read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    raise KeyError(f"{PROBLEM_ID} not found in shard")


def normalize_title(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def year_matches(got_year, expected_year: int) -> bool:
    """Exact year, or print-vs-online off-by-one tolerated with a note."""
    if got_year is None:
        return False
    try:
        return abs(int(got_year) - expected_year) <= 1
    except (TypeError, ValueError):
        return False


def check_crossref() -> str:
    """Return CONFIRMED / FAILED / SKIPPED for the Crossref lookup."""
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        payload = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"  Crossref: SKIP (HTTP {exc.code})")
            return "SKIPPED"
        print(f"  Crossref: SKIP (HTTP {exc.code})")
        return "SKIPPED"
    except Exception as exc:  # network errors are skips, not confirmations
        print(f"  Crossref: SKIP ({exc})")
        return "SKIPPED"
    msg = payload.get("message", {})
    titles = msg.get("title") or []
    got_title = titles[0] if titles else ""
    issued = msg.get("issued") or msg.get("published") or {}
    parts = issued.get("date-parts") or [[None]]
    got_year = parts[0][0] if parts and parts[0] else None
    title_ok = normalize_title(got_title) == normalize_title(EXPECTED_TITLE)
    year_ok = year_matches(got_year, EXPECTED_YEAR)
    print(f"  Crossref title={got_title!r} year={got_year} title_ok={title_ok} year_ok={year_ok}")
    return "CONFIRMED" if (title_ok and year_ok) else "FAILED"


def check_openalex() -> str:
    """Return CONFIRMED / FAILED / SKIPPED for the OpenAlex lookup."""
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        payload = fetch_json(url)
    except urllib.error.HTTPError as exc:
        print(f"  OpenAlex: SKIP (HTTP {exc.code})")
        return "SKIPPED"
    except Exception as exc:
        print(f"  OpenAlex: SKIP ({exc})")
        return "SKIPPED"
    got_title = payload.get("display_name") or payload.get("title") or ""
    got_year = payload.get("publication_year")
    work_id = payload.get("id")
    title_ok = normalize_title(got_title) == normalize_title(EXPECTED_TITLE)
    year_ok = year_matches(got_year, EXPECTED_YEAR)
    print(f"  OpenAlex title={got_title!r} year={got_year} id={work_id} title_ok={title_ok} year_ok={year_ok}")
    return "CONFIRMED" if (title_ok and year_ok) else "FAILED"


def run_live() -> bool:
    print(f"Live source check for {PROBLEM_ID} (DOI {DOI})")
    print(f"  Expected: title={EXPECTED_TITLE!r} year={EXPECTED_YEAR}")
    results = [check_crossref(), check_openalex()]
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAILED")
    skipped = results.count("SKIPPED")
    ok = confirmed >= 1 and failed == 0
    print(f"  confirmed={confirmed} failed={failed} skipped={skipped}")
    return ok


def run_offline() -> bool:
    print(f"Offline catalog checks for {PROBLEM_ID}")
    record = load_record()
    verification = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = verification.get("criteria") or ""
    combined = f"{statement} {criteria}"

    checks = []

    def check(name: str, condition: bool) -> None:
        checks.append(condition)
        print(f"  [{'PASS' if condition else 'FAIL'}] {name}")

    check("problem id is FORM-22046", record.get("id") == PROBLEM_ID)
    check("title matches expected", record.get("title") == EXPECTED_TITLE)
    check("publication year is 2011", record.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier1_formal", verification.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", verification.get("adapter") == "exact_numeric_verifier")
    check(
        "verifier is pending (verifiers/pending/form-22046)",
        verification.get("verifier_repo") == "verifiers/pending/form-22046",
    )
    check(
        "criteria demand a formal proof or exact verification with zero approximation",
        "Formal proof (Lean 4 / Coq)" in criteria and "zero approximation" in criteria,
    )
    check(
        "statement is boilerplate (no pinned target text)",
        "Peer-reviewed open frontier" in statement
        and "Ready for anti-loophole formalization" in statement,
    )

    pinning_keys = {
        "metric", "dataset", "threshold", "tolerance", "bound", "baseline",
        "target", "statement_ref", "encoding", "proof_system", "weighting",
        "pass_bar", "split", "scoring_rule",
    }
    check(
        "verification object carries zero pinning keys",
        pinning_keys.isdisjoint(verification.keys()),
    )

    # Word-boundary scan of statement+criteria for pinning terms. The word
    # "conjecture" appears in the title but is NOT carried into the
    # statement or criteria, and neither are the subject terms of the paper.
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis",
        "assumption", "dataset", "metric", "bound", "tolerance",
        "inequality", "encoding", "weighting", "threshold", "refutation",
        "telescope", "idempotent", "tensor",
    ]
    found = [
        term for term in pinning_terms
        if re.search(rf"\b{re.escape(term)}\b", combined, flags=re.IGNORECASE)
    ]
    check(
        f"statement+criteria name no pinning term (found: {found})",
        not found,
    )

    print("Offline SYNTHETIC fixtures (exact fractions; labeled synthetic)")
    # Fixture 1: opposite verdicts under two unstated pass bars.
    score = Fraction(3, 5)
    bar_lenient = Fraction(1, 2)
    bar_strict = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score > bar_lenient)
    check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)", score < bar_strict)
    # Controls: extremes behave the same under both bars.
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) > bar_strict > bar_lenient)
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < bar_lenient < bar_strict)

    # Fixture 2: target-blindness of the literal criterion. The criteria
    # require "a formal proof (Lean 4 / Coq)" but pin no target statement,
    # so a proof of any unrelated lemma satisfies the literal text exactly
    # like a proof of the intended target.
    def literal_criterion(has_formal_proof: bool) -> bool:
        return has_formal_proof

    intended_target_proof = literal_criterion(True)
    unrelated_lemma_proof = literal_criterion(True)
    no_proof = literal_criterion(False)
    check(
        "SYNTHETIC intended-target proof passes literal criterion",
        intended_target_proof,
    )
    check(
        "SYNTHETIC unrelated-lemma proof passes literal criterion identically (target-blind)",
        unrelated_lemma_proof == intended_target_proof,
    )
    check("SYNTHETIC no-proof control fails literal criterion", not no_proof)

    # Fixture 3: rank flip under two unstated weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    x_a = x[0] * w_a[0] + x[1] * w_a[1]
    y_a = y[0] * w_a[0] + y[1] * w_a[1]
    x_b = x[0] * w_b[0] + x[1] * w_b[1]
    y_b = y[0] * w_b[0] + y[1] * w_b[1]
    check(
        f"SYNTHETIC weighting A ranks X>Y ({x_a} > {y_a}, i.e. 82 > 50 in tenths)",
        x_a == Fraction(41, 5) and y_a == Fraction(5) and x_a > y_a,
    )
    check(
        f"SYNTHETIC weighting B ranks X<Y ({x_b} < {y_b}, i.e. 18 < 50 in tenths; rank flip)",
        x_b == Fraction(9, 5) and y_b == Fraction(5) and x_b < y_b,
    )

    return all(checks)


def main(argv) -> int:
    offline = "--offline" in argv
    ok = run_offline() if offline else run_live()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
