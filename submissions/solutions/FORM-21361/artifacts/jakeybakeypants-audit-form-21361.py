#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21361 (Unsolved Science).

FORM-21361 is the catalog entry for "Drone vs. Bird Detection: Deep Learning
Algorithms and Results from a Grand Challenge" (2021, DOI 10.3390/s21082824).
The entry is graded tier1_formal / exact_numeric_verifier with criteria
demanding a formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification, but it pins no formalizable target and its verifier is pending.

This artifact makes no claim about the paper's subject matter. It checks:
  (live)    the source identity via Crossref and OpenAlex (title + year);
  (offline) the catalog record itself, plus labeled SYNTHETIC exact-fraction
            fixtures showing the literal criteria give opposite verdicts
            under unstated bars and are target-blind.

Usage:
  python3.12 jakeybakeypants-audit-form-21361.py            # live source check
  python3.12 jakeybakeypants-audit-form-21361.py --offline  # offline exact test

Exit code 0 and "OVERALL: PASS" on success. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.3390/s21082824"
EXPECTED_TITLE = (
    "Drone vs. Bird Detection: Deep Learning Algorithms and Results "
    "from a Grand Challenge"
)
EXPECTED_YEAR = 2021
PROBLEM_ID = "FORM-21361"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "muse-unsolved-science/1.0 "
            "(mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


# --------------------------------------------------------------------------
# Live source check
# --------------------------------------------------------------------------

def live_check():
    confirmed = 0
    failed = 0

    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = msg.get("title") or []
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years
        note = f"title_match={title_ok} years={years}"
        if not year_ok and years and any(abs(y - EXPECTED_YEAR) <= 1 for y in years):
            year_ok = True
            note += " (print-vs-online year within +-1, accepted with note)"
        if title_ok and year_ok:
            confirmed += 1
            check("live Crossref identity", True, note)
        else:
            failed += 1
            check("live Crossref identity", False, note)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] live Crossref identity -- HTTP {e.code}")
        else:
            failed += 1
            check("live Crossref identity", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.: treat as skip, require other provider
        print(f"[SKIP] live Crossref identity -- {type(e).__name__}: {e}")

    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = norm_title(work.get("title")) == norm_title(EXPECTED_TITLE)
        year = work.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        note = f"id={work.get('id')} title_match={title_ok} year={year}"
        if not year_ok and isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1:
            year_ok = True
            note += " (print-vs-online year within +-1, accepted with note)"
        if title_ok and year_ok:
            confirmed += 1
            check("live OpenAlex identity", True, note)
        else:
            failed += 1
            check("live OpenAlex identity", False, note)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] live OpenAlex identity -- HTTP {e.code}")
        else:
            failed += 1
            check("live OpenAlex identity", False, f"HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] live OpenAlex identity -- {type(e).__name__}: {e}")

    ok = confirmed >= 1 and failed == 0
    check("live: >=1 provider confirms, none fail", ok,
          f"confirmed={confirmed} failed={failed}")
    return ok


# --------------------------------------------------------------------------
# Offline catalog + synthetic-fixture checks
# --------------------------------------------------------------------------

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
]
SUBJECT_TERMS = ["drone", "bird", "detection", "neural", "deep learning"]
PINNING_KEYS = {
    "target", "statement_target", "theorem", "conjecture", "lemma",
    "definition", "definitions", "hypothesis", "model", "dataset",
    "metric", "bound", "tolerance", "encoding", "proof_system",
    "weighting", "threshold", "pass_bar", "baseline", "seed",
}


def word_present(term, text):
    return re.search(r"\b" + re.escape(term) + r"\b", text) is not None


def offline_check():
    repo_root = Path(__file__).resolve().parents[4]
    shard = repo_root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        check("catalog record present", False, f"{PROBLEM_ID} not found in shard")
        return False
    check("catalog record present", True, PROBLEM_ID)

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    both = (statement + " " + criteria).lower()

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
          f"tier={ver.get('tier')}")
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier",
          f"adapter={ver.get('adapter')}")
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-21361",
          f"verifier_repo={ver.get('verifier_repo')}")
    check("criteria demand formal proof / exact verification",
          "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
          "with zero approximation" in criteria)
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"),
          statement[:60] + "...")
    check("verification object has zero pinning keys",
          not (set(ver.keys()) & PINNING_KEYS),
          f"keys={sorted(ver.keys())}")
    found_pinning = [t for t in PINNING_TERMS if word_present(t, both)]
    check("statement+criteria name no pinning term", not found_pinning,
          f"found={found_pinning}")
    found_subject = [t for t in SUBJECT_TERMS if word_present(t, both)]
    check("statement+criteria name no subject term", not found_subject,
          f"found={found_subject}")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}",
          f"url={src_url}")
    check("entry itself flags spec_audit needed",
          rec.get("spec_audit") == "community_audit_needed",
          f"spec_audit={rec.get('spec_audit')}")

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    print("-- SYNTHETIC fixtures (not claims about the paper) --")

    # Opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion ("a formal proof exists")
    # cannot distinguish an intended-target proof from an unrelated-lemma
    # proof, because the entry names no target.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    intended = literal_criterion(True)
    unrelated = literal_criterion(True)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion "
          "identically to intended-target proof", intended == unrelated == True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_criterion(False) is False)

    # Rank flip under unstated weightings: X(9,1), Y(5,5).
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    return all(ok for _, ok in RESULTS)


def main(argv):
    if "--offline" in argv:
        ok = offline_check()
    else:
        ok = live_check()
    passed = sum(1 for _, o in RESULTS if o)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(RESULTS)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
