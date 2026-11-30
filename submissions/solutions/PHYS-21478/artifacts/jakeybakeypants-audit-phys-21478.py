#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21478 (Unsolved Science).

Catalog entry PHYS-21478 grades "A stringy test of the Scalar Weak Gravity
Conjecture" (2018, DOI 10.1016/j.nuclphysb.2018.11.001) as tier1_formal /
exact_numeric_verifier with criteria "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR." and a pending verifier (verifiers/pending/phys-21478).
The entry's statement is boilerplate and pins no statement, definitions /
conventions, proof system / encoding, or numeric target. This audit is about
the catalog entry, NOT about the source paper (a genuine physics paper about
a named conjecture); no claim is made that the paper lacks a target.

Live mode (default): verifies the source identity (title + year) via Crossref
and OpenAlex. Requires >=1 provider to confirm; 429/404/other HTTP errors
are treated as SKIP for that provider.

--offline mode: catalog checks + labeled SYNTHETIC exact-fraction fixtures
showing that the literal criteria give opposite verdicts under unstated bars
(score 3/5 passes bar 1/2, fails bar 7/10; controls; target-blind
unrelated-lemma proof; rank flip across weightings).

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.nuclphysb.2018.11.001"
EXPECTED_TITLE = "A stringy test of the Scalar Weak Gravity Conjecture"
EXPECTED_YEAR = 2018
PROBLEM_ID = "PHYS-21478"

checks = []


def check(name, ok, detail=""):
    checks.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def norm(s):
    return " ".join(str(s).lower().replace("–", "-").replace("—", "-").split())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.invalid)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def crossref_check():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        print(f"[SKIP] Crossref HTTP {e.code} for DOI {DOI}")
        return None
    except Exception as e:
        print(f"[SKIP] Crossref error: {e}")
        return None
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title_ok = bool(titles) and norm(titles[0]) == norm(EXPECTED_TITLE)
    years = []
    for k in ("published", "published-print", "published-online", "issued", "created"):
        dp = (msg.get(k) or {}).get("date-parts") or []
        if dp and dp[0]:
            years.append(dp[0][0])
    year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    print(f"[INFO] Crossref title={titles[0] if titles else None!r} years={years}")
    check("Crossref exact title match", title_ok)
    check("Crossref year within print/online tolerance", year_ok, f"years={years}")
    return title_ok and year_ok


def openalex_check():
    url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        print(f"[SKIP] OpenAlex HTTP {e.code} for DOI {DOI}")
        return None
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")
        return None
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    title_ok = norm(title) == norm(EXPECTED_TITLE)
    year_ok = (year == EXPECTED_YEAR) or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
    print(f"[INFO] OpenAlex id={wid} title={title!r} year={year}")
    check("OpenAlex exact title match", title_ok)
    check("OpenAlex year within print/online tolerance", bool(year_ok), f"year={year}")
    return title_ok and bool(year_ok)


def catalog_record():
    # Locate the shard relative to repo root (artifact lives under
    # submissions/solutions/PHYS-21478/artifacts/).
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            return None
    return None


def catalog_checks():
    rec = catalog_record()
    check("catalog record found", rec is not None)
    if rec is None:
        return
    check("catalog title matches", norm(rec.get("title", "")) == norm(EXPECTED_TITLE))
    check("catalog publication_year == 2018", rec.get("publication_year") == EXPECTED_YEAR)
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog source DOI matches", src == f"https://doi.org/{DOI}", src)
    check("catalog status open", rec.get("status") == "open")
    check("catalog flags spec_audit needed", rec.get("spec_audit") == "community_audit_needed")
    v = rec.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/phys-21478")
    criteria = v.get("criteria", "")
    check("criteria demand formal proof / exact numeric",
          "Formal proof" in criteria and "zero approximation" in criteria)
    check("verification object has no pinning keys",
          set(v.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(v.keys())}")
    statement = rec.get("statement", "")
    check("statement is boilerplate frontier text",
          statement.startswith("Peer-reviewed open frontier"))
    text = (statement + " " + criteria).lower()
    pinning = ["theorem", "conjecture statement", "lemma", "definition", "hypothesis",
               "assumption", "model", "dataset", "metric", "bound", "tolerance",
               "inequality", "encoding", "weighting", "threshold", "refutation",
               "conventions", "proof system"]
    present = [t for t in pinning if t in text]
    check("statement+criteria name no pinning terms", present == [], f"present={present}")
    subject = ["weak gravity", "scalar", "stringy", "swampland", "gravity", "conjecture"]
    # 'conjecture' alone is a subject word; check it is absent from statement+criteria
    present2 = [t for t in subject if t in text]
    check("statement+criteria name no subject terms", present2 == [], f"present={present2}")


def synthetic_fixtures():
    print("[INFO] SYNTHETIC fixtures (exact fractions; illustrative only, no real data)")
    # Opposite verdicts under unstated bars
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", not (score >= Fraction(7, 10)))
    # Controls
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          not (Fraction(0) >= Fraction(1, 2)) and not (Fraction(0) >= Fraction(7, 10)))
    # Target-blindness: literal criterion ("a formal proof exists") cannot
    # distinguish a proof of the intended statement from an unrelated lemma.
    def literal_criterion(has_proof):
        return bool(has_proof)
    check("SYNTHETIC target-blind: intended-target proof passes", literal_criterion(True))
    check("SYNTHETIC target-blind: unrelated-lemma proof passes identically", literal_criterion(True))
    check("SYNTHETIC target-blind: no-proof control fails", not literal_criterion(False))
    # Rank flip across unstated weightings
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)", wavg(X, (9, 1)) > wavg(Y, (9, 1)),
          f"{wavg(X,(9,1))} > {wavg(Y,(9,1))}")
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)", wavg(X, (1, 9)) < wavg(Y, (1, 9)),
          f"{wavg(X,(1,9))} < {wavg(Y,(1,9))}")


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        catalog_checks()
        results = [crossref_check(), openalex_check()]
        confirmed = sum(1 for r in results if r is True)
        skipped = sum(1 for r in results if r is None)
        failed = sum(1 for r in results if r is False)
        print(f"[INFO] providers confirmed={confirmed} skipped={skipped} failed={failed}")
        check("at least one provider confirms source identity", confirmed >= 1)
        synthetic_fixtures()
    passed = sum(1 for c in checks if c)
    total = len(checks)
    if all(checks) and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
