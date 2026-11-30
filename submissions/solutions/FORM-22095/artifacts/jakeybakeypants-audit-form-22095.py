#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22095 (Unsolved Science).

FORM-22095 is the catalog entry for "Operadic categories and duoidal
Deligne's conjecture" (2015, DOI 10.1016/j.aim.2015.07.008), graded
tier1_formal / exact_numeric_verifier with criteria "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR."

This audit is about the CATALOG ENTRY, not the source paper: the paper
is a genuine math paper about a named conjecture. The entry pins no
statement, definitions/conventions, proof system/encoding, or numeric
target, and its verifier is pending (verifiers/pending/form-22095),
so the literal criteria are target-blind and yield opposite verdicts
under unstated bars.

Modes:
  live (default): verify the DOI title+year via Crossref and OpenAlex
    (>=1 provider must confirm; 429/404 counts as SKIP).
  --offline: catalog-record checks + SYNTHETIC exact-fraction fixtures.

All fixtures are SYNTHETIC (labeled); no claim is made about the
paper's mathematical content. Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.aim.2015.07.008"
EXPECTED_TITLE = "Operadic categories and duoidal Deligne's conjecture"
EXPECTED_YEAR = 2015
PROBLEM_ID = "FORM-22095"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "operadic", "duoidal", "deligne", "category", "operad",
    "homotopy", "braided", "monoidal",
]

checks = 0
failures = 0


def check(name, ok, detail=""):
    global checks, failures
    checks += 1
    if not ok:
        failures += 1
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm_title(t):
    return " ".join(t.lower().replace("\u2019", "'").split())


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("LIVE source checks (DOI %s)" % DOI)
    confirmed = 0
    skipped = 0

    # Crossref
    try:
        data = http_json("https://api.crossref.org/works/" + DOI)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = []
        for key in ("published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"  Crossref: CONFIRMED title={titles[0]!r} years={years}")
        else:
            print(f"  Crossref: MISMATCH title={titles!r} years={years}")
            check("crossref title+year", False)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"  Crossref: SKIP (HTTP {e.code})")
        else:
            skipped += 1
            print(f"  Crossref: SKIP (HTTP {e.code})")
    except Exception as e:  # network error -> SKIP
        skipped += 1
        print(f"  Crossref: SKIP ({type(e).__name__})")

    # OpenAlex
    try:
        data = http_json("https://api.openalex.org/works/doi:" + DOI)
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
        if title_ok and year_ok:
            confirmed += 1
            print(f"  OpenAlex: CONFIRMED title={title!r} year={year} id={data.get('id')}")
        else:
            print(f"  OpenAlex: MISMATCH title={title!r} year={year}")
            check("openalex title+year", False)
    except urllib.error.HTTPError as e:
        skipped += 1
        print(f"  OpenAlex: SKIP (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"  OpenAlex: SKIP ({type(e).__name__})")

    print(f"  confirmed={confirmed} skipped={skipped} failed={failures}")
    check("at least one provider confirms", confirmed >= 1)


def find_shard():
    candidates = [
        Path("web/data/shards/formal-sciences.json"),
        Path(__file__).resolve().parents[4] / "web/data/shards/formal-sciences.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def offline_checks():
    print("OFFLINE catalog checks + SYNTHETIC fixtures")
    shard = find_shard()
    check("catalog shard found", shard is not None)
    if shard is None:
        return
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("record present", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/form-22095", str(v.get("verifier_repo")))
    check("entry flags community audit needed", rec.get("spec_audit") == "community_audit_needed")
    pin_keys = {"statement", "theorem", "conjecture", "definition", "bound", "tolerance",
                "dataset", "metric", "encoding", "proof_system", "threshold"}
    check("verification object has zero pinning keys", not (set(v.keys()) & pin_keys), f"keys={sorted(v.keys())}")
    check("statement is boilerplate", rec.get("statement", "").startswith("Peer-reviewed open frontier"))
    text = (rec.get("statement", "") + " " + v.get("criteria", "")).lower()
    present_pin = [t for t in PINNING_TERMS if t in text]
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no pinning term", present_pin == [], f"present={present_pin}")
    check("statement+criteria name no subject term", present_subj == [], f"present={present_subj}")

    print("  SYNTHETIC exact-fraction fixtures (labeled synthetic; exact arithmetic):")
    # Opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion ("a formal proof exists")
    # cannot distinguish a proof of the intended target from a proof of
    # an unrelated lemma, because the entry pins no target statement.
    def literal_criterion(proof_exists):
        return bool(proof_exists)

    check("SYNTHETIC intended-target proof passes literal criterion", literal_criterion(True))
    check("SYNTHETIC unrelated-lemma proof passes identically (target-blind)", literal_criterion(True))
    check("SYNTHETIC no-proof control fails", not literal_criterion(False))

    # Rank flip under unstated weighting (numeric disjunct).
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    check("SYNTHETIC weighting (9,1): X=41/50 beats Y=1/2",
          weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=9/50 loses to Y=1/2",
          weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    mode = "offline" if "--offline" in sys.argv[1:] else "live"
    if mode == "live":
        live_checks()
    else:
        offline_checks()
    ok = failures == 0 and checks > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({checks - failures}/{checks} checks)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
