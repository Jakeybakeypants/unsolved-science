#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22085 (Unsolved Science).

Catalog entry FORM-22085 grades a survey paper -- "The Erdos-Hajnal
Conjecture--A Survey" (Chudnovsky, Journal of Graph Theory, 2013,
DOI 10.1002/jgt.21730) -- as tier1_formal with criteria "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR."  The entry's statement is
boilerplate and pins no theorem statement, definitions/conventions, proof
system/encoding, dataset, metric, bound, or tolerance; the verifier is
verifiers/pending/form-22085 (not implemented).  This audit is about the
catalog entry, NOT about the source paper (which is a genuine survey of a
named conjecture and does state its target precisely).

Modes:
  live (default):  verify the DOI's title+year via Crossref and OpenAlex.
                   Require >=1 provider to confirm; HTTP 429/404 -> SKIP.
  --offline:       catalog checks against the local shard plus labeled
                   SYNTHETIC exact-fraction fixtures demonstrating that the
                   entry's acceptance criteria, as written, admit opposite
                   verdicts under different unstated bars/weightings.

Python 3.12 standard library only.  Exit 0 and print "OVERALL: PASS" on
success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1002/jgt.21730"
EXPECTED_TITLE = "The Erdös–Hajnal Conjecture—A Survey"
EXPECTED_YEAR = 2013
PROBLEM_ID = "FORM-22085"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def skip(name, detail=""):
    results.append((name, None, detail))
    print(f"[SKIP] {name}" + (f" -- {detail}" if detail else ""))


# ---------------------------------------------------------------------------
# Live mode: Crossref + OpenAlex source identity check
# ---------------------------------------------------------------------------

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:Jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            for p in parts:
                if p and isinstance(p[0], int):
                    years.append(p[0])
        title_ok = any(EXPECTED_TITLE in t or t in EXPECTED_TITLE for t in titles)
        year_ok = EXPECTED_YEAR in years
        ok = title_ok and year_ok
        check("crossref title+year", ok, f"title={titles!r} years={years}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skip("crossref title+year", f"HTTP {e.code}")
        else:
            check("crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network failure -> skip, other provider may confirm
        skip("crossref title+year", f"{type(e).__name__}: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or ""
        year = data.get("publication_year")
        ok = (EXPECTED_TITLE in title or title in EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("openalex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skip("openalex title+year", f"HTTP {e.code}")
        else:
            check("openalex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skip("openalex title+year", f"{type(e).__name__}: {e}")

    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed}")


# ---------------------------------------------------------------------------
# Offline mode: catalog checks + synthetic fixtures
# ---------------------------------------------------------------------------

PINNING_TERMS = [
    "theorem", "lemma", "definition", "dataset", "metric", "bound",
    "tolerance", "encoding", "hypothesis", "statement of", "quantifier",
    "induced subgraph", "chromatic", "clique", "polynomial", "epsilon",
    "for all", "there exists", "graph class", "forbidden",
]


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if cand.exists():
            return cand
    return None


def catalog_checks():
    shard = find_shard()
    check("formal-sciences shard found", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("problems", data.get("entries", []))
    rec = next((r for r in records if r.get("id") == PROBLEM_ID), None)
    check(f"{PROBLEM_ID} present in shard", rec is not None)
    if rec is None:
        return

    check("title matches source paper", EXPECTED_TITLE in (rec.get("title") or ""),
          repr(rec.get("title")))
    check("publication_year is 2013", rec.get("publication_year") == EXPECTED_YEAR,
          repr(rec.get("publication_year")))
    srcs = rec.get("sources") or []
    check("source URL carries the DOI", any(DOI in (s.get("url") or "") for s in srcs),
          repr([s.get("url") for s in srcs]))

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", repr(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", repr(ver.get("adapter")))
    check("verifier is pending (not implemented)",
          "pending" in (ver.get("verifier_repo") or ""), repr(ver.get("verifier_repo")))

    statement = (rec.get("statement") or "").lower()
    criteria = (ver.get("criteria") or "").lower()
    combined = statement + " " + criteria
    present = [t for t in PINNING_TERMS if t in combined]
    check("statement+criteria name no pinning term (no target statement, "
          "definitions, dataset, metric, bound, tolerance, or encoding)",
          present == [], f"present={present}")
    check("statement is boilerplate (no problem-specific content)",
          "peer-reviewed open frontier" in statement
          and "erd" not in statement and "hajnal" not in statement,
          repr(rec.get("statement"))[:120])
    check("entry itself flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", repr(rec.get("spec_audit")))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures.

    These do not measure any real submission.  They show that, because the
    entry pins no target statement and no numeric bar, the same synthetic
    submission receives opposite verdicts under different unstated bars --
    i.e. the acceptance criteria as written are not decidable.
    """
    print("\n-- SYNTHETIC fixtures (exact fractions; illustrative, not real data) --")

    # Fixture 1: opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    bar_lenient = Fraction(1, 2)
    bar_strict = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= bar_lenient,
          f"{score} >= {bar_lenient}")
    check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < bar_strict, f"{score} < {bar_strict}")

    # Fixture 2: controls agree under both bars (bars are not degenerate).
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= bar_lenient and Fraction(4, 5) >= bar_strict)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < bar_lenient and Fraction(0) < bar_strict)

    # Fixture 3: target-blindness.  The criteria demand "a formal proof"
    # but pin no statement, so a proof of an unrelated trivial lemma
    # satisfies the literal text identically to a proof of the intended
    # target.  Modeled as: verdict depends only on 'has_formal_proof'.
    def literal_verdict(has_formal_proof, proves_intended_target):
        # Entry pins no target, so proves_intended_target is uncheckable
        # and cannot enter the verdict.
        return has_formal_proof

    check("SYNTHETIC unrelated-lemma proof passes literal criterion "
          "identically to intended-target proof (target-blind)",
          literal_verdict(True, False) == literal_verdict(True, True) == True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_verdict(False, False) == False)

    # Fixture 4: rank flip under two unstated weightings of two subscores.
    # X = (9/10, 1/10), Y = (1/2, 1/2); weightings (9,1) vs (1,9).
    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    w_a = (9, 1)
    w_b = (1, 9)
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)",
          weighted(x, w_a) > weighted(y, w_a),
          f"X={weighted(x, w_a)} Y={weighted(y, w_a)}")
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)",
          weighted(x, w_b) < weighted(y, w_b),
          f"X={weighted(x, w_b)} Y={weighted(y, w_b)}")


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures only (no network)")
    args = ap.parse_args()

    if args.offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_checks()

    failed = [n for n, ok, _ in results if ok is False]
    passed = [n for n, ok, _ in results if ok is True]
    skipped = [n for n, ok, _ in results if ok is None]
    total = len(passed) + len(failed)
    print(f"\nOVERALL: {'FAIL' if failed else 'PASS'} "
          f"({len(passed)}/{total} checks, {len(skipped)} skipped)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
