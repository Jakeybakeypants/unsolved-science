#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21463 (Unsolved Science).

Catalog entry under audit:
  PHYS-21463 "Wormholes, emergent gauge fields, and the weak gravity
  conjecture" (2016, DOI 10.1007/jhep01(2016)122), graded tier1_formal /
  exact_numeric_verifier with verifier verifiers/pending/phys-21463.

This artifact makes NO claim about the source paper's subject matter. It
audits the catalog entry only: the entry demands a formal proof (Lean 4 /
Coq) or exact algebraic/numeric verification with zero approximation, but
pins no statement, definitions/conventions, proof system/encoding, or
numeric target, so the literal criteria are target-blind and admit
opposite verdicts under unstated bars.

Modes:
  (default)  Live source check: verify the DOI's title/year via Crossref
             and OpenAlex. Requires >=1 provider to confirm; HTTP
             429/404 from a provider is treated as SKIP.
  --offline  Catalog checks against the repo shard record plus labeled
             SYNTHETIC exact-fraction fixtures proving the verdict flips.

Exit code 0 and "OVERALL: PASS" on success; exit 1 otherwise.
Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21463"
DOI = "10.1007/jhep01(2016)122"
EXPECTED_TITLE = "Wormholes, emergent gauge fields, and the weak gravity conjecture"
EXPECTED_YEAR = 2016

# Terms that would pin a formalizable target if the entry named them.
# (The boilerplate word "formalization" in "anti-loophole formalization"
# pins nothing and is deliberately excluded.)
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "proof system", "pass bar",
]
# Keys that would pin the target inside the verification object.
PINNING_KEYS = {
    "theorem", "statement", "target", "dataset", "metric", "bound",
    "tolerance", "encoding", "proof_system", "pass_bar", "seed",
    "baseline", "weighting", "definitions",
}


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t.lower())).strip()


def find_shard():
    """Locate web/data/shards/physical-sciences.json walking up from cwd
    and from this file's directory."""
    starts = [Path.cwd(), Path(__file__).resolve().parent]
    for start in starts:
        for parent in [start, *start.parents]:
            candidate = parent / "web" / "data" / "shards" / "physical-sciences.json"
            if candidate.is_file():
                return candidate
    return None


def catalog_checks():
    results = []
    shard = find_shard()
    if shard is None:
        return [("shard file located", False)]
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        return [("record PHYS-21463 present in shard", False)]
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    results.append(("tier is tier1_formal", v.get("tier") == "tier1_formal"))
    results.append(("adapter is exact_numeric_verifier",
                    v.get("adapter") == "exact_numeric_verifier"))
    results.append(("verifier is pending",
                    v.get("verifier_repo") == "verifiers/pending/phys-21463"))
    results.append(("criteria demand formal proof",
                    "formal proof" in criteria.lower()))
    results.append(("criteria demand zero approximation",
                    "zero approximation" in criteria.lower()))
    results.append(("statement is boilerplate",
                    statement.startswith("Peer-reviewed open frontier")))
    results.append(("verification object has zero pinning keys",
                    not (set(v.keys()) & PINNING_KEYS)))
    missing = [t for t in PINNING_TERMS
               if not re.search(r"\b" + re.escape(t) + r"\b", text)]
    results.append(("statement+criteria name no pinning term",
                    len(missing) == len(PINNING_TERMS)))
    results.append(("status is open", rec.get("status") == "open"))
    results.append(("publication_year is 2016",
                    rec.get("publication_year") == EXPECTED_YEAR))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    results.append(("source URL carries the DOI", DOI in src))
    results.append(("entry flags spec_audit needed",
                    rec.get("spec_audit") == "community_audit_needed"))
    return results


def synthetic_fixtures():
    """Labeled SYNTHETIC fixtures (exact fractions). These prove that the
    unpinned criteria admit opposite verdicts; they say nothing about the
    source paper."""
    results = []

    def passes(score, bar):
        return score >= bar

    # 1. Same numeric score, opposite verdicts under unstated bars.
    s = Fraction(3, 5)
    results.append(("SYNTHETIC score 3/5 passes bar 1/2", passes(s, Fraction(1, 2))))
    results.append(("SYNTHETIC score 3/5 fails bar 7/10", not passes(s, Fraction(7, 10))))
    # Controls.
    results.append(("SYNTHETIC control 4/5 passes both bars",
                    passes(Fraction(4, 5), Fraction(1, 2)) and passes(Fraction(4, 5), Fraction(7, 10))))
    results.append(("SYNTHETIC control 0 fails both bars",
                    not passes(Fraction(0), Fraction(1, 2)) and not passes(Fraction(0), Fraction(7, 10))))

    # 2. Target-blindness: the literal criteria accept ANY formal proof
    #    because no target statement is pinned.
    def literal_formal_pass(proof):
        return bool(proof.get("formal_proof_submitted"))

    intended = {"formal_proof_submitted": True, "proves_pinned_target": True}
    unrelated = {"formal_proof_submitted": True, "proves_pinned_target": False}
    no_proof = {"formal_proof_submitted": False, "proves_pinned_target": False}
    results.append(("SYNTHETIC intended-target proof passes literal criteria",
                    literal_formal_pass(intended)))
    results.append(("SYNTHETIC unrelated-lemma proof passes literal criteria (target-blind)",
                    literal_formal_pass(unrelated)))
    results.append(("SYNTHETIC no-proof control fails literal criteria",
                    not literal_formal_pass(no_proof)))

    # 3. Rank flip under unstated weighting of two subscores.
    def weighted(x, y, w):
        return w[0] * x + w[1] * y

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(5, 10), Fraction(5, 10))
    w1, w2 = (9, 1), (1, 9)
    results.append(("SYNTHETIC X outranks Y under weighting (9,1): 82>50",
                    weighted(*x, w1) == Fraction(82, 10) and weighted(*y, w1) == Fraction(50, 10)
                    and weighted(*x, w1) > weighted(*y, w1)))
    results.append(("SYNTHETIC X underranks Y under weighting (1,9): 18<50",
                    weighted(*x, w2) == Fraction(18, 10) and weighted(*y, w2) == Fraction(50, 10)
                    and weighted(*x, w2) < weighted(*y, w2)))
    return results


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    """Return (results, confirmed, failed, skipped)."""
    results = []
    confirmed = failed = skipped = 0
    enc = urllib.parse.quote(DOI, safe="")

    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{enc}")["message"]
        titles = msg.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        ok = title_ok and year_ok
        results.append((f"Crossref title+year match (years={years})", ok))
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            results.append((f"Crossref SKIP (HTTP {e.code})", True))
            skipped += 1
        else:
            results.append((f"Crossref failed (HTTP {e.code})", False))
            failed += 1
    except Exception as e:  # network errors etc.
        results.append((f"Crossref SKIP ({type(e).__name__})", True))
        skipped += 1

    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/doi:{enc}")
        title_ok = norm_title(work.get("title") or work.get("display_name") or "") == norm_title(EXPECTED_TITLE)
        year = work.get("publication_year")
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        ok = title_ok and year_ok
        results.append((f"OpenAlex title+year match (year={year})", ok))
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            results.append((f"OpenAlex SKIP (HTTP {e.code})", True))
            skipped += 1
        else:
            results.append((f"OpenAlex failed (HTTP {e.code})", False))
            failed += 1
    except Exception as e:
        results.append((f"OpenAlex SKIP ({type(e).__name__})", True))
        skipped += 1

    return results, confirmed, failed, skipped


def main(argv):
    if "--offline" in argv:
        results = catalog_checks() + synthetic_fixtures()
        ok = all(passed for _, passed in results)
        for name, passed in results:
            print(f"{'PASS' if passed else 'FAIL'}  {name}")
        print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(p for _, p in results)}/{len(results)} checks)")
        return 0 if ok else 1

    results, confirmed, failed, skipped = live_checks()
    for name, passed in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, failed={failed}, skipped={skipped})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
