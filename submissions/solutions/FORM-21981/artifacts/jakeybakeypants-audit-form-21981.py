#!/usr/bin/env python3
"""Audit artifact for FORM-21981 (Unsolved Science spec audit).

Problem: "ChatGPT for (Finance) research: The Bananarama Conjecture"
(DOI 10.1016/j.frl.2023.103662, Finance Research Letters, 2023).

Modes:
  live (default): Crossref + OpenAlex identity checks for the DOI.
  --offline:      exact catalog checks + labeled SYNTHETIC fixture.
                  No network. Proves the tier1_formal criterion as
                  written admits opposite verdicts for one submission.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.frl.2023.103662"
EXPECTED_TITLE = "ChatGPT for (Finance) research: The Bananarama Conjecture"
EXPECTED_YEAR = 2023
PROBLEM_ID = "FORM-21981"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-UnsolvedScience/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    ok = True
    cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
    cr_title = (cr.get("title") or [""])[0]
    issued = (cr.get("issued") or {}).get("date-parts", [[None]])[0][0]
    container = (cr.get("container-title") or [""])[0]
    checks = [
        ("Crossref title match", cr_title == EXPECTED_TITLE),
        ("Crossref year == 2023", issued == EXPECTED_YEAR),
        ("Crossref type journal-article", cr.get("type") == "journal-article"),
        ("Crossref container Finance Research Letters", container == "Finance Research Letters"),
    ]
    oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    checks += [
        ("OpenAlex title match", oa.get("title") == EXPECTED_TITLE),
        ("OpenAlex year == 2023", oa.get("publication_year") == EXPECTED_YEAR),
        ("Crossref/OpenAlex titles agree", cr_title == oa.get("title")),
    ]
    for name, passed in checks:
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        ok = ok and passed
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def load_entry():
    here = Path(__file__).resolve()
    # submissions/solutions/FORM-21981/artifacts/<this> -> repo root is 4 up
    root = here.parents[4]
    shard = root / "web/data/shards/formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline():
    ok = True
    e = load_entry()
    ver = e.get("verification") or {}
    statement = (e.get("statement") or "").lower()
    criteria = (ver.get("criteria") or "").lower()
    blob = statement + " " + criteria

    def check(name, passed):
        nonlocal ok
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        ok = ok and bool(passed)

    check("catalog title is the Bananarama Conjecture paper",
          e.get("title") == EXPECTED_TITLE)
    check("status open", e.get("status") == "open")
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21981")
    check("criteria demand formal proof", "formal proof" in criteria)
    # No pinning content: statement+criteria name no theorem, definition,
    # dataset, metric, market, model, or numeric target.
    pinning = ["theorem", "definition", "dataset", "metric", "benchmark task",
               "lean statement", "coq statement", "hypothesis", "sample",
               "regression", "portfolio", "return series", "accuracy"]
    present = [w for w in pinning if w in blob]
    check(f"no pinning terms in statement+criteria (found: {present})", present == [])
    check("statement is boilerplate frontier text",
          "peer-reviewed open frontier" in statement)

    # SYNTHETIC fixture (labeled synthetic; not a claim about the paper):
    # One fixed submission S with exact score 3/5. Under an unstated weak
    # exact-verification bar (1/2) it passes; under an unstated strong bar
    # (7/10) it fails. The catalog names no bar, so both readings are
    # compatible with the criterion as written -> opposite verdicts.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    passes_weak = score >= weak_bar
    passes_strong = score >= strong_bar
    check("SYNTHETIC fixture: same submission passes weak bar, fails strong bar",
          passes_weak and not passes_strong)

    # Second exact fixture: two formal-proof-shaped claims, neither pinned
    # to a named theorem, both satisfy the text of the criterion.
    def passes_as_written(has_formal_proof, names_theorem):
        # Criterion text requires only "Formal proof ... or exact
        # verification"; it never requires naming the target theorem.
        return bool(has_formal_proof)

    claim_a = passes_as_written(True, False)   # proof of an unrelated lemma
    claim_b = passes_as_written(True, True)    # proof of the intended target
    control = passes_as_written(False, False)  # no proof at all
    check("SYNTHETIC fixture: criterion is target-blind (A and B pass, control fails)",
          claim_a and claim_b and not control)

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv[1:] else live())
