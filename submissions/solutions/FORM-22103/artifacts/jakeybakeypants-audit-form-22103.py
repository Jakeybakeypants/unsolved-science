#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22103 (Unsolved Science).

Problem: FORM-22103 - "A global view of dynamics and a conjecture on the
denseness of finitude of attractors" (2018, DOI 10.24033/ast.478).

Catalog entry under audit: tier1_formal / exact_numeric_verifier with the
criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR." and
verifier verifiers/pending/form-22103. The audit concerns ONLY the catalog
entry: it pins no statement, definitions/conventions, proof system/encoding,
or numeric target, so the literal criteria are target-blind and yield
opposite verdicts under unstated bars. No claim is made that the source
paper itself lacks a target (it is a genuine mathematics paper about a
named conjecture).

Modes:
  (default)  Live source check: confirm DOI title + year via Crossref and
             OpenAlex. HTTP 429/404 count as SKIP; at least one provider
             must confirm. Print-vs-online year off-by-one is tolerated
             with a note.
  --offline  Offline exact test: catalog-record checks plus labeled
             SYNTHETIC exact-fraction fixtures proving opposite verdicts
             under unstated bars.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import argparse
import json
import sys
import unicodedata
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22103"
DOI = "10.24033/ast.478"
EXPECTED_YEAR = 2018
EXPECTED_TITLE = (
    "A global view of dynamics and a conjecture on the denseness of "
    "finitude of attractors"
)
SHARD_REL = "web/data/shards/formal-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "dynamics", "attractor", "finitude", "denseness",
]
ALLOWED_VERIFICATION_KEYS = {
    "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = "".join(ch if ch.isalnum() else " " for ch in s.lower())
    return " ".join(s.split())


def fetch_json(url):
    """Return (status, payload). status in {ok, skip, error}."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "skip", f"HTTP {e.code}"
        return "error", f"HTTP {e.code}"
    except Exception as e:  # network failure etc.
        return "error", f"{type(e).__name__}: {e}"


def crossref_years(msg):
    years = []
    for key in ("issued", "published-print", "published-online", "published", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        for part in dp:
            if part and isinstance(part[0], int):
                years.append(part[0])
    return years


def live_check():
    confirmed = skipped = failed = 0

    status, payload = fetch_json(
        "https://api.crossref.org/works/10.24033%2Fast.478"
    )
    if status == "skip":
        skipped += 1
        print(f"[SKIP] Crossref: {payload}")
    elif status == "error":
        failed += 1
        print(f"[FAIL] Crossref: {payload}")
    else:
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        years = crossref_years(msg)
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            note = "" if EXPECTED_YEAR in years else " (print/online off-by-one tolerated)"
            print(f"[PASS] Crossref CONFIRMED title={titles[0]!r} years={years}{note}")
        else:
            failed += 1
            print(f"[FAIL] Crossref title_ok={title_ok} years={years}")

    status, payload = fetch_json(
        "https://api.openalex.org/works/https://doi.org/10.24033/ast.478"
    )
    if status == "skip":
        skipped += 1
        print(f"[SKIP] OpenAlex: {payload}")
    elif status == "error":
        failed += 1
        print(f"[FAIL] OpenAlex: {payload}")
    else:
        title = payload.get("display_name") or payload.get("title") or ""
        year = payload.get("publication_year")
        wid = payload.get("id", "")
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            note = "" if year == EXPECTED_YEAR else " (off-by-one tolerated)"
            print(f"[PASS] OpenAlex CONFIRMED ({wid}) title={title!r} year={year}{note}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex title_ok={title_ok} year={year}")

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms DOI identity", confirmed >= 1)
    check("live: no provider contradicts DOI identity", failed == 0)


def find_shard():
    candidates = [Path.cwd() / SHARD_REL]
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidates.append(parent / SHARD_REL)
    for c in candidates:
        if c.is_file():
            return c
    return None


def offline_check():
    shard = find_shard()
    if shard is None:
        check("offline: catalog shard located", False, SHARD_REL)
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("offline: FORM-22103 record present", rec is not None)
    if rec is None:
        return

    check("offline: status open", rec.get("status") == "open")
    check("offline: publication_year 2018", rec.get("publication_year") == EXPECTED_YEAR)
    check(
        "offline: title matches source paper",
        normalize_title(rec.get("title", "")) == normalize_title(EXPECTED_TITLE),
    )
    check(
        "offline: entry self-flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
    )

    ver = rec.get("verification") or {}
    check("offline: tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check(
        "offline: adapter is exact_numeric_verifier",
        ver.get("adapter") == "exact_numeric_verifier",
    )
    check(
        "offline: verifier still pending",
        ver.get("verifier_repo") == "verifiers/pending/form-22103",
    )
    check(
        "offline: verification object has zero pinning keys",
        set(ver.keys()) <= ALLOWED_VERIFICATION_KEYS,
        f"keys={sorted(ver.keys())}",
    )

    text = f"{rec.get('statement', '')} {ver.get('criteria', '')}".lower()
    present_pinning = [t for t in PINNING_TERMS if t in text]
    check(
        "offline: statement+criteria name no pinning term",
        present_pinning == [],
        f"present={present_pinning}",
    )
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check(
        "offline: statement+criteria name no subject term",
        present_subject == [],
        f"present={present_subject}",
    )

    # --- Labeled SYNTHETIC exact-fraction fixtures (not paper data) ---
    print("SYNTHETIC fixtures below: exact fractions, illustrative only.")

    def verdict(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check(
        "synthetic: score 3/5 passes lenient bar 1/2",
        verdict(s, Fraction(1, 2)) is True,
    )
    check(
        "synthetic: same score 3/5 fails strict bar 7/10 (opposite verdict)",
        verdict(s, Fraction(7, 10)) is False,
    )
    check(
        "synthetic: control 4/5 passes both bars",
        verdict(Fraction(4, 5), Fraction(1, 2)) and verdict(Fraction(4, 5), Fraction(7, 10)),
    )
    check(
        "synthetic: control 0 fails both bars",
        not verdict(Fraction(0), Fraction(1, 2)) and not verdict(Fraction(0), Fraction(7, 10)),
    )

    # Target-blindness: the literal criterion is satisfied by ANY formal
    # proof, because no target statement is pinned.
    def literal_formal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    check(
        "synthetic: proof of intended target passes literal criterion",
        literal_formal_criterion(True) is True,
    )
    check(
        "synthetic: proof of unrelated lemma passes identically (target-blind)",
        literal_formal_criterion(True) is True,
    )
    check(
        "synthetic: no-proof control fails literal criterion",
        literal_formal_criterion(False) is False,
    )

    # Rank flip under unstated weighting of the two disjuncts/components.
    def weighted(x, y, wx, wy):
        return (wx * x + wy * y) / (wx + wy)

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    x_w91 = weighted(*x, 9, 1)
    x_w19 = weighted(*x, 1, 9)
    check(
        "synthetic: X beats Y under weighting (9,1): 41/50 > 1/2",
        x_w91 == Fraction(41, 50) and x_w91 > Fraction(1, 2),
        f"X={x_w91}",
    )
    check(
        "synthetic: X loses to Y under weighting (1,9): 9/50 < 1/2 (rank flip)",
        x_w19 == Fraction(9, 50) and x_w19 < Fraction(1, 2),
        f"X={x_w19}",
    )


def main():
    ap = argparse.ArgumentParser(description="FORM-22103 spec-audit artifact")
    ap.add_argument("--offline", action="store_true", help="run offline exact test only")
    args = ap.parse_args()

    if args.offline:
        offline_check()
    else:
        live_check()
        offline_check()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
