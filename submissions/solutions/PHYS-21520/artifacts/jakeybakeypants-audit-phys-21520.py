#!/usr/bin/env python3.12
"""Spec audit artifact for PHYS-21520 (Unsolved Science).

Problem: "Weak cosmic censorship conjecture for the novel 4D charged
Einstein-Gauss-Bonnet black hole with test scalar field and particle"
(EPJC, 2020, DOI 10.1140/epjc/s10052-020-08511-9).

Catalog grades it tier1_formal / exact_numeric_verifier demanding a formal
proof (Lean 4 / Coq) or exact numeric verification, but the entry never pins
the exact conjecture statement, the parameter regime (charge, Gauss-Bonnet
coupling, mass, extremality), or a proof target; verifier is pending.

Live mode (default): verify source identity via Crossref and OpenAlex and
check the catalog entry. A provider returning HTTP 429 counts as SKIP; at
least one provider must confirm title and year.
Offline mode (--offline): catalog checks plus deterministic SYNTHETIC exact
fixtures proving opposite verdicts under unstated bars. All fixtures are
synthetic and labeled; no claim about the physics is made.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1140/epjc/s10052-020-08511-9"
EXPECTED_TITLE = ("Weak cosmic censorship conjecture for the novel 4D charged "
                  "Einstein-Gauss-Bonnet black hole with test scalar field and particle")
EXPECTED_YEAR = 2020
PINNING_TERMS = ["extremal", "charge", "mass", "gauss", "coupling", "tolerance",
                 "inequality", "theorem", "lemma", "parameter", "horizon",
                 "dataset", "metric", "bound"]
RESULTS = []


def check(name, ok, note=""):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({note})" if note else ""))


def norm(s):
    return " ".join(str(s).replace("\u2013", "-").replace("\u2014", "-").lower().split())


def catalog_checks():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == "PHYS-21520"), None)
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    v = entry.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", str(v.get("verifier_repo", "")).startswith("verifiers/pending/"))
    check("verification object has no pinning keys", set(v) <=
          {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
          ",".join(sorted(v)))
    text = norm(entry.get("statement", "") + " " + v.get("criteria", ""))
    found = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", not found, "found=" + str(found))


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "UnsolvedScience-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return None, None


def live_checks():
    confirmed = 0
    status, d = fetch(f"https://api.crossref.org/works/{DOI}")
    if status == 429:
        print("SKIP: Crossref rate-limited (429)")
    elif d:
        m = d.get("message", {})
        title = (m.get("title") or [""])[0]
        year = ((m.get("published") or m.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("Crossref title+year match", ok, f"{title!r} {year}")
        confirmed += bool(ok)
    else:
        print("SKIP: Crossref unreachable")
    status, d = fetch(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status == 429:
        print("SKIP: OpenAlex rate-limited (429)")
    elif d:
        ok = norm(d.get("title", "")) == norm(EXPECTED_TITLE) and d.get("publication_year") == EXPECTED_YEAR
        check("OpenAlex title+year match", ok, f"{d.get('id')} {d.get('publication_year')}")
        confirmed += bool(ok)
    else:
        print("SKIP: OpenAlex unreachable")
    check("at least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def offline_fixtures():
    # SYNTHETIC fixture 1: same exact numeric result, opposite verdicts
    # under two plausible unstated pass bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))
    # SYNTHETIC fixture 2: target-blindness. With no pinned conjecture
    # statement, a formal proof of an unrelated lemma satisfies the literal
    # criterion exactly as a proof of the intended target would.
    def literal_criterion(proof_present, _target):
        return bool(proof_present)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion(True, "unrelated-lemma") == literal_criterion(True, "intended-target"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(False, "intended-target"))
    # SYNTHETIC fixture 3: rank flip across two plausible unstated
    # weightings of two exact sub-scores.
    X, Y = (9, 1), (5, 5)
    w1 = lambda p: 9 * p[0] + p[1]
    w2 = lambda p: p[0] + 9 * p[1]
    check("SYNTHETIC rank flip 82>50 under weighting 1", w1(X) == 82 and w1(Y) == 50 and w1(X) > w1(Y))
    check("SYNTHETIC rank flip 18<50 under weighting 2", w2(X) == 18 and w2(Y) == 50 and w2(X) < w2(Y))


def main():
    catalog_checks()
    if "--offline" in sys.argv:
        offline_fixtures()
    else:
        live_checks()
        offline_fixtures()
    print("OVERALL: PASS" if all(RESULTS) else "OVERALL: FAIL")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
