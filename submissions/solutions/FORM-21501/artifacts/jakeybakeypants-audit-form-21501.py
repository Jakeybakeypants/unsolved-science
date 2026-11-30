#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21501 (Unsolved Science).

Source: "From Pursuit of the Universal AGI Architecture to Systematic
Approach to Heterogeneous AGI (SAGI): Addressing Alignment, Energy & AGI
Grand Challenges" (2024), DOI 10.1142/s1793351x24300073.

Live mode: verifies bibliographic identity via Crossref + OpenAlex.
Offline mode (--offline): exact catalog-text checks + a labeled SYNTHETIC
fixture proving the tier1_formal criterion as written admits opposite
verdicts for the same submission. The synthetic fixture proves nothing
about AGI architectures; it proves only that the acceptance criterion is
target-blind. Python 3.12 standard library only, deterministic.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1142/s1793351x24300073"
EXPECTED_YEAR = 2024
TITLE_NEEDLE = "heterogeneous agi"
PROBLEM_ID = "FORM-21501"


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live():
    ok = True
    # Crossref
    try:
        cr = http_json(f"https://api.crossref.org/works/{DOI}")
        msg = cr.get("message", {})
        title = " ".join(msg.get("title", [""])).strip()
        year = None
        for k in ("issued", "published-print", "published-online", "created"):
            dp = msg.get(k, {}).get("date-parts", [[None]])
            if dp and dp[0] and dp[0][0]:
                year = dp[0][0]
                break
        t_ok = TITLE_NEEDLE in title.lower()
        y_ok = year == EXPECTED_YEAR
        print(f"Crossref title: {title!r} year={year} title_ok={t_ok} year_ok={y_ok}")
        ok = ok and t_ok and y_ok
    except Exception as e:
        print(f"Crossref FAIL: {e}")
        ok = False
    # OpenAlex
    try:
        oa = http_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = oa.get("title") or oa.get("display_name") or ""
        year = oa.get("publication_year")
        t_ok = TITLE_NEEDLE in title.lower()
        y_ok = year == EXPECTED_YEAR
        print(f"OpenAlex title: {title!r} year={year} title_ok={t_ok} year_ok={y_ok}")
        ok = ok and t_ok and y_ok
    except Exception as e:
        print(f"OpenAlex FAIL: {e}")
        ok = False
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def find_catalog_entry():
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline():
    ok = True
    entry = find_catalog_entry()
    if entry is None:
        print("FAIL: catalog entry FORM-21501 not found")
        print("OVERALL: FAIL")
        return 1
    ver = entry.get("verification", {})
    criteria = ver.get("criteria", "")
    statement = entry.get("statement", "")
    text = (statement + " " + criteria).lower()
    checks = []
    checks.append(("status open", entry.get("status") == "open"))
    checks.append(("tier tier1_formal", ver.get("tier") == "tier1_formal"))
    checks.append(("adapter exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier"))
    checks.append(("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21501"))
    checks.append(("criteria mention Formal proof", "formal proof" in criteria.lower()))
    # No theorem/definition/dataset/metric is named in statement+criteria.
    for term in ("theorem", "lemma", "definition", "dataset", "metric", "energy budget", "joules", "watts", "alignment test"):
        checks.append((f"no '{term}' named", term not in text))
    for name, passed in checks:
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        ok = ok and passed

    # SYNTHETIC fixture (labeled synthetic; proves criterion ambiguity only).
    # Same synthetic submission S: 1 Lean file, 0 catalog-named theorems.
    lean_files = 1
    named_theorems = 0
    # Reading A (any formal-proof file counts): PASS.
    pass_a = lean_files >= 1
    # Reading B (proof must prove a catalog-named theorem): FAIL, since none named.
    pass_b = named_theorems >= 1 and lean_files >= 1
    flip = pass_a != pass_b
    print(f"SYNTHETIC fixture: lean_files={lean_files} named_theorems={named_theorems} pass_readingA={pass_a} pass_readingB={pass_b} opposite_verdicts={flip}")
    ok = ok and flip
    # Exact energy-flip illustration (synthetic integers): same system uses
    # 90 units; passes a 100-unit budget, fails a 80-unit budget. No budget
    # is named in the catalog, so both readings are admissible as written.
    energy = Fraction(90, 1)
    pass_loose = energy <= Fraction(100, 1)
    pass_strict = energy <= Fraction(80, 1)
    print(f"SYNTHETIC energy: use={energy} loose_budget_100={pass_loose} strict_budget_80={pass_strict} flip={pass_loose != pass_strict}")
    ok = ok and (pass_loose != pass_strict)
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline())
    sys.exit(live())
