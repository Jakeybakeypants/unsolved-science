#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22064 ("On Zaremba's conjecture", 2014).

The catalog entry grades this problem tier1_formal ("Formal proof (Lean 4 / Coq)
or exact algebraic/numeric verification with zero approximation") but pins no
statement, definitions, proof system/encoding, or numeric target, and its
verifier is pending. This artifact:

  * live mode (default): verifies the source identity (DOI
    10.4007/annals.2014.180.1.3, title + year) via Crossref and OpenAlex.
    Requires at least one provider to confirm; HTTP 429/404 are treated as
    SKIP (not failure).
  * --offline mode: checks the catalog record itself, then demonstrates with
    labeled SYNTHETIC exact-rational fixtures that the entry's literal
    criteria admit opposite verdicts under unstated bars, are target-blind
    (an unrelated-lemma proof passes identically to an intended-target
    proof), and allow rank flips under unstated weightings.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.4007/annals.2014.180.1.3"
EXPECTED_TITLE = "on zaremba's conjecture"
EXPECTED_YEAR = 2014
PROBLEM_ID = "FORM-22064"
SHARD_REL = "web/data/shards/formal-sciences.json"

results = []


def check(name, ok, detail=""):
    results.append(ok)
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(s):
    return " ".join((s or "").strip().lower().replace("\u2019", "'").split())


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title_ok = norm_title(titles[0]) == EXPECTED_TITLE
        years = []
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"Crossref: title match, years {years} — CONFIRMED")
        else:
            failed += 1
            print(f"Crossref: title={titles[0]!r} years={years} — MISMATCH")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"Crossref: HTTP {e.code} — SKIP")
        else:
            failed += 1
            print(f"Crossref: HTTP {e.code} — FAIL")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"Crossref: {type(e).__name__} — SKIP")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title_ok = norm_title(data.get("title") or data.get("display_name")) == EXPECTED_TITLE
        year = data.get("publication_year")
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"OpenAlex: {data.get('id')} title match, year {year} — CONFIRMED")
        else:
            failed += 1
            print(f"OpenAlex: title={data.get('title')!r} year={year} — MISMATCH")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"OpenAlex: HTTP {e.code} — SKIP")
        else:
            failed += 1
            print(f"OpenAlex: HTTP {e.code} — FAIL")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"OpenAlex: {type(e).__name__} — SKIP")

    ok = confirmed >= 1 and failed == 0
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def offline_check():
    # Locate the worktree root: this file lives at
    # submissions/solutions/FORM-22064/artifacts/<this file>
    root = Path(__file__).resolve().parents[4]
    shard_path = root / SHARD_REL
    data = json.loads(shard_path.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)

    check("catalog record FORM-22064 exists", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", f"tier={ver.get('tier')!r}")
    check(
        "adapter is exact_numeric_verifier",
        ver.get("adapter") == "exact_numeric_verifier",
        f"adapter={ver.get('adapter')!r}",
    )
    check(
        "criteria demand formal proof",
        "Formal proof (Lean 4 / Coq)" in criteria,
        criteria[:80],
    )
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/form-22064",
        f"verifier_repo={ver.get('verifier_repo')!r}",
    )
    check(
        "statement is boilerplate (no problem content)",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:80],
    )
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}",
    )
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis",
        "assumption", "model", "dataset", "metric", "bound", "tolerance",
        "inequality", "encoding", "weighting", "threshold", "refutation",
    ]
    haystack = (statement + " " + criteria).lower()
    found = [t for t in pinning_terms if t in haystack]
    check("statement+criteria name no pinning term", found == [], f"found={found}")
    check(
        "statement+criteria do not even name the subject (zaremba)",
        "zaremba" not in haystack,
    )
    check(
        "entry flags spec_audit: community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        f"spec_audit={rec.get('spec_audit')!r}",
    )
    check(
        "source DOI matches",
        (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
    )

    # ---- SYNTHETIC exact-rational fixtures (labeled synthetic) ----
    print("--- SYNTHETIC fixtures (exact fractions; illustrative only) ---")

    def passes_bar(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check(
        "SYNTHETIC score 3/5 passes unstated bar 1/2",
        passes_bar(s, Fraction(1, 2)),
    )
    check(
        "SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
        not passes_bar(s, Fraction(7, 10)),
    )
    check(
        "SYNTHETIC control 4/5 passes both bars",
        passes_bar(Fraction(4, 5), Fraction(1, 2)) and passes_bar(Fraction(4, 5), Fraction(7, 10)),
    )
    check(
        "SYNTHETIC control 0 fails both bars",
        not passes_bar(Fraction(0), Fraction(1, 2)) and not passes_bar(Fraction(0), Fraction(7, 10)),
    )

    def literal_criterion(proof_submitted):
        # The entry's first disjunct, read literally: a formal proof was submitted.
        # No target statement is pinned, so nothing checks WHAT was proved.
        return proof_submitted

    intended = literal_criterion(proof_submitted=True)   # proves the intended statement
    unrelated = literal_criterion(proof_submitted=True)  # proves an unrelated lemma
    check(
        "SYNTHETIC target-blind: unrelated-lemma proof passes identically to intended-target proof",
        intended and unrelated and intended == unrelated,
    )
    check(
        "SYNTHETIC control: no proof submitted fails literal criterion",
        not literal_criterion(proof_submitted=False),
    )

    def weighted(x, y, wx, wy):
        return wx * x + wy * y

    X = (Fraction(9), Fraction(1))
    Y = (Fraction(5), Fraction(5))
    check(
        "SYNTHETIC rank flip: weighting (9,1) ranks X>Y (82>50)",
        weighted(*X, 9, 1) == 82 and weighted(*Y, 9, 1) == 50 and weighted(*X, 9, 1) > weighted(*Y, 9, 1),
    )
    check(
        "SYNTHETIC rank flip: weighting (1,9) ranks X<Y (18<50)",
        weighted(*X, 1, 9) == 18 and weighted(*Y, 1, 9) == 50 and weighted(*X, 1, 9) < weighted(*Y, 1, 9),
    )

    ok = all(results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(results)}/{len(results)} checks)")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="run offline catalog + synthetic checks")
    args = ap.parse_args()
    if args.offline:
        return offline_check()
    return live_check()


if __name__ == "__main__":
    sys.exit(main())
