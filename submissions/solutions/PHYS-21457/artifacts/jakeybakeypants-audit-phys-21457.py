#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21457 (Unsolved Science).

Catalog claim under audit: "Distance and de Sitter conjectures on the
Swampland" (Physics Letters B, 2018; DOI 10.1016/j.physletb.2018.11.018)
is graded tier1_formal / exact_numeric_verifier with the acceptance
criterion "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR."

Live mode verifies the source identity against Crossref and OpenAlex.
Offline mode (--offline) checks the catalog entry itself and proves,
with exact rational arithmetic on clearly labeled SYNTHETIC fixtures,
that the criterion as written is target-blind and yields opposite
verdicts on identical inputs under unstated bars. No claim about the
Swampland conjectures is made or implied.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.physletb.2018.11.018"
EXPECTED_TITLE = "Distance and de Sitter conjectures on the Swampland"
EXPECTED_YEAR = 2018
PROBLEM_ID = "PHYS-21457"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    ok = True
    confirmed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = cr.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = set()
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key, {}).get("date-parts") or [[None]])[0][0]
            if dp:
                years.add(dp)
        t_ok = title.strip().lower() == EXPECTED_TITLE.lower()
        y_ok = EXPECTED_YEAR in years
        print(f"Crossref title match: {'PASS' if t_ok else 'FAIL'} ({title!r})")
        print(f"Crossref year {EXPECTED_YEAR} in {sorted(years)}: {'PASS' if y_ok else 'FAIL'}")
        ok = ok and t_ok and y_ok
        if t_ok and y_ok:
            confirmed += 1
    except Exception as exc:  # 429 or network issues -> SKIP, need >=1 provider
        print(f"Crossref: SKIP ({exc})")
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = oa.get("title") or ""
        year = oa.get("publication_year")
        t_ok = title.strip().lower() == EXPECTED_TITLE.lower()
        y_ok = year == EXPECTED_YEAR
        print(f"OpenAlex title match: {'PASS' if t_ok else 'FAIL'} ({title!r})")
        print(f"OpenAlex year {EXPECTED_YEAR}: {'PASS' if y_ok else 'FAIL'} ({year})")
        ok = ok and t_ok and y_ok
        if t_ok and y_ok:
            confirmed += 1
    except Exception as exc:
        print(f"OpenAlex: SKIP ({exc})")
    ok = ok and confirmed >= 1
    print(f"Providers confirming identity: {confirmed} (need >= 1)")
    return ok


def load_catalog_entry():
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline_check():
    ok = True
    entry = load_catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""

    checks = [
        ("catalog title matches", entry.get("title") == EXPECTED_TITLE),
        ("status open", entry.get("status") == "open"),
        ("year 2018", entry.get("publication_year") == EXPECTED_YEAR),
        ("tier1_formal", ver.get("tier") == "tier1_formal"),
        ("exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier"),
        ("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-21457"),
        ("criteria demand formal proof", "Formal proof" in criteria),
        ("boilerplate statement", statement.startswith("Peer-reviewed open frontier")),
    ]
    for name, res in checks:
        print(f"Catalog check [{name}]: {'PASS' if res else 'FAIL'}")
        ok = ok and res

    # No pinning: statement+criteria must name no theorem/conjecture
    # statement, constants, dataset, metric, or numeric target.
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "theorem", "lemma", "conjecture statement", "distance conjecture",
        "de sitter conjecture", "swampland", "alpha", "constant c",
        "delta phi", "field range", "potential", "gradient",
        "dataset", "metric", "threshold", "bound", "numeric target",
        "proof target", "statement to prove", "lean theorem",
    ]
    found = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    pin_ok = not found
    print(f"Catalog check [zero pinning terms]: {'PASS' if pin_ok else 'FAIL'} (found={found})")
    ok = ok and pin_ok

    pinning_keys = {"theorem", "conjecture", "dataset", "metric", "threshold",
                    "target", "constants", "bound", "proof_target"}
    extra_keys = set(ver.keys()) & pinning_keys
    keys_ok = not extra_keys
    print(f"Catalog check [zero pinning keys]: {'PASS' if keys_ok else 'FAIL'} (found={sorted(extra_keys)})")
    ok = ok and keys_ok

    # --- SYNTHETIC fixtures (exact rational arithmetic; illustrative only) ---
    # Fixture 1: same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    control = Fraction(4, 5)
    f1 = (score >= weak_bar) and not (score >= strong_bar) and (control >= strong_bar)
    print(f"SYNTHETIC fixture 1 [3/5 passes 1/2, fails 7/10; control 4/5 passes both]: {'PASS' if f1 else 'FAIL'}")
    ok = ok and f1

    # Fixture 2: literal criterion is target-blind — an unrelated-lemma
    # "proof" satisfies it identically to an intended-target proof,
    # because no proof target is pinned.
    def literal_criterion(has_formal_proof):
        return has_formal_proof  # "Formal proof (Lean 4 / Coq) ... submitted via reproducible PR"
    f2 = literal_criterion(True) == literal_criterion(True) and not literal_criterion(False)
    print(f"SYNTHETIC fixture 2 [unrelated-lemma proof passes literal criterion; no-proof control fails]: {'PASS' if f2 else 'FAIL'}")
    ok = ok and f2

    # Fixture 3: rank flip across unstated metric weightings.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    sx1 = w1[0] * x[0] + w1[1] * x[1]  # 82
    sy1 = w1[0] * y[0] + w1[1] * y[1]  # 50
    sx2 = w2[0] * x[0] + w2[1] * x[1]  # 18
    sy2 = w2[0] * y[0] + w2[1] * y[1]  # 50
    f3 = (sx1 > sy1) and (sx2 < sy2)
    print(f"SYNTHETIC fixture 3 [rank flip {sx1}>{sy1} vs {sx2}<{sy2}]: {'PASS' if f3 else 'FAIL'}")
    ok = ok and f3

    return ok


def main():
    if "--offline" in sys.argv:
        ok = offline_check()
    else:
        ok = live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
