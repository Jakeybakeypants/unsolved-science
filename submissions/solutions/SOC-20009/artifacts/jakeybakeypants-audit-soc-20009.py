#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20009 (Unsolved Science).

SOC-20009: "Flow-chart proofs with open problems as scaffolds for learning
about geometrical proofs" (2015, DOI 10.1007/s11858-015-0712-5).

Live mode (default): verifies the source paper's identity (title + year)
via Crossref and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404
are treated as SKIP.

--offline mode: checks the catalog record in
web/data/shards/social-sciences.json and proves, with labeled SYNTHETIC
exact-fraction fixtures, that the entry's tier3_hybrid_lab criteria give
opposite verdicts under unstated bars, stage weightings, and readings of
the "lab confirmation or expert review" disjunction.

Python 3.12 standard library only. Deterministic.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11858-015-0712-5"
EXPECTED_TITLE = ("Flow-chart proofs with open problems as scaffolds for "
                  "learning about geometrical proofs")
EXPECTED_YEAR = 2015
PROBLEM_ID = "SOC-20009"

checks_run = 0
checks_passed = 0


def check(name, ok, detail=""):
    global checks_run, checks_passed
    checks_run += 1
    if ok:
        checks_passed += 1
        print(f"[PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        print(f"[FAIL] {name}" + (f" ({detail})" if detail else ""))
    return ok


def norm_title(t):
    return " ".join((t or "").lower().split())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        ok = (norm_title(title) == norm_title(EXPECTED_TITLE)
              and EXPECTED_YEAR in years)
        if ok:
            confirmed += 1
            print(f"Crossref: CONFIRMED title match, years={years}")
        else:
            failed += 1
            print(f"Crossref: MISMATCH title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"Crossref: FAIL (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = (norm_title(title) == norm_title(EXPECTED_TITLE)
              and year == EXPECTED_YEAR)
        if ok:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED title match, year={year}, "
                  f"id={data.get('id')}")
        else:
            failed += 1
            print(f"OpenAlex: MISMATCH title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"OpenAlex: FAIL (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live source identity confirmed by >=1 provider, 0 failures",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = (data if isinstance(data, list)
             else data.get("problems", data.get("items", [])))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline_check():
    rec = load_record()
    v = rec.get("verification") or {}
    check("record id", rec.get("id") == PROBLEM_ID)
    check("record title", rec.get("title") == EXPECTED_TITLE)
    check("record year", rec.get("publication_year") == EXPECTED_YEAR)
    check("status open", rec.get("status") == "open")
    check("spec_audit flag", rec.get("spec_audit") == "community_audit_needed")
    check("tier tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab")
    check("adapter protocol_peer_review",
          v.get("adapter") == "protocol_peer_review")
    check("verifier pending",
          (v.get("verifier_repo") or "").startswith("verifiers/pending/"))
    check("criteria name lab-or-expert disjunction",
          "lab confirmation or expert review" in (v.get("criteria") or ""))
    allowed = {"adapter", "compute_runs_on", "criteria", "tier",
               "verifier_repo"}
    check("verification object has zero pinning keys",
          set(v.keys()) <= allowed, f"keys={sorted(v.keys())}")
    text = ((rec.get("statement") or "") + " "
            + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")
    src = ((rec.get("sources") or [{}])[0].get("url") or "")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)

    # --- SYNTHETIC fixtures (labeled; exact fractions; not paper data) ---
    print("SYNTHETIC fixtures (exact fractions, not paper data):")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC (7/10,3/5) passes lenient bars (1/2,1/2)",
          two_stage(s, lenient))
    check("SYNTHETIC (7/10,3/5) fails strict bars (4/5,3/4) "
          "-> opposite verdict", not two_stage(s, strict))
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
          and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage((Fraction(0), Fraction(0)), lenient)
          and not two_stage((Fraction(0), Fraction(0)), strict))
    # Disjunction flip: screening=1, lab=0, expert=1
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    half = Fraction(1, 2)
    or_reading = screening >= half and (lab >= half or expert >= half)
    lab_reading = screening >= half and lab >= half
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading "
          "-> opposite verdict", not lab_reading)
    # Stage-weighting rank flip
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))

    def wavg(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    x1, y1 = wavg(X, (9, 1)), wavg(Y, (9, 1))
    x2, y2 = wavg(X, (1, 9)), wavg(Y, (1, 9))
    check("SYNTHETIC weighting (9,1): X=41/50 > Y=1/2",
          x1 == Fraction(41, 50) and y1 == Fraction(1, 2) and x1 > y1)
    check("SYNTHETIC weighting (1,9): X=9/50 < Y=1/2 -> rank flip",
          x2 == Fraction(9, 50) and y2 == Fraction(1, 2) and x2 < y2)


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    ok = checks_passed == checks_run and checks_run > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"({checks_passed}/{checks_run} checks)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
