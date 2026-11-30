#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22049 (Unsolved Science).

FORM-22049 — "The Erdos Matching Conjecture and concentration inequalities"
(2022, DOI 10.1016/j.jctb.2022.08.002).

The catalog entry grades this source `tier1_formal` / `exact_numeric_verifier`
and demands "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR", while
its verifier is still `verifiers/pending/form-22049` and its statement is
boilerplate that pins no target: no exact conjecture statement, no
definitions or conventions, no proof system / encoding, no numeric bound,
tolerance, dataset, or weighting. This artifact demonstrates that failure
from the catalog record itself.

IMPORTANT: the source paper is a genuine mathematics paper about a named
conjecture. This audit makes no claim that the paper lacks a target; the
loophole is that the *catalog entry* pins no statement, definitions,
conventions, or numeric target that a proof or numeric check must hit.

Modes:
  live (default): verify the DOI's title + year via Crossref and OpenAlex.
                  At least one provider must confirm; HTTP 429/404 are
                  treated as SKIP (provider unavailable / not registered).
  --offline:      re-read the catalog record from the shard file and run
                  labeled SYNTHETIC exact-fraction fixtures proving opposite
                  verdicts under unstated bars, target-blindness of the
                  literal criterion, and a weighting rank flip.

Python 3.12 standard library only. Exit 0 on OVERALL: PASS, 1 on FAIL.
"""

import argparse
import json
import sys
import unicodedata
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.jctb.2022.08.002"
EXPECTED_TITLE = "The Erdős Matching Conjecture and concentration inequalities"
EXPECTED_YEAR = 2022
CROSSREF_URL = "https://api.crossref.org/works/" + DOI
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/" + DOI
SHARD = "web/data/shards/formal-sciences.json"
PROBLEM_ID = "FORM-22049"
TIMEOUT = 30

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def normalize(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = "".join(c if c.isalnum() or c.isspace() else " " for c in text)
    return " ".join(text.split())


def title_matches(got):
    exp, got_n = normalize(EXPECTED_TITLE), normalize(got)
    return exp == got_n or exp in got_n or got_n in exp


def year_ok(year):
    # Print-vs-online years can differ by one; accept with a note.
    return year is not None and abs(int(year) - EXPECTED_YEAR) <= 1


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(CROSSREF_URL)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published-print", "published-online", "issued"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(int(dp[0][0]))
        ok = title_matches(title) and any(year_ok(y) for y in years)
        check("crossref title+year", ok, f"title={title!r} years={years}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] crossref — HTTP {e.code}")
            skipped += 1
        else:
            check("crossref fetch", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:  # network error etc. -> SKIP, other provider may confirm
        print(f"[SKIP] crossref — {type(e).__name__}: {e}")
        skipped += 1

    # OpenAlex
    try:
        data = fetch_json(OPENALEX_URL)
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = title_matches(title) and year_ok(year)
        check("openalex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] openalex — HTTP {e.code}")
            skipped += 1
        else:
            check("openalex fetch", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"[SKIP] openalex — {type(e).__name__}: {e}")
        skipped += 1

    check("at least one provider confirms", confirmed >= 1, f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no provider contradicts", failed == 0, f"failed={failed}")


def load_record():
    root = Path(__file__).resolve()
    for parent in root.parents:
        shard = parent / SHARD
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_check():
    rec = load_record()
    check("catalog record found", rec is not None, SHARD)
    if rec is None:
        return

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("criteria demand formal proof or exact numeric verification",
          "Formal proof" in criteria and "zero approximation" in criteria, criteria)
    check("verifier still pending", (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("statement is boilerplate (no pinned target)",
          statement.startswith("Peer-reviewed open frontier"), statement[:80])

    pinning_keys = [k for k in ver if k not in ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")]
    check("verification object has zero pinning keys", pinning_keys == [], f"keys={sorted(ver)}")

    haystack = (statement + " " + criteria).lower()
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
        "model", "dataset", "metric", "bound", "tolerance", "inequality",
        "encoding", "weighting", "threshold", "refutation",
    ]
    found = [t for t in pinning_terms if t in haystack]
    check("statement+criteria name no pinning term", found == [], f"found={found}")

    subject_terms = ["matching", "erdős", "erdos", "concentration"]
    found_subj = [t for t in subject_terms if t in haystack]
    check("statement+criteria name not even the paper's subject terms",
          found_subj == [], f"found={found_subj}")

    # --- Labeled SYNTHETIC fixtures (exact fractions; no claim about the paper) ---
    print("-- SYNTHETIC fixtures (labeled synthetic; exact fractions) --")

    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", not (score >= Fraction(7, 10)))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", not (Fraction(0) >= Fraction(1, 2)))

    # Target-blindness: the literal criterion ("a formal proof exists") cannot
    # distinguish a proof of the intended target from a proof of an unrelated lemma.
    def literal_criterion(proof_of_target, proof_of_unrelated):
        return proof_of_target or proof_of_unrelated

    check("SYNTHETIC intended-target proof passes literal criterion", literal_criterion(True, False))
    check("SYNTHETIC unrelated-lemma proof passes identically (target-blind)", literal_criterion(False, True))
    check("SYNTHETIC no-proof control fails", not literal_criterion(False, False))

    # Weighting rank flip: X=(9,1), Y=(5,5) under weights (9,1) vs (1,9).
    def weighted(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC rank flip under weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50 and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip under weighting (1,9): X=18 < Y=50",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50 and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    parser = argparse.ArgumentParser(description="FORM-22049 spec-audit artifact")
    parser.add_argument("--offline", action="store_true", help="catalog checks + synthetic fixtures only")
    args = parser.parse_args()

    if args.offline:
        offline_check()
    else:
        live_check()

    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failed: {', '.join(FAILURES)})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
