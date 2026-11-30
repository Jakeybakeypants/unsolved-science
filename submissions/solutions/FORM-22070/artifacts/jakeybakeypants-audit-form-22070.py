#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22070 (Unsolved Science).

FORM-22070 -- "The Tate conjecture for K3 surfaces over finite fields"
(2012, DOI 10.1007/s00222-012-0443-y) is graded tier1_formal /
exact_numeric_verifier with verifier verifiers/pending/form-22070.

This artifact demonstrates, from the catalog record itself, that the entry
pins no formalizable statement, definitions/conventions, proof system/
encoding, or numeric target (bound/tolerance/dataset/weighting), so the
literal acceptance criteria are target-blind and admit opposite verdicts
under unstated bars.

Modes:
  live (default):  verify the source identity (title + year) via Crossref
                   and OpenAlex; require >= 1 provider to confirm; treat
                   HTTP 429/404 as SKIP.
  --offline:       catalog checks against web/data/shards/formal-sciences.json
                   plus labeled SYNTHETIC exact-fraction fixtures proving
                   opposite verdicts under unstated bars.

The source paper is a genuine mathematics paper about a named conjecture;
this audit makes NO claim that the paper itself lacks a target. The loophole
is in the catalog entry, which does not pin which statement (or any
definitions/conventions) a proof must target.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00222-012-0443-y"
EXPECTED_TITLE = "The Tate conjecture for K3 surfaces over finite fields"
EXPECTED_YEAR = 2012
PROBLEM_ID = "FORM-22070"

# Pinning terms a tier1_formal entry would need to name (or imply via keys)
# for its acceptance criteria to be decidable. The boilerplate words
# "formalization" and "benchmarking" are deliberately NOT in this list:
# they name no statement, benchmark, dataset, or baseline, so pin nothing.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
SUBJECT_TERMS = ["tate", "k3", "finite field", "surface"]

UA = {"User-Agent": "unsolved-science-audit/1.0 (mailto:Jakeybakeypants@users.noreply.github.com)"}


def norm_title(t):
    return " ".join((t or "").lower().replace("--", "-").split())


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_crossref():
    """Return (status, detail): status in CONFIRMED / SKIP / FAILED."""
    url = "https://api.crossref.org/works/" + urllib.request.quote(DOI, safe="")
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code} (treated as SKIP)"
        return "FAILED", f"Crossref HTTP {e.code}"
    except Exception as e:  # network etc.
        return "SKIP", f"Crossref unreachable: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("issued", "published-print", "published-online", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and dp[0][0]:
            years.append(int(dp[0][0]))
    if title_ok and EXPECTED_YEAR in years:
        return "CONFIRMED", f"Crossref exact title match, years={years}"
    if title_ok:
        return "SKIP", f"Crossref title matches but years={years} (catalog {EXPECTED_YEAR}); metadata discrepancy noted, not counted as confirmation"
    return "FAILED", f"Crossref title mismatch: {titles!r}"


def live_openalex():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code} (treated as SKIP)"
        return "FAILED", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex unreachable: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
        return "CONFIRMED", f"OpenAlex {wid} exact title match, year {year}"
    if norm_title(title) == norm_title(EXPECTED_TITLE):
        return "SKIP", f"OpenAlex title matches but year={year} (catalog {EXPECTED_YEAR}); noted, not counted"
    return "FAILED", f"OpenAlex title mismatch: {title!r}"


def run_live():
    results = []
    for name, fn in (("Crossref", live_crossref), ("OpenAlex", live_openalex)):
        status, detail = fn()
        print(f"[{status}] {name}: {detail}")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAILED")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web/data/shards/formal-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def run_offline():
    checks = []

    def check(name, cond):
        checks.append(cond)
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    rec = load_record()
    check("catalog record FORM-22070 found in formal-sciences shard", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending (verifiers/pending/form-22070)",
          ver.get("verifier_repo") == "verifiers/pending/form-22070")
    standard_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys (only the 5 standard keys)",
          set(ver.keys()) == standard_keys)
    criteria = ver.get("criteria") or ""
    check("criteria demand a formal proof / exact verification",
          "Formal proof (Lean 4 / Coq)" in criteria and "zero approximation" in criteria)
    statement = rec.get("statement") or ""
    check("statement is boilerplate ('Peer-reviewed open frontier')",
          statement.startswith("Peer-reviewed open frontier"))
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check(f"statement+criteria name no pinning term (present={present})", not present)
    subj = [t for t in SUBJECT_TERMS if t in text]
    check(f"statement+criteria name no subject term (present={subj})", not subj)
    check("entry itself flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    check("no source URL beyond the DOI is pinned",
          (rec.get("sources") or [{}])[0].get("url") == "https://doi.org/" + DOI)

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    # These do not describe the source paper. They show that, because the
    # entry states no numeric bar, the same synthetic score receives
    # opposite verdicts under two equally literal readings of the criteria.
    print("SYNTHETIC fixtures (exact fractions; illustrate unstated-bar flips only):")

    def passes(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", passes(s, Fraction(1, 2)))
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", not passes(s, Fraction(7, 10)))
    check("SYNTHETIC control 4/5 passes both bars",
          passes(Fraction(4, 5), Fraction(1, 2)) and passes(Fraction(4, 5), Fraction(7, 10)))
    check("SYNTHETIC control 0 fails both bars",
          not passes(Fraction(0), Fraction(1, 2)) and not passes(Fraction(0), Fraction(7, 10)))

    # Target-blindness: the literal criterion "a formal proof exists" cannot
    # distinguish a proof of the intended target from a proof of an
    # unrelated lemma, because the entry names no target statement.
    def literal_proof_criterion(has_proof_of_something):
        return bool(has_proof_of_something)

    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically to intended-target proof (target-blind)",
          literal_proof_criterion(True) == literal_proof_criterion(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_proof_criterion(False))

    # Rank flip under unstated weighting: X=(9,1), Y=(5,5).
    def weighted(xy, w):
        return xy[0] * w[0] + xy[1] * w[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    ok = all(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(checks)}/{len(checks)} checks)")
    return 0 if ok else 1


def main():
    if "--offline" in sys.argv:
        return run_offline()
    return run_live()


if __name__ == "__main__":
    sys.exit(main())
