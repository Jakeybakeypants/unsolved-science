#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22051 ("On a conjecture of Marton").

Live mode (default): verify the source identity of DOI
10.4007/annals.2025.201.2.5 via Crossref and OpenAlex (title + year).
At least one provider must confirm; HTTP 429/404 or network errors are
treated as SKIP for that provider.

--offline mode: check the FORM-22051 catalog record itself and run
labeled SYNTHETIC exact-fraction fixtures showing that the entry's
acceptance criteria (tier1_formal: formal proof OR exact numeric
verification) admit opposite verdicts because no target statement,
definitions, proof-system encoding, numeric bound/tolerance, dataset,
or weighting is pinned anywhere in the entry.

Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.4007/annals.2025.201.2.5"
EXPECTED_TITLE = "On a conjecture of Marton"
EXPECTED_YEAR = 2025
PROBLEM_ID = "FORM-22051"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    failed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = msg.get("title") or []
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        years = []
        for key in ("issued", "published-print", "published-online"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("crossref identity", True, f"title match, years={years}")
        else:
            failed += 1
            check("crossref identity", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        print(f"[SKIP] crossref identity -- HTTP {e.code}")
    except Exception as e:  # network error etc.
        print(f"[SKIP] crossref identity -- {type(e).__name__}: {e}")
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = norm_title(work.get("title")) == norm_title(EXPECTED_TITLE)
        year_ok = work.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check("openalex identity", True,
                  f"{work.get('id')} year={work.get('publication_year')}")
        else:
            failed += 1
            check("openalex identity", False,
                  f"title={work.get('title')!r} year={work.get('publication_year')}")
    except urllib.error.HTTPError as e:
        print(f"[SKIP] openalex identity -- HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] openalex identity -- {type(e).__name__}: {e}")
    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed} failed={failed}")
    return confirmed >= 1


PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
]
SUBJECT_TERMS = [
    "marton", "freiman", "ruzsa", "polynomial", "additive", "group",
    "subgroup", "coset",
]


def offline_checks():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not check("catalog record present", rec is not None, str(shard)):
        return False
    ver = rec.get("verification") or {}
    criteria = ver.get("criteria") or ""
    statement = rec.get("statement") or ""
    check("title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title"))
    check("publication_year matches", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", ver.get("tier"))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", ver.get("adapter"))
    check("verifier is pending (not implemented)",
          ver.get("verifier_repo") == "verifiers/pending/form-22051",
          ver.get("verifier_repo"))
    check("criteria demand a formal proof", "Formal proof" in criteria, criteria[:60])
    check("verification object has zero pinning keys",
          set(ver.keys()) <= {"tier", "adapter", "verifier_repo", "criteria",
                              "compute_runs_on"},
          f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if re.search(r"\b" + t + r"\b", text)]
    check("statement+criteria name no pinning term", not found, f"found={found}")
    found_subj = [t for t in SUBJECT_TERMS if re.search(r"\b" + t + r"\b", text)]
    check("statement+criteria name no subject term either", not found_subj,
          f"found={found_subj}")
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", rec.get("spec_audit"))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)

    # ---- SYNTHETIC fixtures (exact fractions; labeled synthetic) ----
    print("SYNTHETIC fixtures (exact fractions, not paper data):")
    # (a) The numeric disjunct names no bound/tolerance: one fixed score
    #     passes one unstated bar and fails another.
    score = Fraction(3, 5)
    check("synthetic: score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("synthetic: score 3/5 fails bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    # (b) Controls.
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # (c) Target-blindness: the literal criterion only asks that a formal
    #     proof was submitted; with no target statement pinned, a proof of
    #     an unrelated lemma satisfies it identically to a proof of the
    #     intended target.
    def literal_criterion(proof):
        return proof is not None and proof.get("system") in ("Lean 4", "Coq")

    intended = {"system": "Lean 4", "target": "intended-conjecture-statement"}
    unrelated = {"system": "Lean 4", "target": "unrelated-lemma"}
    check("synthetic: intended-target proof passes literal criterion",
          literal_criterion(intended))
    check("synthetic: unrelated-lemma proof passes identically (target-blind)",
          literal_criterion(unrelated))
    check("synthetic: no-proof control fails literal criterion",
          not literal_criterion(None))
    # (d) Weighting rank flip: no weighting is pinned, so two candidates
    #     swap rank under two admissible weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w1, w2 = (9, 1), (1, 9)
    x_w1 = w1[0] * x[0] + w1[1] * x[1]
    y_w1 = w1[0] * y[0] + w1[1] * y[1]
    x_w2 = w2[0] * x[0] + w2[1] * x[1]
    y_w2 = w2[0] * y[0] + w2[1] * y[1]
    check("synthetic: X beats Y under weighting (9,1): 82 > 50",
          x_w1 == 82 and y_w1 == 50 and x_w1 > y_w1)
    check("synthetic: X loses to Y under weighting (1,9): 18 < 50 (rank flip)",
          x_w2 == 18 and y_w2 == 50 and x_w2 < y_w2)
    return all(ok for _, ok, _ in results)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures, no network")
    args = ap.parse_args()
    ok = offline_checks() if args.offline else live_check()
    n_pass = sum(1 for _, o, _ in results if o)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({n_pass}/{len(results)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
