#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20243 (Unsolved Science).

Demonstrates that the SOC-20243 catalog entry grades a review/agenda paper
as tier3_hybrid_lab (experimental lab confirmation) while naming no
hypothesis, metric, dataset, pass bar, or protocol, with a pending verifier.

Modes:
  live (default): verify the source DOI identity via Crossref and OpenAlex
                  (>=1 provider must confirm title+year; 429/404 = SKIP).
  --offline:      catalog-record checks + labeled SYNTHETIC exact-fraction
                  fixtures proving opposite verdicts under the current spec.

All fixtures are SYNTHETIC and labeled as such. No claim is made about the
source paper's subject matter. Python 3.12 standard library only.
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1177/00076503211073519"
EXPECTED_TITLE = "The Grand Challenge of Human Health: A Review and an Urgent Call for Business\u2013Health Research"
EXPECTED_YEAR = 2022
PROBLEM_ID = "SOC-20243"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = " ".join(msg.get("title") or [])
        year = None
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                year = parts[0]
                break
        ok = norm(EXPECTED_TITLE) in norm(title) or norm(title) in norm(EXPECTED_TITLE)
        ok = ok and (year == EXPECTED_YEAR)
        check("Crossref title+year", ok, f"title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"[SKIP] Crossref HTTP {exc.code}")
        else:
            check("Crossref request", False, f"HTTP {exc.code}")
    except Exception as exc:  # network errors treated as skip for one provider
        print(f"[SKIP] Crossref error: {exc}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = norm(EXPECTED_TITLE) in norm(title) or norm(title) in norm(EXPECTED_TITLE)
        ok = ok and (year == EXPECTED_YEAR)
        check("OpenAlex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"[SKIP] OpenAlex HTTP {exc.code}")
        else:
            check("OpenAlex request", False, f"HTTP {exc.code}")
    except Exception as exc:
        print(f"[SKIP] OpenAlex error: {exc}")
    check(">=1 provider confirms DOI identity", confirmed >= 1, f"confirmed={confirmed}")


def load_catalog_record():
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def catalog_checks():
    rec = load_catalog_record()
    check("catalog record found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier pending", (ver.get("verifier_repo") or "").startswith("verifiers/pending/"), str(ver.get("verifier_repo")))
    check("no pinning keys in verification object",
          set(ver.keys()) <= {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
          f"keys={sorted(ver.keys())}")
    text = norm((rec.get("statement") or "") + " " + (ver.get("criteria") or ""))
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar", "sample size",
                     "assay", "control group", "effect size", "tolerance", "protocol step",
                     "randomized", "preregistered"]
    absent = [t for t in pinning_terms if t not in text]
    check("statement+criteria name no pinning term", len(absent) == len(pinning_terms),
          f"absent={absent}")
    check("statement is boilerplate frontier text",
          "peer reviewed open frontier" in text, (rec.get("statement") or "")[:60])
    check("criteria contain lab-or-expert disjunction",
          "or expert review" in text, (ver.get("criteria") or "")[:80])


def synthetic_fixtures():
    print("SYNTHETIC fixtures (exact fractions; no real data):")
    # Fixture 1: unstated pass bars -> opposite verdicts for identical scores.
    stage1, stage2 = Fraction(7, 10), Fraction(3, 5)
    lenient = stage1 >= Fraction(1, 2) and stage2 >= Fraction(1, 2)
    strict = stage1 >= Fraction(4, 5) and stage2 >= Fraction(3, 4)
    check("SYNTHETIC scores (7/10, 3/5) pass lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC scores (7/10, 3/5) fail strict bars (4/5, 3/4)", strict is False)
    c1 = Fraction(9, 10) >= Fraction(4, 5) and Fraction(9, 10) >= Fraction(3, 4)
    c0 = Fraction(0) >= Fraction(1, 2) and Fraction(0) >= Fraction(1, 2)
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets", c1 is True)
    check("SYNTHETIC control (0, 0) fails both bar sets", c0 is False)
    # Fixture 2: 'lab confirmation OR expert review' disjunction.
    lab, expert = Fraction(0), Fraction(1)
    or_reading = (lab >= Fraction(1, 2)) or (expert >= Fraction(1, 2))
    lab_required = lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only (lab 0, expert 1) passes OR-reading", or_reading is True)
    check("SYNTHETIC expert-only (lab 0, expert 1) fails lab-required reading", lab_required is False)
    # Fixture 3: unspecified stage weighting -> rank flip.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    x_a = Fraction(9, 10) * x[0] + Fraction(1, 10) * x[1]  # 82/10 = 8.2 -> use x10 scale below
    y_a = Fraction(9, 10) * y[0] + Fraction(1, 10) * y[1]
    x_b = Fraction(1, 10) * x[0] + Fraction(9, 10) * x[1]
    y_b = Fraction(1, 10) * y[0] + Fraction(9, 10) * y[1]
    check("SYNTHETIC weighting A (9/10,1/10): X(82) > Y(50)", x_a * 10 == 82 and y_a * 10 == 50 and x_a > y_a,
          f"X={x_a} Y={y_a}")
    check("SYNTHETIC weighting B (1/10,9/10): X(18) < Y(50) -- rank flip", x_b * 10 == 18 and y_b * 10 == 50 and x_b < y_b,
          f"X={x_b} Y={y_b}")


def main(argv):
    if "--offline" in argv:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_check()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
