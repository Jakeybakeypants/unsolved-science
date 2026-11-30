#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20024 (Unsolved Science).

Problem: "Grand challenges in organismal biology: The need to develop both
theory and resources" (Halanych & Goertzen, 2009, DOI 10.1093/icb/icp105),
catalogued as tier3_hybrid_lab requiring in-silico screening followed by
experimental lab confirmation, with no hypothesis, metric, dataset, or
protocol named and a pending verifier.

Modes:
  (default / --live)  Live source-identity check via OpenAlex (required)
                      and Crossref (attempted once; rate-limit/error is
                      reported as SKIP, never silently passed).
  --offline           Exact catalog checks + labeled SYNTHETIC fixtures
                      proving the criterion as written admits opposite
                      verdicts for the same submission. No network.

Python 3.12 standard library only. Deterministic.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1093/icb/icp105"
EXPECTED_TITLE = (
    "Grand challenges in organismal biology: "
    "The need to develop both theory and resources"
)
EXPECTED_YEAR = 2009
PROBLEM_ID = "HUM-20024"


def norm_title(s):
    return " ".join(str(s).lower().replace(":", " ").split())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def live_check():
    ok = True

    # OpenAlex (required)
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        oa_title = oa.get("title", "")
        oa_year = oa.get("publication_year")
        title_ok = norm_title(oa_title) == norm_title(EXPECTED_TITLE)
        year_ok = oa_year == EXPECTED_YEAR
        print(f"[{'PASS' if title_ok else 'FAIL'}] OpenAlex title match: {oa_title!r}")
        print(f"[{'PASS' if year_ok else 'FAIL'}] OpenAlex year == {EXPECTED_YEAR}: {oa_year}")
        ok = ok and title_ok and year_ok
    except Exception as exc:  # noqa: BLE001 - report, do not hide
        print(f"[FAIL] OpenAlex fetch failed: {exc}")
        ok = False

    # Crossref (attempted once; 429/error -> SKIP with reason, not a pass)
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = cr.get("message", {})
        cr_title = (msg.get("title") or [""])[0]
        cr_year = None
        for key in ("published-print", "published-online", "issued", "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                cr_year = parts[0][0]
                break
        title_ok = norm_title(cr_title) == norm_title(EXPECTED_TITLE)
        year_ok = cr_year == EXPECTED_YEAR
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title match: {cr_title!r}")
        print(f"[{'PASS' if year_ok else 'FAIL'}] Crossref year == {EXPECTED_YEAR}: {cr_year}")
        ok = ok and title_ok and year_ok
    except urllib.error.HTTPError as exc:
        print(f"[SKIP] Crossref unavailable (HTTP {exc.code}); OpenAlex check stands alone.")
    except Exception as exc:  # noqa: BLE001
        print(f"[SKIP] Crossref unavailable ({exc}); OpenAlex check stands alone.")

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def find_catalog_entry():
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "arts-humanities.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
            raise SystemExit(f"{PROBLEM_ID} not found in {shard}")
    raise SystemExit("catalog shard arts-humanities.json not found above artifact")


def offline_check():
    entry = find_catalog_entry()
    verification = entry.get("verification") or {}
    statement = entry.get("statement", "")
    criteria = verification.get("criteria", "")
    text = f"{statement} {criteria}".lower()
    results = []

    def check(label, cond):
        results.append(bool(cond))
        print(f"[{'PASS' if cond else 'FAIL'}] {label}")

    check("catalog title is the grand-challenges agenda",
          "grand challenges" in entry.get("title", "").lower())
    check("status is open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", verification.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", verification.get("adapter") == "protocol_peer_review")
    check("criteria require lab confirmation", "lab confirmation" in criteria.lower())
    check("criteria require in-silico screening", "in-silico" in criteria.lower())
    check("verifier is pending", verification.get("verifier_repo") == "verifiers/pending/hum-20024")

    # The entry must pin a testable task for a lab benchmark; show it pins none.
    for term in ("hypothesis", "metric", "dataset", "population", "sample size",
                 "effect size", "p-value", "assay", "organism", "species"):
        check(f"statement+criteria name no '{term}'", term not in text)

    # SYNTHETIC fixture (labeled synthetic; exact fractions; not biology):
    # One fixed synthetic submission with screening score 7/10 and lab
    # confirmation score 3/5. Because the catalog states no metric,
    # threshold, or protocol, two equally literal readings disagree.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)
    reading_a = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)   # lenient bars
    reading_b = screening >= Fraction(4, 5) and lab >= Fraction(3, 4)   # strict bars
    print(f"SYNTHETIC fixture: screening={screening}, lab={lab} "
          f"-> lenient reading passes={reading_a}, strict reading passes={reading_b}")
    check("SYNTHETIC same submission gets opposite verdicts", reading_a and not reading_b)

    # Control: a submission scoring zero fails under both readings, so the
    # flip above is caused by the unstated bars, not by the fixture scores.
    zero_a = Fraction(0) >= Fraction(1, 2)
    zero_b = Fraction(0) >= Fraction(4, 5)
    check("SYNTHETIC zero control fails under both readings", not zero_a and not zero_b)

    ok = all(results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_check()
    return live_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
