#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21466 ("The weak gravity conjecture and scalar fields", 2017).

Demonstrates that the catalog entry for PHYS-21466 is graded tier1_formal
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation") while the entry pins no formalizable statement,
definitions/conventions, proof system/encoding, numeric bound, tolerance,
dataset, metric, or weighting, and the verifier is still pending
(verifiers/pending/phys-21466). Under the literal criteria the verdict is
therefore target-blind: an unrelated-lemma proof passes identically to an
intended-target proof, and exact-fraction synthetic scores get opposite
verdicts under different unstated bars.

This audit is about the catalog ENTRY, not the source paper. The source
paper is a genuine physics paper about a named conjecture; nothing here
claims the paper itself lacks a target.

Modes:
  (default)  Live mode: verify the DOI identity (title + year) via Crossref
             and OpenAlex. HTTP 429/404 or network errors count as SKIP;
             at least one provider must CONFIRM.
  --offline  Offline mode: re-check the catalog record fields plus labeled
             SYNTHETIC exact-fraction fixtures proving opposite verdicts.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on
success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/jhep08(2017)034"
EXPECTED_TITLE = "The weak gravity conjecture and scalar fields"
EXPECTED_YEAR = 2017
PROBLEM_ID = "PHYS-21466"

# Terms that would pin a formal/numeric target if present in the entry.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "units", "gauge", "scalar field",
    "weak gravity", "extremal", "mass", "charge", "particle",
    "proof system", "formalization target", "acceptance",
]

USER_AGENT = "unsolved-science-audit/1.0 (mailto:audit@example.com)"


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize(text):
    return " ".join(text.lower().split())


def live_checks():
    results = []

    # --- Crossref ---
    try:
        data = http_get_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("issued", "published", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        title_ok = normalize(title) == normalize(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        results.append(("crossref_title", title_ok,
                        f"title={title!r}"))
        results.append(("crossref_year", year_ok, f"years={years}"))
        results.append(("crossref_status", "CONFIRMED" if (title_ok and year_ok) else "FAILED",
                        "crossref"))
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            results.append(("crossref_status", "SKIP", f"HTTP {e.code}"))
        else:
            results.append(("crossref_status", "SKIP", f"HTTP {e.code}"))
    except Exception as e:  # network, decode, etc.
        results.append(("crossref_status", "SKIP", f"{type(e).__name__}: {e}"))

    # --- OpenAlex ---
    try:
        data = http_get_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize(title) == normalize(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        results.append(("openalex_title", title_ok, f"title={title!r}"))
        results.append(("openalex_year", year_ok, f"year={year}"))
        results.append(("openalex_status", "CONFIRMED" if (title_ok and year_ok) else "FAILED",
                        data.get("id", "openalex")))
    except urllib.error.HTTPError as e:
        results.append(("openalex_status", "SKIP", f"HTTP {e.code}"))
    except Exception as e:
        results.append(("openalex_status", "SKIP", f"{type(e).__name__}: {e}"))

    statuses = [r[1] for r in results if r[0].endswith("_status")]
    confirmed = statuses.count("CONFIRMED")
    skipped = statuses.count("SKIP")
    failed = statuses.count("FAILED")
    ok = confirmed >= 1 and failed == 0
    return ok, confirmed, skipped, failed, results


def find_record(shard_path):
    data = json.loads(Path(shard_path).read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_checks(shard_path):
    checks = []

    def check(name, cond, detail=""):
        checks.append((name, bool(cond), detail))

    rec = find_record(shard_path)
    check("record_found", rec is not None, f"shard={shard_path}")
    if rec is None:
        return False, checks

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("tier_is_tier1_formal", ver.get("tier") == "tier1_formal",
          f"tier={ver.get('tier')!r}")
    check("adapter_exact_numeric", ver.get("adapter") == "exact_numeric_verifier",
          f"adapter={ver.get('adapter')!r}")
    check("criteria_mentions_formal_proof",
          "formal proof" in criteria.lower() and "lean" in criteria.lower(),
          f"criteria={criteria!r}")
    check("verifier_pending",
          str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
          f"verifier_repo={ver.get('verifier_repo')!r}")
    check("spec_audit_flagged", rec.get("spec_audit") == "community_audit_needed",
          f"spec_audit={rec.get('spec_audit')!r}")
    check("statement_boilerplate",
          statement.lower().startswith("peer-reviewed open frontier"),
          f"statement={statement!r}")

    # Verification object must carry no pinning keys beyond the boilerplate five.
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("no_pinning_keys", set(ver.keys()) <= allowed_keys,
          f"keys={sorted(ver.keys())}")

    haystack = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    check("no_pinning_terms", present == [], f"present={present}")

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic; not data) ----
    # 1) Opposite verdicts under unstated bars: score 3/5 passes bar 1/2, fails 7/10.
    score = Fraction(3, 5)
    check("synthetic_bar_flip",
          score >= Fraction(1, 2) and score < Fraction(7, 10),
          f"score={score} vs bars 1/2, 7/10")
    # Controls: 4/5 passes both bars; 0 fails both.
    check("synthetic_control_high", Fraction(4, 5) >= Fraction(7, 10),
          "4/5 >= 7/10")
    check("synthetic_control_low", Fraction(0) < Fraction(1, 2), "0 < 1/2")

    # 2) Target-blindness: the literal criterion ("a formal proof exists")
    #    cannot distinguish intended-target proof from unrelated-lemma proof.
    def literal_verdict(has_formal_proof, proof_targets_entry):
        # Entry pins no target, so only proof-existence is checkable.
        return has_formal_proof

    intended = literal_verdict(True, True)
    unrelated = literal_verdict(True, False)
    no_proof = literal_verdict(False, False)
    check("synthetic_target_blind", intended == unrelated == True,
          f"intended={intended} unrelated={unrelated}")
    check("synthetic_no_proof_control", no_proof == False, f"no_proof={no_proof}")

    # 3) Rank flip under unstated weighting of two numeric sub-scores.
    # X=(9,1), Y=(5,5). Weighting (9,1): X=82 > Y=50. Weighting (1,9): X=18 < Y=50.
    def wsum(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    X, Y = (9, 1), (5, 5)
    check("synthetic_rank_flip",
          wsum(X, (9, 1)) > wsum(Y, (9, 1)) and wsum(X, (1, 9)) < wsum(Y, (1, 9)),
          f"X@91={wsum(X,(9,1))} Y@91={wsum(Y,(9,1))} X@19={wsum(X,(1,9))} Y@19={wsum(Y,(1,9))}")

    return all(c[1] for c in checks), checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run offline catalog + synthetic-fixture checks")
    ap.add_argument("--shard", default="web/data/shards/physical-sciences.json",
                    help="path to physical-sciences shard")
    args = ap.parse_args()

    if args.offline:
        ok, checks = offline_checks(args.shard)
        for name, passed, detail in checks:
            print(f"{'PASS' if passed else 'FAIL'} {name} {detail}")
        n_pass = sum(1 for c in checks if c[1])
        print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({n_pass}/{len(checks)} checks)")
        return 0 if ok else 1

    ok, confirmed, skipped, failed, results = live_checks()
    for name, value, detail in results:
        print(f"{name}: {value} {detail}")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
