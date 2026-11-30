#!/usr/bin/env python3
"""Spec audit artifact for HUM-20067.

HUM-20067 — "Facing biology's open questions: Rupert Sheldrake's 'heretical'
hypothesis turns 40" (BioEssays, 2021, DOI 10.1002/bies.202100055).

Catalog grades this commentary tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", verifier
verifiers/pending/hum-20067, and a boilerplate statement naming no
hypothesis, metric, dataset, assay, protocol, threshold, or screening bar.

This artifact:
  * LIVE: verifies source identity via Crossref + OpenAlex (>=1 provider must
    confirm title+year; HTTP 429 is treated as SKIP, not failure).
  * OFFLINE (--offline): reads the catalog shard entry and proves with exact
    SYNTHETIC fixtures (labeled synthetic; no biology claim made) that the
    same submission receives opposite verdicts under equally literal readings
    of the unstated bars, and that the lab-vs-expert-review disjunction alone
    flips the verdict.

Python 3.12 standard library only. Deterministic.
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1002/bies.202100055"
EXPECTED_TITLE_FRAGMENT = "Facing biology's open questions"
EXPECTED_YEAR = 2021
PROBLEM_ID = "HUM-20067"
SHARD = pathlib.Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "arts-humanities.json"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" — {detail}" if detail else ""))


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")).strip().lower()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-spec-audit/1.0 (Unsolved Science HUM-20067)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message", {})
        title = (m.get("title") or [""])[0]
        year = None
        for k in ("published", "published-print", "published-online", "issued"):
            try:
                year = m[k]["date-parts"][0][0]
                break
            except Exception:
                pass
        ok = EXPECTED_TITLE_FRAGMENT.lower() in norm(title) and year == EXPECTED_YEAR
        check("live Crossref title+year", ok, f"title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: live Crossref (HTTP 429 rate-limited)")
        else:
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:
        check("live Crossref title+year", False, str(e))
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = d.get("title") or ""
        year = d.get("publication_year")
        ok = EXPECTED_TITLE_FRAGMENT.lower() in norm(title) and year == EXPECTED_YEAR
        check("live OpenAlex title+year", ok, f"id={d.get('id')} title={title!r} year={year} type={d.get('type')}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: live OpenAlex (HTTP 429 rate-limited)")
        else:
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        check("live OpenAlex title+year", False, str(e))
    check("live at least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "assay", "protocol", "threshold",
    "endpoint", "sample size", "effect size", "p-value", "cell line",
    "organism", "morphic", "resonance", "blind", "randomized", "control group",
    "replication", "power", "alpha", "screening score", "pass bar",
]
PINNING_KEYS = ["hypothesis", "metric", "dataset", "protocol", "threshold", "assay", "endpoint", "baseline", "seed"]


def offline_checks():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    check("catalog title matches", EXPECTED_TITLE_FRAGMENT.lower() in norm(entry.get("title", "")), entry.get("title", ""))
    check("catalog status open", entry.get("status") == "open", str(entry.get("status")))
    check("catalog year 2021", entry.get("publication_year") == EXPECTED_YEAR, str(entry.get("publication_year")))
    v = entry.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/hum-20067", str(v.get("verifier_repo")))
    criteria = v.get("criteria", "")
    check("criteria demand lab confirmation or expert review",
          "lab confirmation" in criteria.lower() and "expert review" in criteria.lower(), criteria)
    statement = entry.get("statement", "")
    check("statement is boilerplate frontier text",
          "open frontier" in statement.lower() and "ready for" in statement.lower(), statement)
    blob = norm(statement + " " + criteria)
    found = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", blob)]
    check("zero pinning terms in statement+criteria", found == [], f"found={found}")
    keys_found = [k for k in PINNING_KEYS if k in v]
    check("zero pinning keys in verification object", keys_found == [], f"found={keys_found} keys={sorted(v.keys())}")

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions; no biology claim) ----
    # Fixture 1: same two-stage scores, opposite verdicts under two literal bars.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screen >= Fraction(4, 5) and lab >= Fraction(3, 4)
    check("SYNTHETIC fixture1: scores 7/10+3/5 pass lenient bars (1/2,1/2)", lenient is True)
    check("SYNTHETIC fixture1: same scores fail strict bars (4/5,3/4)", strict is False)
    # Control: zero fails both.
    z = Fraction(0, 1)
    check("SYNTHETIC control: zero scores fail both bar sets",
          (z >= Fraction(1, 2)) is False and (z >= Fraction(4, 5)) is False)
    # Fixture 2: disjunction flip — expert-review-only submission.
    has_lab, has_expert = False, True
    or_reading = has_lab or has_expert          # "lab confirmation or expert review"
    lab_required = has_lab                       # lab-required reading of tier3_hybrid_lab
    check("SYNTHETIC fixture2: expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC fixture2: expert-only fails lab-required reading", lab_required is False)
    # Fixture 3: weighting rank-flip for the unnamed screening metric.
    X, Y = (9, 1), (5, 5)
    w1 = 9 * X[0] + 1 * X[1]   # 82
    w1y = 9 * Y[0] + 1 * Y[1]  # 50
    w2 = 1 * X[0] + 9 * X[1]   # 18
    w2y = 1 * Y[0] + 9 * Y[1]  # 50
    check("SYNTHETIC fixture3: X beats Y under weighting (9,1): 82>50", (w1, w1y) == (82, 50) and w1 > w1y)
    check("SYNTHETIC fixture3: X loses to Y under weighting (1,9): 18<50", (w2, w2y) == (18, 50) and w2 < w2y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    if args.offline:
        offline_checks()
    else:
        live_checks()
    ok = all(r[1] for r in results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
