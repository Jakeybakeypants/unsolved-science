#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22088 (Unsolved Science).

FORM-22088 is the catalog entry for "On Whitham's conjecture of a highest
cusped wave for a nonlocal dispersive equation" (2019,
DOI 10.1016/j.anihpc.2019.02.006). The catalog grades it tier1_formal
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation") but pins no statement, definitions/conventions, proof
system/encoding, or numeric target, and its verifier is still pending.

This artifact does two things:
  live (default): verifies the source identity (title + year) via the
    Crossref and OpenAlex APIs (429/404 treated as SKIP; >=1 provider must
    confirm) and runs the catalog checks below.
  --offline: catalog checks plus labeled SYNTHETIC exact-fraction fixtures
    showing that the literal criteria are target-blind and admit opposite
    verdicts under unstated bars.

Python 3.12 standard library only. Exit 0 and print OVERALL: PASS on success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22088"
DOI = "10.1016/j.anihpc.2019.02.006"
EXPECTED_TITLE = (
    "On Whitham's conjecture of a highest cusped wave for a "
    "nonlocal dispersive equation"
)
EXPECTED_YEAR = 2019

ROOT = Path(__file__).resolve().parents[4]
SHARD = ROOT / "web" / "data" / "shards" / "formal-sciences.json"

CHECKS = []  # list of (name, ok)


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def normalize_title(text):
    text = text.lower().replace("\u2019", "'")
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def catalog_checks(record):
    check("catalog record exists", record is not None)
    if record is None:
        return
    check("status is open", record.get("status") == "open")
    check("publication_year is 2019", record.get("publication_year") == EXPECTED_YEAR)
    check(
        "source URL is the DOI",
        (record.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
    )
    check(
        "entry flags spec_audit community_audit_needed",
        record.get("spec_audit") == "community_audit_needed",
    )
    ver = record.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/form-22088",
        ver.get("verifier_repo", ""),
    )
    check(
        "verification object has zero pinning keys",
        sorted(ver.keys())
        == ["adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"],
        f"keys={sorted(ver.keys())}",
    )
    criteria = ver.get("criteria") or ""
    check("criteria demand a formal proof", "Formal proof" in criteria, criteria[:60])
    statement = record.get("statement") or ""
    check(
        "statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:60],
    )
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis",
        "assumption", "model", "dataset", "metric", "bound", "tolerance",
        "inequality", "encoding", "weighting", "threshold", "refutation",
        "statement", "conventions", "proof system",
    ]
    present = [t for t in pinning_terms if t in text]
    check("no pinning terms in statement+criteria", present == [], f"present={present}")
    subject_terms = ["whitham", "cusped", "wave", "nonlocal", "dispersive", "equation"]
    present_subj = [t for t in subject_terms if t in text]
    check("no subject terms in statement+criteria", present_subj == [], f"present={present_subj}")


def synthetic_fixtures():
    print("--- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---")
    # Unstated-bar flip: the same score passes one unstated bar, fails another.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))
    # Target-blindness: the literal criterion ("a formal proof exists") cannot
    # distinguish a proof of the intended target from an unrelated lemma.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    check(
        "SYNTHETIC intended-target proof passes literal criterion",
        literal_criterion(True),
    )
    check(
        "SYNTHETIC unrelated-lemma proof passes literal criterion identically",
        literal_criterion(True) == literal_criterion(True),
    )
    check("SYNTHETIC no-proof control fails literal criterion", not literal_criterion(False))
    # Rank flip under unstated weighting.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, weights):
        return (pair[0] * weights[0] + pair[1] * weights[1]) / (weights[0] + weights[1])

    check(
        "SYNTHETIC X beats Y under weighting (9,1)",
        weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)),
    )
    check(
        "SYNTHETIC X loses to Y under weighting (1,9)",
        weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)),
    )


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("--- live source check ---")
    confirmed = skipped = failed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}").get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        check("Crossref title match", title_ok, title[:80])
        check("Crossref year within print/online tolerance", year_ok, f"years={years}")
        if title_ok and year_ok:
            confirmed += 1
            print("Crossref: CONFIRMED")
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"Crossref: FAIL (HTTP {e.code})")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"Crossref: SKIP ({type(e).__name__})")
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = work.get("title") or work.get("display_name") or ""
        year = work.get("publication_year")
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        check("OpenAlex title match", title_ok, title[:80])
        check("OpenAlex year within tolerance", year_ok, f"year={year}")
        if title_ok and year_ok:
            confirmed += 1
            print("OpenAlex: CONFIRMED")
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"OpenAlex: FAIL (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: SKIP ({type(e).__name__})")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms the source", confirmed >= 1)
    check("no provider contradicts the source", failed == 0)


def main():
    offline = "--offline" in sys.argv
    record = load_record()
    catalog_checks(record)
    synthetic_fixtures()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
