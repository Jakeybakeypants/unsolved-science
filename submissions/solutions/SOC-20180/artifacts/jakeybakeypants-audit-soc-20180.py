#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20180 (Unsolved Science).

SOC-20180 -- "Tackling grand challenges with projects: Five insights and a
research agenda for project management theory and practice" (2022,
DOI 10.1016/j.ijproman.2022.05.008).

The catalog entry grades this source `tier1_formal` /
`exact_numeric_verifier` with criteria "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR.", yet the entry pins no statement, definitions/conventions,
proof system/encoding, model, dataset, metric, bound, or tolerance, and the
verifier is still `verifiers/pending/soc-20180`.

Modes:
  live (default): confirm the source identity (exact title + year) against
      Crossref and OpenAlex. HTTP 429/404/network errors count as SKIP;
      at least one provider must CONFIRM and none may FAIL.
  --offline: read the catalog record from the shard and check the audit
      angle directly from the record, then prove with labeled SYNTHETIC
      exact-fraction fixtures that the literal criteria are target-blind and
      admit opposite verdicts under unstated bars.

All fixtures are SYNTHETIC illustrations of the grading gap. They make no
claim about the source paper's subject matter.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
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

PROBLEM_ID = "SOC-20180"
DOI = "10.1016/j.ijproman.2022.05.008"
EXPECTED_TITLE = (
    "Tackling grand challenges with projects: Five insights and a research "
    "agenda for project management theory and practice"
)
EXPECTED_YEAR = 2022

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "conventions", "statement", "proof system",
]
SUBJECT_TERMS = ["grand challenge", "project management", "project"]


def norm_title(t):
    t = (t or "").lower()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


# ---------------------------------------------------------------- live mode

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-audit/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.load(resp)


def check_crossref():
    q = urllib.parse.quote(DOI, safe="")
    try:
        data = fetch_json(f"https://api.crossref.org/works/{q}")
    except urllib.error.HTTPError as e:
        return "SKIP", f"HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"{type(e).__name__}: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or [""]
    years = []
    for key in ("published", "published-online", "published-print", "issued", "created"):
        v = msg.get(key) or {}
        parts = (v.get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            years.append(parts[0])
    if norm_title(titles[0]) != norm_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {titles[0]!r}"
    if EXPECTED_YEAR not in years:
        return "FAIL", f"year {EXPECTED_YEAR} not in {years}"
    return "CONFIRMED", f"exact title match, years={years}"


def check_openalex():
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    except urllib.error.HTTPError as e:
        return "SKIP", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"{type(e).__name__}: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {title!r}"
    if year != EXPECTED_YEAR:
        return "FAIL", f"year {year} != {EXPECTED_YEAR}"
    return "CONFIRMED", f"{data.get('id')} exact title match, year {year}"


def live_mode():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"[{status}] {name}: {detail}")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    skipped = results.count("SKIP")
    failed = results.count("FAIL")
    ok = confirmed >= 1 and failed == 0
    print(f"live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


# ------------------------------------------------------------- offline mode

def find_record():
    here = Path(__file__).resolve()
    candidates = []
    for parent in here.parents:
        candidates.append(parent / "web" / "data" / "shards" / "social-sciences.json")
    candidates.append(Path.cwd() / "web" / "data" / "shards" / "social-sciences.json")
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_mode():
    checks = []

    def check(name, cond, detail=""):
        checks.append(bool(cond))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))

    rec = find_record()
    check("catalog record found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    criteria = ver.get("criteria") or ""
    statement = rec.get("statement") or ""
    haystack = (statement + " " + criteria).lower()

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier still pending",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("criteria demand a formal proof", "formal proof" in criteria.lower())
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"))
    check("verification object has zero pinning keys",
          set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(ver.keys())}")
    present = [t for t in PINNING_TERMS if t in haystack]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in haystack]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("entry self-flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")

    # ---- SYNTHETIC exact-fraction fixtures (illustrations only) ----
    print("-- SYNTHETIC fixtures (labeled synthetic; not about the paper) --")

    # Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score > Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) > Fraction(1, 2) and Fraction(4, 5) > Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          not (Fraction(0) > Fraction(1, 2)) and not (Fraction(0) > Fraction(7, 10)))

    # Target-blindness of the literal formal-proof criterion.
    def literal_criterion(has_formal_proof):
        # The entry states no target, so the literal reading can only ask
        # whether *a* formal proof exists.
        return bool(has_formal_proof)

    intended = literal_criterion(True)    # proof of an intended target
    unrelated = literal_criterion(True)   # proof of an unrelated lemma
    none = literal_criterion(False)       # no proof at all
    check("SYNTHETIC intended-target proof passes literal criterion", intended)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          unrelated == intended)
    check("SYNTHETIC no-proof control fails literal criterion", not none)

    # Rank flip across unstated component weightings.
    x, y = (9, 1), (5, 5)
    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]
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
    ap = argparse.ArgumentParser(description="SOC-20180 spec-audit artifact")
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures instead of live source checks")
    args = ap.parse_args()
    return offline_mode() if args.offline else live_mode()


if __name__ == "__main__":
    sys.exit(main())
