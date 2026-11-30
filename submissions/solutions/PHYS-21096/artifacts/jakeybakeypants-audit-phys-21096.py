#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21096 (Unsolved Science).

Target paper: "The mechanical paradox of low-angle normal faults: Current
understanding and open questions" (2011), DOI 10.1016/j.tecto.2011.07.015.

This audit concerns the CATALOG ENTRY only. It does not claim the source
paper lacks testable claims; the entry grades the paper tier1_formal
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation") while pinning no statement, definitions/conventions,
proof system/encoding, or numeric target, and the verifier is pending.

Modes:
  live (default): catalog checks + SYNTHETIC fixtures + live Crossref /
                  OpenAlex identity check of the DOI (>=1 provider must
                  confirm; HTTP 429/404/network errors are SKIP).
  --offline:      catalog checks + SYNTHETIC fixtures only.

All numeric fixtures are SYNTHETIC (labeled as such) and use exact
fractions; they demonstrate verdict flips under unstated bars, nothing
about the paper's science. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.tecto.2011.07.015"
EXPECTED_TITLE = (
    "The mechanical paradox of low-angle normal faults: "
    "Current understanding and open questions"
)
EXPECTED_YEAR = 2011
PROBLEM_ID = "PHYS-21096"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def repo_root():
    here = Path(__file__).resolve()
    # submissions/solutions/PHYS-21096/artifacts/<file> -> repo root is parents[4]
    candidates = [Path.cwd(), here.parents[4] if len(here.parents) > 4 else here.parent]
    for c in candidates:
        if (c / "web/data/shards/physical-sciences.json").exists():
            return c
    return candidates[0]


def load_record():
    shard = repo_root() / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record present", rec is not None, PROBLEM_ID):
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier pending",
          "pending" in str(ver.get("verifier_repo", "")), str(ver.get("verifier_repo")))
    check("entry flags spec_audit needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("statement is boilerplate (no problem statement)",
          "Peer-reviewed open frontier" in statement, statement[:60])
    check("criteria demand formal proof / exact numeric verification",
          "Formal proof" in criteria and "zero approximation" in criteria, criteria[:60])

    pinning_keys = set(ver.keys()) - {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    check("verification object has zero pinning keys", not pinning_keys,
          f"keys={sorted(ver.keys())}")

    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis",
        "assumption", "dataset", "metric", "bound", "tolerance",
        "inequality", "encoding", "weighting", "threshold", "refutation",
        "conventions", "parameter", "dip angle", "friction", "fault",
        "stress", "value", "model", "proof system",
    ]
    present = [t for t in pinning_terms
               if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning terms", not present, f"present={present}")

    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source DOI matches", DOI in src, src)


def synthetic_checks():
    print("--- SYNTHETIC fixtures (exact fractions; labeled synthetic) ---")
    # 1. Opposite verdicts under unstated pass bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    # 2. Controls.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) < Fraction(7, 10))
    # 3. Target-blindness: the literal criterion names no target, so any
    # formal proof object satisfies it identically.
    def literal_criterion(proof):
        return proof is not None  # "a formal proof was submitted"
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion("proof-of-unrelated-lemma") is True)
    check("SYNTHETIC intended-target proof passes identically (target-blind)",
          literal_criterion("proof-of-intended-target") is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_criterion(None) is False)
    # 4. Rank flip under unstated weighting (numeric disjunct).
    X, Y = (9, 1), (5, 5)
    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]
    check("SYNTHETIC rank: X>Y under weighting (9,1)",
          weighted(X, (9, 1)) == 82 and weighted(Y, (9, 1)) == 50)
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)",
          weighted(X, (1, 9)) == 18 and weighted(Y, (1, 9)) == 50)


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("--- live source identity check ---")
    confirmed = skipped = failed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = cr.get("title") or []
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        years = []
        for k in ("issued", "published", "published-print", "published-online", "created"):
            dp = (cr.get(k) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        note = "" if EXPECTED_YEAR in years else f" (print-vs-online tolerance; years={years})"
        if title_ok and year_ok:
            confirmed += 1
            print(f"Crossref: CONFIRMED title={titles[:1]} years={years}{note}")
        else:
            failed += 1
            print(f"Crossref: FAILED title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        skipped += 1
        print(f"Crossref: SKIP (HTTP {e.code})")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = norm_title(oa.get("display_name") or oa.get("title")) == norm_title(EXPECTED_TITLE)
        year = oa.get("publication_year")
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
        if title_ok and year_ok:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED id={oa.get('id')} year={year}")
        else:
            failed += 1
            print(f"OpenAlex: FAILED title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        skipped += 1
        print(f"OpenAlex: SKIP (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")
    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms DOI identity", confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    synthetic_checks()
    if not offline:
        live_checks()
    ok = all(RESULTS) and RESULTS
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(RESULTS)}/{len(RESULTS)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
