#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22007 (Unsolved Science).

Catalog entry FORM-22007 grades "About the Connes embedding conjecture:
Algebraic approaches" (2013, DOI 10.1007/s11537-013-1280-5) as
tier1_formal / exact_numeric_verifier with criteria "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR", while the verifier is
verifiers/pending/form-22007 (not implemented).

Modes:
  (default)  Live source check: Crossref + OpenAlex confirm the DOI's
             title and year (2013). At least one provider must confirm;
             network errors / 404 / 429 from the other are SKIP.
  --offline  Exact test: reads the catalog entry from
             web/data/shards/formal-sciences.json and proves, with
             labeled SYNTHETIC fixtures, that the acceptance criterion
             as written pins no target and yields opposite verdicts
             under unstated bars.

Python 3.12 standard library only. Deterministic. No claim about the
Connes embedding conjecture itself is made anywhere in this artifact;
the synthetic fixtures are arithmetic demonstrations about the
criterion text, not mathematics about the conjecture.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11537-013-1280-5"
EXPECTED_TITLE = "About the Connes embedding conjecture: Algebraic approaches"
EXPECTED_YEAR = 2013
PROBLEM_ID = "FORM-22007"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def skip(name, detail=""):
    results.append((name, None, detail))
    print(f"SKIP  {name}" + (f"  ({detail})" if detail else ""))


def normalize(text):
    return "".join(ch for ch in text.lower() if ch.isalnum() or ch.isspace()).split()


def titles_match(a, b):
    wa, wb = normalize(a), normalize(b)
    sa, sb = " ".join(wa), " ".join(wb)
    return sa in sb or sb in sa


# ---------------------------------------------------------------- live

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0

    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = ((msg.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        ok = titles_match(title, EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("Crossref title+year", ok, f"title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except Exception as exc:  # network error / 404 / 429 -> SKIP
        skip("Crossref title+year", str(exc))

    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or ""
        year = data.get("publication_year")
        ok = titles_match(title, EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("OpenAlex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        confirmed += 1 if ok else 0
    except Exception as exc:  # network error / 404 / 429 -> SKIP
        skip("OpenAlex title+year", str(exc))

    check(">=1 provider confirms source identity", confirmed >= 1, f"confirmed={confirmed}")


# ------------------------------------------------------------- offline

def find_shard():
    here = Path(__file__).resolve()
    candidates = []
    for parent in here.parents:
        candidates.append(parent / "web" / "data" / "shards" / "formal-sciences.json")
    candidates.append(Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json")
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def offline_check():
    shard = find_shard()
    check("catalog shard located", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry FORM-22007 present", entry is not None)
    if entry is None:
        return

    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending (not implemented)",
          ver.get("verifier_repo") == "verifiers/pending/form-22007", str(ver.get("verifier_repo")))

    pinning_keys = {"statement_text", "theorem", "target", "encoding", "bound",
                    "tolerance", "metric", "dataset", "quantity", "proof_system"}
    present = pinning_keys & set(ver.keys())
    check("verification object has zero pinning keys", not present, f"keys={sorted(ver.keys())}")

    text = ((entry.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    pinning_terms = ["connes", "embedding", "theorem", "lemma", "definition",
                     "hypothesis", "assumption", "von neumann", "tracial",
                     "ultraproduct", "tolerance", "dataset", "metric",
                     "bound", "inequality", "encoding", "refutation"]
    found = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", not found, f"found={found}")

    # --- SYNTHETIC fixtures (labeled synthetic; arithmetic only) ---
    print("--- SYNTHETIC fixtures (exact fractions; not about the conjecture) ---")

    # (a) Score-bar flip: same score, opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes lenient bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails strict bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC zero control fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # (b) Target-blindness: the literal criterion text ("a formal proof
    # was submitted") cannot distinguish a proof of the intended target
    # from a proof of an unrelated lemma, because no target is pinned.
    def literal_criterion(submission):
        return submission.get("formal_proof_submitted") is True

    intended = {"formal_proof_submitted": True, "proves": "intended-target"}
    unrelated = {"formal_proof_submitted": True, "proves": "unrelated-lemma"}
    none = {"formal_proof_submitted": False, "proves": None}
    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion(intended))
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically (target-blind)",
          literal_criterion(unrelated) == literal_criterion(intended))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(none))

    # (c) Rank flip: X(9,1) vs Y(5,5) under two unstated weightings.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda v, w: v[0] * w[0] + v[1] * w[1]
    check("SYNTHETIC weighting (9,1): X=82 beats Y=50", dot(x, w1) == 82 and dot(y, w1) == 50)
    check("SYNTHETIC weighting (1,9): X=18 loses to Y=50 (rank flip)",
          dot(x, w2) == 18 and dot(y, w2) == 50 and dot(x, w2) < dot(y, w2))


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    failed = [r for r in results if r[1] is False]
    print(f"OVERALL: {'PASS' if not failed else 'FAIL'}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
