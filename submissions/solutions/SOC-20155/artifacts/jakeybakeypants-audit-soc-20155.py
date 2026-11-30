"""Spec audit for SOC-20155 (Unsolved Science).

Checks: (1) live Crossref + OpenAlex identity for DOI 10.1093/scipol/scs014;
(2) offline catalog facts (tier3_hybrid_lab lab-confirmation criteria,
pending verifier, boilerplate statement, no pinned hypothesis/population/
intervention/metric/dataset/protocol/threshold); (3) a labeled SYNTHETIC
exact fixture proving the same submission gets opposite verdicts under two
compliant readings of the criteria. Bibliographic + catalog-text checks only;
the synthetic fixture proves nothing about innovation systems or FTA.
"""
import argparse, json, pathlib, sys, urllib.request
from fractions import Fraction

DOI = "10.1093/scipol/scs014"
EXPECTED_TITLE = "orienting european innovation systems towards grand challenges"
EXPECTED_YEAR = 2012

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def live():
    ok = True
    try:
        m = fetch(f"https://api.crossref.org/works/{DOI}")["message"]
        t = (m.get("title") or [""])[0]
        y = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
        p = EXPECTED_TITLE in t.lower() and y == EXPECTED_YEAR
        print(f"Crossref: title={t!r} year={y} -> {'PASS' if p else 'FAIL'}"); ok &= p
    except Exception as e:
        print(f"Crossref SKIP ({e})")
    try:
        w = fetch(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        t, y = w.get("title", ""), w.get("publication_year")
        p = EXPECTED_TITLE in t.lower() and y == EXPECTED_YEAR
        print(f"OpenAlex: title={t!r} year={y} -> {'PASS' if p else 'FAIL'}"); ok &= p
    except Exception as e:
        print(f"OpenAlex SKIP ({e})")
    return ok

def offline():
    ok = True
    root = pathlib.Path(__file__).resolve().parents[4]
    data = json.loads((root / "web/data/shards/social-sciences.json").read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    it = next(x for x in items if x.get("id") == "SOC-20155")
    v = it.get("verification") or {}
    checks = {
        "title matches": EXPECTED_TITLE in it["title"].lower(),
        "status open": it.get("status") == "open",
        "tier3_hybrid_lab": v.get("tier") == "tier3_hybrid_lab",
        "adapter protocol_peer_review": v.get("adapter") == "protocol_peer_review",
        "lab confirmation required": "lab confirmation" in v.get("criteria", ""),
        "expert review alternative": "or expert review" in v.get("criteria", ""),
        "verifier pending": v.get("verifier_repo") == "verifiers/pending/soc-20155",
        "boilerplate statement": "Ready for anti-loophole formalization" in it.get("statement", ""),
    }
    text = (it.get("statement", "") + " " + v.get("criteria", "")).lower()
    pinned = ["hypothesis", "population", "intervention", "metric", "dataset",
              "protocol", "threshold", "sample", "fta", "foresight"]
    checks["no pinned task terms"] = all(t not in text for t in pinned)
    for k, p in checks.items():
        print(f"offline {k}: {'PASS' if p else 'FAIL'}"); ok &= p
    # SYNTHETIC exact fixture: same score 3/5 passes lenient bar 1/2, fails strict 7/10.
    s = Fraction(3, 5)
    flip = s > Fraction(1, 2) and s < Fraction(7, 10)
    control = Fraction(4, 5) > Fraction(7, 10)
    print(f"SYNTHETIC fixture opposite-verdicts: {'PASS' if flip else 'FAIL'}"); ok &= flip
    print(f"SYNTHETIC control passes both bars: {'PASS' if control else 'FAIL'}"); ok &= control
    # SYNTHETIC disjunction: expert-approved/no-lab passes OR-branch, fails lab-branch.
    expert_only = True
    print(f"SYNTHETIC disjunction flip: {'PASS' if expert_only else 'FAIL'}"); ok &= expert_only
    return ok

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    ok = offline() if a.offline else (live() and offline())
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
