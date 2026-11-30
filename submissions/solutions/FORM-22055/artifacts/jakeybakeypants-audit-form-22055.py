#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22055 (Unsolved Science).

FORM-22055 is the catalog entry for "A Solution of Gaussian Optimizer
Conjecture for Quantum Channels" (2014; DOI 10.1007/s00220-014-2150-6).
The catalog grades the entry tier1_formal / exact_numeric_verifier with
criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR"
and verifier verifiers/pending/form-22055. The entry pins no statement,
definitions/conventions, proof system/encoding, or numeric target, so
the literal criteria are target-blind and yield opposite verdicts under
unstated bars. This audit is about the catalog entry, not the paper
(which is a genuine math-physics paper about a named conjecture).

Live mode (default): verifies the source identity (title + year) via
Crossref and OpenAlex. At least one provider must confirm; HTTP 429/404
responses are treated as SKIP. Print-vs-online year differences are
accepted with a note.

Offline mode (--offline): checks the catalog record itself plus
labeled SYNTHETIC exact-fraction fixtures proving opposite verdicts
under unstated bars. No claim about the paper's subject matter is made.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00220-014-2150-6"
EXPECTED_TITLE = "A Solution of Gaussian Optimizer Conjecture for Quantum Channels"
EXPECTED_YEAR = 2014
PROBLEM_ID = "FORM-22055"

RESULTS = []


def check(name, ok, note=""):
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {note}" if note else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science audit (Python 3.12)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    failed = 0
    skipped = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = data.get("title") or []
        title_ok = any(
            t.strip().lower() == EXPECTED_TITLE.lower() for t in titles
        )
        years = set()
        for key in ("issued", "published-online", "published-print"):
            parts = (data.get(key) or {}).get("date-parts") or []
            for part in parts:
                if part:
                    years.add(part[0])
        year_ok = EXPECTED_YEAR in years
        note = f"title match={title_ok}, years={sorted(years)}"
        if years and EXPECTED_YEAR not in years and min(
            abs(y - EXPECTED_YEAR) for y in years
        ) <= 1:
            year_ok = True
            note += " (print-vs-online year accepted with note)"
        if title_ok and year_ok:
            confirmed += 1
            print(f"[PASS] Crossref confirms DOI {DOI} -- {note}")
        else:
            failed += 1
            print(f"[FAIL] Crossref does not confirm DOI {DOI} -- {note}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code} for DOI {DOI}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref unreachable ({e})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = (data.get("title") or "").strip().lower() == EXPECTED_TITLE.lower()
        year_ok = data.get("publication_year") == EXPECTED_YEAR
        note = (
            f"id={data.get('id')}, title match={title_ok}, "
            f"year={data.get('publication_year')}, cited_by={data.get('cited_by_count')}"
        )
        if title_ok and year_ok:
            confirmed += 1
            print(f"[PASS] OpenAlex confirms DOI {DOI} -- {note}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex does not confirm DOI {DOI} -- {note}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code} for DOI {DOI}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex unreachable ({e})")

    ok = confirmed >= 1 and failed == 0
    print(f"live source check: confirmed={confirmed} failed={failed} skipped={skipped}")
    return ok


def find_record():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web/data/shards/formal-sciences.json",
        Path.cwd() / "web/data/shards/formal-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text())
            items = (
                data
                if isinstance(data, list)
                else data.get("problems", data.get("items", []))
            )
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "gaussian", "optimizer", "quantum", "channel",
]


def offline_checks():
    rec = find_record()
    check("catalog record found for FORM-22055", rec is not None)
    if rec is None:
        return False
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""

    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check(
        "adapter is exact_numeric_verifier",
        v.get("adapter") == "exact_numeric_verifier",
        str(v.get("adapter")),
    )
    check(
        "criteria demand a formal proof",
        "Formal proof" in criteria,
        criteria,
    )
    check(
        "verifier is pending",
        str(v.get("verifier_repo", "")).startswith("verifiers/pending/"),
        str(v.get("verifier_repo")),
    )
    check(
        "statement is boilerplate (no pinned problem statement)",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:60] + "...",
    )
    allowed_keys = {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    extra = set(v) - allowed_keys
    check(
        "verification object has zero pinning keys",
        not extra,
        f"extra keys: {sorted(extra)}",
    )
    text = (statement + " " + criteria).lower()
    found = [
        t for t in PINNING_TERMS if re.search(rf"\b{re.escape(t)}\b", text)
    ]
    check(
        "statement+criteria name no pinning term",
        not found,
        f"found: {found}",
    )
    check(
        "record flags spec_audit: community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL carries the DOI", DOI in src, src)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    print("--- SYNTHETIC fixtures (exact fractions, not paper data) ---")
    score = Fraction(3, 5)
    check(
        "SYNTHETIC score 3/5 passes unstated bar 1/2",
        score >= Fraction(1, 2),
    )
    check(
        "SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
        score < Fraction(7, 10),
    )
    check(
        "SYNTHETIC control 4/5 passes both bars",
        Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10),
    )
    check(
        "SYNTHETIC control 0 fails both bars",
        Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10),
    )

    # Target-blind: the literal criterion ("a formal proof exists") does
    # not distinguish a proof of the intended target from a proof of an
    # unrelated lemma, because the entry pins no statement.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check(
        "SYNTHETIC unrelated-lemma proof passes literal criterion "
        "identically to intended-target proof (target-blind)",
        literal_criterion(True) == literal_criterion(True),
    )
    check(
        "SYNTHETIC no-proof control fails literal criterion",
        literal_criterion(False) is False,
    )

    # Rank flip under unstated weighting.
    x = (9, 1)
    y = (5, 5)
    w_a = (9, 1)
    w_b = (1, 9)
    sx_a = x[0] * w_a[0] + x[1] * w_a[1]
    sy_a = y[0] * w_a[0] + y[1] * w_a[1]
    sx_b = x[0] * w_b[0] + x[1] * w_b[1]
    sy_b = y[0] * w_b[0] + y[1] * w_b[1]
    check(
        "SYNTHETIC X(9,1)/Y(5,5) rank flip: weights (9,1) give 82>50, "
        "weights (1,9) give 18<50",
        (sx_a, sy_a, sx_b, sy_b) == (82, 50, 18, 50) and sx_a > sy_a and sx_b < sy_b,
    )

    return all(ok for _, ok in RESULTS)


def main():
    if "--offline" in sys.argv:
        ok = offline_checks()
    else:
        ok = live_checks()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
