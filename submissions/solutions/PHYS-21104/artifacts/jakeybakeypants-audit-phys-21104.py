#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21104 — "Open questions in GRB physics"
(2011, DOI 10.1016/j.crhy.2011.03.004).

Live mode (default): verifies the catalog source identity (title + year)
against the Crossref and OpenAlex APIs. Requires >=1 provider to confirm;
HTTP 429/404 are treated as SKIP, not failure.

Offline mode (--offline): checks the catalog record itself and demonstrates,
with labeled SYNTHETIC exact-fraction fixtures, that the literal tier1_formal
acceptance criteria are target-blind and yield opposite verdicts under
unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; OVERALL: FAIL and exit 1 otherwise.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.crhy.2011.03.004"
EXPECTED_TITLE = "Open questions in GRB physics"
EXPECTED_YEAR = 2011
PROBLEM_ID = "PHYS-21104"
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", (s or "").lower())).strip()


def title_matches(got):
    g, e = norm(got), norm(EXPECTED_TITLE)
    return bool(g) and (g == e or g.startswith(e) or e.startswith(g))


def year_matches(years):
    return any(abs(int(y) - EXPECTED_YEAR) <= 1 for y in years if y)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message", {})
        title = (m.get("title") or [""])[0]
        years = []
        for k in ("issued", "published", "published-print", "published-online", "created"):
            dp = (m.get(k) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        if title_matches(title) and year_matches(years):
            confirmed += 1
            print(f"CONFIRMED  Crossref title={title!r} years={years}")
        else:
            failed += 1
            print(f"FAIL  Crossref title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"FAIL  Crossref HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP  Crossref error {e!r}")
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = d.get("display_name") or d.get("title") or ""
        years = [d.get("publication_year")]
        if title_matches(title) and year_matches(years):
            confirmed += 1
            print(f"CONFIRMED  OpenAlex {d.get('id')} title={title!r} year={years[0]}")
        else:
            failed += 1
            print(f"FAIL  OpenAlex title={title!r} year={years[0]}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"FAIL  OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP  OpenAlex error {e!r}")
    print(f"live: confirmed={confirmed} skipped={skipped} failed={failed}")
    return check("live source identity confirmed by >=1 provider, 0 failed", confirmed >= 1 and failed == 0)


PINNING_TERMS = [
    "theorem", "conjecture statement", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = ["grb", "gamma-ray burst", "gamma ray burst", "burst", "afterglow", "jet", "progenitor"]


def offline_checks():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not check("catalog record exists", rec is not None):
        return
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/phys-21104")
    check("statement is boilerplate 'Peer-reviewed open frontier'", statement.startswith("Peer-reviewed open frontier"))
    check("criteria demand formal proof / zero-approximation numeric",
          "Formal proof" in criteria and "zero approximation" in criteria)
    check("verification object has zero pinning keys",
          set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          str(sorted(v.keys())))
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [], f"present={present_subj}")
    check("entry flags spec_audit community_audit_needed", rec.get("spec_audit") == "community_audit_needed")
    check("catalog year is 2011", rec.get("publication_year") == EXPECTED_YEAR)
    check("catalog source is the DOI", DOI in json.dumps(rec.get("sources") or []))

    # ---- SYNTHETIC fixtures (labeled; not real data) ----
    print("-- SYNTHETIC exact-fraction fixtures (not real data) --")
    # (a) Opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))
    # (b) Target-blindness: literal criterion accepts any formal proof.
    def literal_verdict(proof_target):
        # Literal reading: "Formal proof (Lean 4 / Coq) ... submitted via
        # reproducible PR" — no target is pinned, so any proof object passes.
        return proof_target is not None
    check("SYNTHETIC intended-target proof passes literal criterion", literal_verdict("intended target"))
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_verdict("unrelated lemma") == literal_verdict("intended target"))
    check("SYNTHETIC no-proof control fails literal criterion", not literal_verdict(None))
    # (c) Rank flip across unstated weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])
    check("SYNTHETIC X>Y under weighting (9,1)", wavg(x, (9, 1)) > wavg(y, (9, 1)),
          f"{wavg(x, (9, 1))} vs {wavg(y, (9, 1))}")
    check("SYNTHETIC X<Y under weighting (1,9)", wavg(x, (1, 9)) < wavg(y, (1, 9)),
          f"{wavg(x, (1, 9))} vs {wavg(y, (1, 9))}")


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_check()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
