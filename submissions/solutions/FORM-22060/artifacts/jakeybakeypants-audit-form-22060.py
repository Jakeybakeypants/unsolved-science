#!/usr/bin/env python3
"""Spec audit artifact for FORM-22060.

FORM-22060 catalog entry ("On the local Birkhoff conjecture for convex
billiards", 2018, DOI 10.4007/annals.2018.188.1.6) is graded tier1_formal:
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation". This artifact checks (a) live that the DOI resolves to
the cited paper via Crossref/OpenAlex, and (b) offline that the catalog
entry itself pins no formalizable target: the statement is boilerplate, the
verifier is pending, the verification object carries zero pinning keys, and
statement+criteria name no theorem/conjecture statement, definitions,
encoding, bound, tolerance, dataset, metric, or weighting. Labeled SYNTHETIC
exact-fraction fixtures then show the literal criteria are target-blind and
give opposite verdicts under unstated bars/weightings.

Note: the source paper is a genuine mathematics paper about a named
conjecture. This audit is about the catalog entry, not the paper: the entry
does not pin which statement (or any definitions/conventions) a submitted
proof must target.

Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.4007/annals.2018.188.1.6"
EXPECTED_TITLE = "On the local Birkhoff conjecture for convex billiards"
EXPECTED_YEAR = 2018
PROBLEM_ID = "FORM-22060"

PINNING_KEYS = {
    "theorem", "conjecture", "statement_text", "target", "definitions",
    "encoding", "proof_system", "bound", "tolerance", "dataset", "metric",
    "weighting", "pass_bar", "seed", "baseline",
}

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "birkhoff", "billiard", "convex", "local",
]


def normalize_title(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).split()


def title_matches(got, expected):
    return normalize_title(got) == normalize_title(expected)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check_crossref():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        data = fetch_json(url)["message"]
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return ("SKIP", f"Crossref HTTP {exc.code}")
        return ("FAIL", f"Crossref HTTP {exc.code}")
    except Exception as exc:  # network error etc.
        return ("SKIP", f"Crossref error: {exc}")
    titles = data.get("title") or [""]
    years = []
    for key in ("issued", "published-print", "published-online", "created"):
        parts = ((data.get(key) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            years.append(parts[0])
    if title_matches(titles[0], EXPECTED_TITLE) and any(
        abs(y - EXPECTED_YEAR) <= 1 for y in years
    ):
        return ("CONFIRMED", f"Crossref title match, years {years}")
    return ("FAIL", f"Crossref title={titles[0]!r} years={years}")


def live_check_openalex():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return ("SKIP", f"OpenAlex HTTP {exc.code}")
        return ("FAIL", f"OpenAlex HTTP {exc.code}")
    except Exception as exc:
        return ("SKIP", f"OpenAlex error: {exc}")
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    work_id = data.get("id", "")
    if title_matches(title, EXPECTED_TITLE) and year is not None and abs(year - EXPECTED_YEAR) <= 1:
        return ("CONFIRMED", f"OpenAlex {work_id} title match, year {year}")
    return ("FAIL", f"OpenAlex title={title!r} year={year}")


def live_mode():
    results = []
    for name, fn in (("Crossref", live_check_crossref), ("OpenAlex", live_check_openalex)):
        status, detail = fn()
        print(f"[live] {name}: {status} ({detail})")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if candidate.exists():
            return candidate
    return None


def offline_mode():
    checks = []

    def check(name, condition, detail=""):
        checks.append((name, bool(condition)))
        print(f"[offline] {'PASS' if condition else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))

    shard = find_shard()
    check("catalog shard located", shard is not None)
    record = None
    if shard is not None:
        data = json.loads(shard.read_text())
        items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
        record = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("FORM-22060 record present", record is not None)
    if record is None:
        print(f"OVERALL: FAIL ({sum(1 for _, ok in checks if ok)}/{len(checks)} checks)")
        return 1

    verification = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = verification.get("criteria") or ""

    check("record title matches expected", record.get("title") == EXPECTED_TITLE)
    check("record year matches expected", record.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier1_formal", verification.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", verification.get("adapter") == "exact_numeric_verifier")
    check(
        "criteria demand formal proof / exact verification",
        "Formal proof" in criteria and "exact algebraic/numeric verification" in criteria,
        criteria,
    )
    check(
        "verifier is pending (not implemented)",
        verification.get("verifier_repo") == "verifiers/pending/form-22060",
        str(verification.get("verifier_repo")),
    )
    pinning_keys = sorted(set(verification) & PINNING_KEYS)
    check("verification object has zero pinning keys", not pinning_keys, f"keys={sorted(verification)}")
    check(
        "statement is boilerplate (no problem content)",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:60] + "...",
    )
    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning term", not found, f"found={found}")
    check(
        "entry itself flags community_audit_needed",
        record.get("spec_audit") == "community_audit_needed",
    )

    # ---- Labeled SYNTHETIC exact-fraction fixtures (not real data) ----
    print("[offline] SYNTHETIC fixtures below use invented scores only to "
          "demonstrate that the literal criteria give opposite verdicts "
          "under unstated bars; they assert nothing about the paper.")

    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # Target-blindness: the literal criterion "a formal proof exists" does
    # not reference any target statement, so a proof of an unrelated lemma
    # satisfies it identically to a proof of the intended target.
    def literal_criterion(proof):
        return proof is not None  # "Formal proof (Lean 4 / Coq)" with no named target

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion("proof of unrelated lemma"))
    check("SYNTHETIC intended-target proof passes literal criterion identically",
          literal_criterion("proof of intended target"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(None))

    # Rank flip under unstated weighting of two numeric components.
    def weighted(pair, weights):
        return Fraction(pair[0] * weights[0] + pair[1] * weights[1], weights[0] + weights[1])

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC rank: X>Y under weighting (9,1) (82/10 > 50/10)",
          weighted(x, (9, 1)) == Fraction(82, 10) and weighted(y, (9, 1)) == Fraction(50, 10)
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip: X<Y under weighting (1,9) (18/10 < 50/10)",
          weighted(x, (1, 9)) == Fraction(18, 10) and weighted(y, (1, 9)) == Fraction(50, 10)
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    passed = sum(1 for _, ok in checks if ok)
    ok = passed == len(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(checks)} checks)")
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description="FORM-22060 spec audit artifact")
    parser.add_argument("--offline", action="store_true", help="run catalog checks + synthetic fixtures")
    args = parser.parse_args()
    return offline_mode() if args.offline else live_mode()


if __name__ == "__main__":
    sys.exit(main())
