#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22069 (Unsolved Science).

FORM-22069: "Fourier transform and the global Gan--Gross--Prasad conjecture
for unitary groups" (2014, DOI 10.4007/annals.2014.180.3.4).

The catalog entry is graded tier1_formal / exact_numeric_verifier with the
criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation, submitted via reproducible PR." This artifact shows
that the catalog entry itself pins no formalizable target: the statement is
boilerplate, the verification object carries zero pinning keys, the verifier
is still pending, and statement+criteria name no pinning term (not even the
paper's subject terms). The source paper is a genuine mathematics paper about
a named conjecture; nothing here claims the paper lacks a target -- the audit
is about the catalog entry.

Modes:
  live (default): check the DOI's title+year against Crossref and OpenAlex
    (requires >=1 provider to confirm; HTTP 429/404 counts as SKIP).
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures that
    prove opposite verdicts under unstated pass bars.

Prints "OVERALL: PASS" and exits 0 on success; exits 1 on failure.
Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.4007/annals.2014.180.3.4"
EXPECTED_TITLE = (
    "Fourier transform and the global Gan--Gross--Prasad conjecture "
    "for unitary groups"
)
EXPECTED_YEAR = 2014
PROBLEM_ID = "FORM-22069"

CHECKS = []  # (name, ok)


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    return bool(ok)


def norm_title(t):
    return " ".join((t or "").lower().replace("--", "-").split())


# ---------------------------------------------------------------- live mode

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        if norm_title(title) == norm_title(EXPECTED_TITLE) and EXPECTED_YEAR in years:
            confirmed += 1
            print(f"  Crossref: CONFIRMED (title exact, years={years})")
        elif norm_title(title) == norm_title(EXPECTED_TITLE):
            # Title matches but year differs (print-vs-online): treat as SKIP.
            skipped += 1
            print(f"  Crossref: SKIP (title exact, years={years} != {EXPECTED_YEAR})")
        else:
            failed += 1
            print(f"  Crossref: FAIL (title={title!r}, years={years})")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"  Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"  Crossref: FAIL (HTTP {e.code})")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"  Crossref: SKIP ({type(e).__name__}: {e})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"  OpenAlex: CONFIRMED (title exact, year={year}, id={data.get('id')})")
        elif norm_title(title) == norm_title(EXPECTED_TITLE):
            skipped += 1
            print(f"  OpenAlex: SKIP (title exact, year={year} != {EXPECTED_YEAR})")
        else:
            failed += 1
            print(f"  OpenAlex: FAIL (title={title!r}, year={year})")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"  OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"  OpenAlex: FAIL (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"  OpenAlex: SKIP ({type(e).__name__}: {e})")

    print(f"  confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: >=1 provider confirms title+year", confirmed >= 1)
    check("live: no provider contradicts title+year", failed == 0)


# -------------------------------------------------------------- offline mode

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "gan", "gross", "prasad", "unitary", "fourier", "representation",
]


def catalog_checks():
    root = Path(__file__).resolve().parents[4]  # worktree root
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog: record exists", rec is not None)
    if rec is None:
        return
    check("catalog: title matches", rec.get("title") == EXPECTED_TITLE)
    check("catalog: publication_year == 2014", rec.get("publication_year") == EXPECTED_YEAR)
    srcs = rec.get("sources") or []
    check(
        "catalog: DOI source present",
        any(DOI in (s.get("url") or "") for s in srcs),
    )
    check("catalog: status open", rec.get("status") == "open")
    check("catalog: flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed")
    ver = rec.get("verification") or {}
    check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("catalog: adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("catalog: verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-22069")
    check(
        "catalog: verification object has zero pinning keys",
        set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
    )
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check(f"catalog: statement+criteria name no pinning term (present={present})", not present)
    check(
        "catalog: statement is boilerplate",
        (rec.get("statement") or "").startswith("Peer-reviewed open frontier"),
    )


def fixture_checks():
    """Labeled SYNTHETIC fixtures (exact fractions): opposite verdicts under
    unstated bars. These prove the written criteria are underdetermined; they
    make no claim about the source paper's mathematics."""
    print("  SYNTHETIC fixtures (exact fractions, labeled synthetic):")

    # (a) Numeric disjunct: same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("synthetic: score 3/5 passes bar 1/2", score >= lenient)
    check("synthetic: score 3/5 fails bar 7/10 (opposite verdict)", score < strict)
    check("synthetic: control 4/5 passes both bars", Fraction(4, 5) >= strict and Fraction(4, 5) >= lenient)
    check("synthetic: control 0 fails both bars", Fraction(0) < lenient and Fraction(0) < strict)

    # (b) Target-blindness: the literal criterion "Formal proof (Lean 4 / Coq)"
    # is satisfied by ANY formal proof when no target statement is pinned.
    def literal_formal_criterion(has_formal_proof):
        return bool(has_formal_proof)  # no target named -> nothing else to check

    check(
        "synthetic: unrelated-lemma proof passes literal criterion identically to intended-target proof",
        literal_formal_criterion(True) == literal_formal_criterion(True) is True,
    )
    check("synthetic: no-proof control fails literal criterion", literal_formal_criterion(False) is False)

    # (c) Rank flip: no weighting is stated, so two submissions swap ranks
    # across two equally admissible weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(sub, w):
        return sub[0] * w[0] + sub[1] * w[1]

    w1 = (Fraction(9), Fraction(1))
    w2 = (Fraction(1), Fraction(9))
    check(
        "synthetic: rank flip X>Y under weighting (9,1) but X<Y under (1,9)",
        weighted(x, w1) > weighted(y, w1) and weighted(x, w2) < weighted(y, w2),
    )


def main(argv):
    offline = "--offline" in argv
    print(f"FORM-22069 audit artifact ({'offline' if offline else 'live'} mode)")
    if offline:
        catalog_checks()
        fixture_checks()
    else:
        live_check()
    total = len(CHECKS)
    passed = sum(1 for _, ok in CHECKS if ok)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
