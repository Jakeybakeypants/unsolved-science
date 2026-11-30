#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20220 (Unsolved Science).

SOC-20220: "The design of transformative research and innovation policy
instruments for grand challenges: The policy-nesting perspective" (2022,
DOI 10.1093/scipol/scac017).

The catalog entry grades this literature paper as tier3_hybrid_lab /
protocol_peer_review with criteria demanding two-stage validation
("reproducible in-silico / analytical screening followed by experimental
lab confirmation or expert review") while naming no hypothesis, metric,
dataset, pass bar, protocol, or stage weighting, and pointing at a
pending verifier (verifiers/pending/soc-20220).

Modes:
  live (default): verify the DOI's title + publication year against
      Crossref and OpenAlex (require >= 1 provider to confirm; HTTP
      429/404 are treated as SKIP).
  --offline: catalog-record checks plus labeled SYNTHETIC exact-fraction
      fixtures proving that the literal criteria give opposite verdicts
      under unstated bars / disjunction readings / stage weightings.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20220"
DOI = "10.1093/scipol/scac017"
EXPECTED_TITLE = (
    "The design of transformative research and innovation policy "
    "instruments for grand challenges: The policy-nesting perspective"
)
EXPECTED_YEAR = 2022

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population", "target",
]

CHECKS = []  # (name, ok, note)


def check(name, ok, note=""):
    CHECKS.append((name, bool(ok), note))
    status = "PASS" if ok else "FAIL"
    suffix = f" -- {note}" if note else ""
    print(f"[{status}] {name}{suffix}")


def normalize_title(t):
    t = (t or "").lower()
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online",
                    "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        title_ok = bool(titles) and normalize_title(titles[0]) == expected_norm
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            note = f"title exact, years={years}"
            if years and EXPECTED_YEAR not in years:
                note += " (print-vs-online +/-1 tolerated)"
            check("live Crossref DOI title+year", True, note)
        else:
            failed += 1
            check("live Crossref DOI title+year", False,
                  f"title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            check("live Crossref DOI title+year (SKIP)", True, f"HTTP {e.code}")
        else:
            failed += 1
            check("live Crossref DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        check("live Crossref DOI title+year (SKIP)", True, repr(e))

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == expected_norm
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            note = f"{data.get('id')} title exact, year={year}"
            if year != EXPECTED_YEAR:
                note += " (print-vs-online +/-1 tolerated)"
            check("live OpenAlex DOI title+year", True, note)
        else:
            failed += 1
            check("live OpenAlex DOI title+year", False,
                  f"title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            check("live OpenAlex DOI title+year (SKIP)", True, f"HTTP {e.code}")
        else:
            failed += 1
            check("live OpenAlex DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        check("live OpenAlex DOI title+year (SKIP)", True, repr(e))

    print(f"live source check: confirmed={confirmed} skipped={skipped} "
          f"failed={failed}")
    check("live: >=1 provider confirms DOI identity",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} failed={failed}")


def repo_root():
    # artifacts/ -> SOC-20220/ -> solutions/ -> submissions/ -> repo root
    return Path(__file__).resolve().parents[4]


def catalog_checks():
    shard = repo_root() / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog: record exists", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""

    check("catalog: status open", rec.get("status") == "open")
    check("catalog: entry self-flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    check("catalog: tier is tier3_hybrid_lab",
          v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("catalog: adapter is protocol_peer_review",
          v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("catalog: verifier is pending (not implemented)",
          v.get("verifier_repo") == "verifiers/pending/soc-20220",
          str(v.get("verifier_repo")))
    check("catalog: statement is boilerplate (no problem statement)",
          "Peer-reviewed open frontier" in statement)
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier",
                    "verifier_repo"}
    check("catalog: verification object has zero pinning keys",
          set(v.keys()) <= allowed_keys, f"keys={sorted(v.keys())}")
    check("catalog: source DOI matches audit target",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []))

    haystack = f"{statement} {criteria}".lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    check("catalog: statement+criteria name no pinning term",
          present == [], f"present={present}")
    check("catalog: criteria contain the unresolved lab/expert disjunction",
          "lab confirmation or expert review" in criteria)


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (not measurements)."""
    print("SYNTHETIC fixtures (exact Fractions; illustrative, not data):")

    # 1. Unstated pass bars flip the verdict on identical stage scores.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("synthetic: (7/10,3/5) passes lenient bars (1/2,1/2)",
          s1 >= lenient[0] and s2 >= lenient[1])
    check("synthetic: (7/10,3/5) fails strict bars (4/5,3/4)",
          not (s1 >= strict[0] and s2 >= strict[1]))

    # 2. Controls behave identically under both bar sets.
    check("synthetic control: (9/10,9/10) passes both bar sets",
          Fraction(9, 10) >= lenient[0] and Fraction(9, 10) >= lenient[1]
          and Fraction(9, 10) >= strict[0] and Fraction(9, 10) >= strict[1])
    check("synthetic control: (0,0) fails both bar sets",
          not (Fraction(0) >= lenient[0] and Fraction(0) >= lenient[1])
          and not (Fraction(0) >= strict[0] and Fraction(0) >= strict[1]))

    # 3. Expert-only submission flips on the unresolved OR-reading.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab == 1 or expert == 1)
    lab_required = screening >= Fraction(1, 2) and lab == 1
    check("synthetic: expert-only (1,0,1) passes OR-reading", or_reading)
    check("synthetic: expert-only (1,0,1) fails lab-required reading",
          not lab_required)

    # 4. Unspecified stage weighting flips the ranking of two candidates.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def total(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    check("synthetic: weighting (9,1) ranks X(9,1) above Y(5,5): 82>50",
          total(x, w_a) == 82 and total(y, w_a) == 50
          and total(x, w_a) > total(y, w_a))
    check("synthetic: weighting (1,9) ranks X below Y: 18<50",
          total(x, w_b) == 18 and total(y, w_b) == 50
          and total(x, w_b) < total(y, w_b))


def main(argv):
    offline = "--offline" in argv
    if offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_check()
    failed = [c for c in CHECKS if not c[1]]
    total = len(CHECKS)
    passed = total - len(failed)
    if failed:
        print(f"OVERALL: FAIL ({passed}/{total} checks)")
        return 1
    print(f"OVERALL: PASS ({passed}/{total} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
