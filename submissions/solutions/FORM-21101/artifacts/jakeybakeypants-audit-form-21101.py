#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21101.

Live mode: verifies the source paper identity via OpenAlex (W2991009894).
The work has no DOI on record, so Crossref is treated as SKIP; at least one
provider must confirm title + year.

Offline mode (--offline): exact tests against the catalog entry plus
labeled SYNTHETIC fixtures demonstrating that the acceptance criteria admit
opposite verdicts for the same submission, because the entry pins no proof
target even though its title bundles three distinct conjectures
(Riemann Hypothesis, Polignac's conjecture, Twin Prime conjecture).

Standard library only. No mathematical claim about any conjecture is made.
"""

import json
import sys
import urllib.request
from fractions import Fraction

OPENALEX_ID = "W2991009894"
EXPECTED_TITLE = (
    "Rigorous Proofs for Open Problems Riemann Hypothesis, "
    "Polignac's and Twin Prime Conjectures"
)
EXPECTED_YEAR = 2019


def norm(s):
    return " ".join((s or "").lower().replace("\u2019", "'").split())


def live_check():
    ok = True
    confirmed = 0
    # OpenAlex
    try:
        req = urllib.request.Request(
            f"https://api.openalex.org/works/{OPENALEX_ID}",
            headers={"User-Agent": "unsolved-science-spec-audit/1.0"},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            w = json.loads(r.read().decode("utf-8"))
        title_ok = norm(w.get("title")) == norm(EXPECTED_TITLE)
        year_ok = w.get("publication_year") == EXPECTED_YEAR
        print(f"OpenAlex title match: {'PASS' if title_ok else 'FAIL'}")
        print(f"OpenAlex year {EXPECTED_YEAR}: {'PASS' if year_ok else 'FAIL'}")
        print(f"OpenAlex type: {w.get('type')}, doi: {w.get('doi')}, "
              f"cited_by: {w.get('cited_by_count')}")
        if title_ok and year_ok:
            confirmed += 1
        else:
            ok = False
    except Exception as e:  # noqa: BLE001
        print(f"OpenAlex check error (SKIP): {e}")
    # Crossref: no DOI on record for this work -> SKIP by design.
    print("Crossref: SKIP (no DOI on record for W2991009894)")
    if confirmed < 1:
        print("No provider confirmed the source identity.")
        ok = False
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def offline_check():
    ok = True

    def check(label, cond):
        nonlocal ok
        print(f"{label}: {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    # --- Catalog entry checks (read the shard from this worktree) ---
    with open("web/data/shards/formal-sciences.json", encoding="utf-8") as f:
        data = json.load(f)
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    entry = next(it for it in items if it.get("id") == "FORM-21101")
    ver = entry.get("verification") or {}
    check("catalog tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("catalog adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier")
    check("catalog verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-21101")
    pinning_keys = {"theorem", "statement", "target", "conjecture",
                    "proof_system", "encoding", "tolerance", "dataset",
                    "metric", "hypothesis", "assumptions", "bound"}
    check("verification object has zero pinning keys",
          not (set(ver) & pinning_keys))
    stmt = entry.get("statement") or ""
    check("statement is boilerplate (no conjecture statement pinned)",
          "Peer-reviewed open frontier" in stmt)
    text = (stmt + " " + (ver.get("criteria") or "")).lower()
    pinning_terms = ["riemann", "polignac", "twin prime", "zeta",
                     "theorem", "lemma", "definition", "assumption",
                     "tolerance", "dataset", "metric", "bound"]
    check("statement+criteria name no pinning term",
          not any(t in text for t in pinning_terms))
    title = entry.get("title") or ""
    check("title bundles three distinct conjectures",
          all(t in title for t in
              ("Riemann Hypothesis", "Polignac", "Twin Prime")))

    # --- SYNTHETIC fixtures (labeled synthetic; exact rationals) ---
    # The criteria demand "Formal proof (Lean 4 / Coq) or exact
    # algebraic/numeric verification with zero approximation" but pin
    # no target. Two readings of the same criteria:
    #   ANY:  a formal proof of any one bundled conjecture passes.
    #   ALL:  formal proofs of all three bundled conjectures required.
    # The same submission gets opposite verdicts under the two readings.
    def verdict(proved, reading):
        need = 1 if reading == "ANY" else 3
        return len(proved) >= need

    one = {"Twin Prime"}            # SYNTHETIC: one of three proved
    three = {"Riemann Hypothesis", "Polignac", "Twin Prime"}
    none = set()
    check("SYNTHETIC one-conjecture proof passes ANY reading",
          verdict(one, "ANY") is True)
    check("SYNTHETIC one-conjecture proof fails ALL reading",
          verdict(one, "ALL") is False)
    check("SYNTHETIC three-conjecture proof passes both readings",
          verdict(three, "ANY") and verdict(three, "ALL"))
    check("SYNTHETIC no-proof submission fails both readings",
          not verdict(none, "ANY") and not verdict(none, "ALL"))

    # Target-blindness: with no target pinned, the literal criterion
    # "a formal proof was submitted" cannot distinguish a proof of an
    # unrelated lemma from a proof of a named conjecture.
    def literal_criterion(proof_of):
        return proof_of is not None  # any formal proof artifact present

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion("1+1=2") is True)
    check("SYNTHETIC named-conjecture proof passes literal criterion",
          literal_criterion("Twin Prime") is True)
    check("SYNTHETIC no proof fails literal criterion",
          literal_criterion(None) is False)

    # Exact-fraction bar flip: "zero approximation" with no stated
    # tolerance admits both a strict exact-equality bar and a lenient
    # approximate bar; the same numeric evidence flips verdicts.
    evidence = Fraction(3, 5)       # SYNTHETIC agreement score
    check("SYNTHETIC score 3/5 passes lenient bar 1/2",
          evidence >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails strict bar 7/10",
          evidence < Fraction(7, 10))
    control = Fraction(4, 5)
    check("SYNTHETIC control 4/5 passes both bars",
          control >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC zero fails both bars",
          Fraction(0) < Fraction(1, 2))

    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline_check())
    sys.exit(live_check())
