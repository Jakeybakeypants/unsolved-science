#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22077 (Unsolved Science).

Problem: FORM-22077 -- "The Gross-Prasad conjecture and local theta
correspondence" (2016, DOI 10.1007/s00222-016-0662-8).

Audit angle (catalog entry only; no claim about the source paper's
mathematics): the catalog grades this entry tier1_formal /
exact_numeric_verifier, demanding "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation", yet the entry's
statement is boilerplate, its verifier is verifiers/pending/form-22077, and
statement+criteria pin no theorem/conjecture statement, definitions or
conventions, proof system/encoding, model, dataset, metric, bound,
tolerance, or weighting. The literal criteria are therefore target-blind:
any formal proof (including one of an unrelated lemma) satisfies them, and
the numeric disjunct yields opposite verdicts under unstated bars.

Modes:
  live (default): verify the source identity (exact title + year 2016)
      via Crossref and OpenAlex. HTTP 429/404 count as SKIP; at least one
      provider must confirm.
  --offline: catalog-record checks plus SYNTHETIC exact-fraction fixtures
      (all fixtures are synthetic and labeled as such) proving opposite
      verdicts under unstated bars, target-blindness, and a weighting
      rank flip.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22077"
DOI = "10.1007/s00222-016-0662-8"
EXPECTED_TITLE = "The Gross–Prasad conjecture and local theta correspondence"
EXPECTED_YEAR = 2016
SHARD_REL = Path("web/data/shards/formal-sciences.json")

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def normalize_title(text):
    if not text:
        return ""
    for dash in ("–", "—", "−", "‐"):
        text = text.replace(dash, "-")
    return " ".join(text.casefold().split()).strip(" .")


def repo_root():
    # .../submissions/solutions/FORM-22077/artifacts/<this file>
    return Path(__file__).resolve().parents[4]


def load_record():
    shard = repo_root() / SHARD_REL
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    enc = urllib.parse.quote(DOI, safe="")
    confirmed = skipped = failed = 0

    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{enc}").get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "issued", "published-print", "published-online", "created"):
            val = msg.get(key)
            if isinstance(val, dict):
                parts = val.get("date-parts") or [[None]]
                if parts and parts[0] and parts[0][0]:
                    years.append(parts[0][0])
        ok = normalize_title(title) == normalize_title(EXPECTED_TITLE) and EXPECTED_YEAR in years
        if check("live/crossref exact title + year", ok, f"title={title!r} years={years}"):
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"SKIP  live/crossref (HTTP {exc.code})")
            skipped += 1
        else:
            check("live/crossref exact title + year", False, f"HTTP {exc.code}")
            failed += 1
    except Exception as exc:  # network error etc.: treat as skip, require other provider
        print(f"SKIP  live/crossref ({type(exc).__name__}: {exc})")
        skipped += 1

    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/doi:{enc}")
        title = work.get("title") or work.get("display_name") or ""
        year = work.get("publication_year")
        ok = normalize_title(title) == normalize_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        if check("live/openalex exact title + year", ok, f"title={title!r} year={year} id={work.get('id')}"):
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"SKIP  live/openalex (HTTP {exc.code})")
            skipped += 1
        else:
            check("live/openalex exact title + year", False, f"HTTP {exc.code}")
            failed += 1
    except Exception as exc:
        print(f"SKIP  live/openalex ({type(exc).__name__}: {exc})")
        skipped += 1

    check("live/at least one provider confirms", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
SUBJECT_TERMS = ["gross", "prasad", "theta", "correspondence", "representation", "unitary"]


def catalog_checks():
    rec = load_record()
    if not check("catalog/record found", rec is not None):
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("catalog/tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("catalog/adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("catalog/verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22077", str(ver.get("verifier_repo")))
    check("catalog/criteria demand formal proof or exact verification",
          "formal proof" in criteria.casefold() and "zero approximation" in criteria.casefold())
    check("catalog/statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("catalog/verification object has zero pinning keys",
          set(ver.keys()) <= allowed_keys, f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).casefold()
    present = [t for t in PINNING_TERMS if t in text]
    check("catalog/no pinning term in statement+criteria", present == [], f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("catalog/no subject term in statement+criteria", subj == [], f"present={subj}")
    check("catalog/entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("catalog/title and year on record",
          normalize_title(rec.get("title")) == normalize_title(EXPECTED_TITLE)
          and rec.get("publication_year") == EXPECTED_YEAR)


def synthetic_checks():
    print("NOTE: all fixtures below are SYNTHETIC (exact fractions, invented scores).")

    # Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    check("synthetic/score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("synthetic/score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("synthetic/control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic/control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness of the literal formal-proof criterion: the entry
    # pins no statement, so "a formal proof exists" cannot distinguish a
    # proof of the intended target from a proof of an unrelated lemma.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    intended = literal_criterion(True)    # proof of the (unpinned) intended target
    unrelated = literal_criterion(True)   # proof of an unrelated lemma
    check("synthetic/unrelated-lemma proof passes identically (target-blind)",
          intended == unrelated == True)
    check("synthetic/no-proof control fails", literal_criterion(False) == False)

    # Rank flip across unstated metric weightings.
    x, y = (9, 1), (5, 5)

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    check("synthetic/weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("synthetic/weighting (1,9): X=18 < Y=50 (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main(argv):
    offline = "--offline" in argv
    if offline:
        catalog_checks()
        synthetic_checks()
    else:
        catalog_checks()
        live_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
