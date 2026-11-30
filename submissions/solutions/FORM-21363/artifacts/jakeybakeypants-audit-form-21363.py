#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21363 (Unsolved Science).

Problem: FORM-21363 -- "Mathematical deep learning for pose and binding
affinity prediction and ranking in D3R Grand Challenges" (2018,
DOI 10.1007/s10822-018-0146-6).

Audit claim (from the catalog record itself): the entry is graded
tier1_formal / exact_numeric_verifier with criteria "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation", yet the statement is boilerplate, the verifier is
pending (verifiers/pending/form-21363), and neither statement nor
criteria names any theorem, model, dataset, metric, bound, tolerance,
or encoding. The acceptance criterion is therefore target-blind and
admits opposite verdicts under unstated bars.

Modes:
  live (default): verify the source identity (title + year) for the DOI
    via Crossref and OpenAlex. At least one provider must confirm;
    HTTP 429/404 or network errors are treated as SKIP for that provider.
  --offline: catalog checks against web/data/shards/formal-sciences.json
    plus labeled SYNTHETIC exact-fraction fixtures demonstrating opposite
    verdicts under unstated bars.

All fixtures below are SYNTHETIC (invented numbers, labeled as such) and
make no claim about the paper's subject matter (deep learning for pose /
binding-affinity prediction). They only exercise the *wording* of the
catalog acceptance criteria.

Limitations: this artifact audits the catalog specification only. It does
not evaluate the source paper's methods or results, does not run any
model, and does not check any D3R data. Live mode depends on the public
Crossref/OpenAlex APIs being reachable.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s10822-018-0146-6"
EXPECTED_TITLE = (
    "Mathematical deep learning for pose and binding affinity "
    "prediction and ranking in D3R Grand Challenges"
)
EXPECTED_YEAR = 2018
PROBLEM_ID = "FORM-21363"

# Terms that would pin the acceptance criterion to a concrete target.
PINNING_TERMS = [
    "theorem", "lemma", "conjecture", "definition", "hypothesis",
    "dataset", "metric", "bound", "tolerance", "encoding", "refutation",
    "rmsd", "pearson", "kendall", "spearman", "d3r", "pose", "affinity",
    "ranking", "neural", "baseline", "threshold", "training set",
    "test set",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def titles_match(a, b):
    na, nb = normalize_title(a), normalize_title(b)
    if not na or not nb:
        return False
    if na in nb or nb in na:
        return True
    ta, tb = set(na.split()), set(nb.split())
    jaccard = len(ta & tb) / max(1, len(ta | tb))
    return jaccard >= 0.8


def year_ok(year):
    # Accept exact year; tolerate print-vs-online off-by-one with a note.
    return year == EXPECTED_YEAR or abs(year - EXPECTED_YEAR) == 1


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0

    # --- Crossref ---
    try:
        data = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(DOI, safe='')}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        year = None
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok = titles_match(title, EXPECTED_TITLE) and year is not None and year_ok(year)
        check("crossref title+year", ok, f"title={title!r} year={year}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] crossref -- HTTP {e.code}")
    except Exception as e:  # network, parse, etc.
        print(f"[SKIP] crossref -- {type(e).__name__}: {e}")

    # --- OpenAlex ---
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        ok = titles_match(title, EXPECTED_TITLE) and year is not None and year_ok(year)
        check("openalex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] openalex -- HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] openalex -- {type(e).__name__}: {e}")

    check("at least one provider confirms source identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


def load_catalog_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_catalog_record()
    if not check("catalog record present", rec is not None):
        return
    check("status open", rec.get("status") == "open", f"status={rec.get('status')}")
    check("title matches expected source",
          titles_match(rec.get("title", ""), EXPECTED_TITLE), rec.get("title", ""))
    check("publication year 2018", rec.get("publication_year") == EXPECTED_YEAR,
          f"year={rec.get('publication_year')}")
    src_urls = [s.get("url", "") for s in rec.get("sources", [])]
    check("source URL carries the DOI", any(DOI in u for u in src_urls), str(src_urls))

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/form-21363",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    check("criteria demand formal proof",
          "Formal proof" in criteria, criteria[:80])

    statement = rec.get("statement", "")
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"), statement[:80])

    pinning_keys = {"theorem", "statement_of_target", "model", "dataset",
                    "metric", "bound", "tolerance", "encoding", "target"}
    present_keys = pinning_keys & set(ver.keys())
    check("verification object has zero pinning keys", not present_keys,
          f"keys={sorted(ver.keys())}")

    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", not found,
          f"found={found}")


def synthetic_fixtures():
    print("-- SYNTHETIC fixtures (invented numbers; no claim about the paper) --")

    # 1) One unstated numeric bar, opposite verdicts for the same score.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= lenient)
    check("SYNTHETIC score 3/5 fails bar 7/10", score < strict)
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)

    # 2) Target-blind literal criterion: "Formal proof (Lean 4 / Coq) ...
    #    submitted via reproducible PR" names no target, so a proof of an
    #    unrelated lemma satisfies the literal wording exactly as a proof
    #    of any intended target would.
    def literal_criterion(proof_present, proof_target):
        return bool(proof_present)  # target is never consulted: none is named

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion(True, "unrelated lemma"))
    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion(True, "intended target"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(False, "intended target"))

    # 3) Rank flip under unstated weighting of two sub-scores.
    #    X = (9, 1), Y = (5, 5); weights (9,1): X=82 > Y=50;
    #    weights (1,9): X=18 < Y=50.
    def weighted(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    if "--offline" in sys.argv:
        print("== offline mode: catalog checks + SYNTHETIC fixtures ==")
        catalog_checks()
        synthetic_fixtures()
    else:
        print("== live mode: Crossref + OpenAlex source check ==")
        live_checks()

    overall = all(ok for _, ok in RESULTS) and bool(RESULTS)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
