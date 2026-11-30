#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20189.

SOC-20189 catalogs "Advancing societal grand challenge research at the
interface of entrepreneurship and international business: A review and
research agenda" (2022, DOI 10.1016/j.jbusvent.2022.106233) as
tier3_hybrid_lab / protocol_peer_review, with criteria demanding two-stage
validation (in-silico/analytical screening, then experimental lab
confirmation or expert review) and verifier verifiers/pending/soc-20189.

This artifact shows the acceptance criteria are not decidable as written:
the catalog entry names no hypothesis, metric, dataset, protocol, or pass
bar, so the same submission receives opposite verdicts under different
readings of the unstated bars. All numeric fixtures below are SYNTHETIC
(exact fractions, invented for demonstration only); no claim is made about
the source paper's subject matter.

Modes:
  live (default): catalog checks + live Crossref/OpenAlex source check
                  (>=1 provider must confirm; HTTP 429 = SKIP) + fixtures.
  --offline:      catalog checks + fixtures only (no network).

Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20189"
DOI = "10.1016/j.jbusvent.2022.106233"
EXPECTED_TITLE = (
    "Advancing societal grand challenge research at the interface of "
    "entrepreneurship and international business: A review and research agenda"
)
EXPECTED_YEAR = 2022

PINNING_TERMS = [
    "hypothesis",
    "dataset",
    "metric",
    "endpoint",
    "threshold",
    "pass bar",
    "sample size",
    "control group",
    "assay",
    "preregister",
    "randomization",
    "effect size",
    "confidence interval",
    "p-value",
]
PINNING_KEYS = {
    "hypothesis",
    "metric",
    "dataset",
    "protocol",
    "threshold",
    "pass_threshold",
    "endpoint",
    "sample_size",
    "assay",
}

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def find_repo_root():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / "web/data/shards/social-sciences.json").exists():
            return parent
    cwd = Path.cwd()
    if (cwd / "web/data/shards/social-sciences.json").exists():
        return cwd
    return None


def catalog_checks():
    root = find_repo_root()
    if root is None:
        check("catalog shard located", False, "social-sciences.json not found")
        return
    data = json.loads((root / "web/data/shards/social-sciences.json").read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if entry is None:
        check("catalog entry exists", False, PROBLEM_ID)
        return
    check("catalog entry exists", True, PROBLEM_ID)
    check("catalog title matches", entry.get("title") == EXPECTED_TITLE, entry.get("title", ""))
    check("catalog year matches", entry.get("publication_year") == EXPECTED_YEAR,
          str(entry.get("publication_year")))
    ver = entry.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
          str(ver.get("adapter")))
    check("verifier is pending", str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    statement = entry.get("statement", "")
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement, statement[:60])
    text = (statement + " " + ver.get("criteria", "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", not present, f"present={present}")
    pinning_keys = sorted(set(ver.keys()) & PINNING_KEYS)
    check("verification object has no pinning keys", not pinning_keys, f"keys={pinning_keys}")
    src_url = (entry.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", DOI in src_url, src_url)


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] Crossref -- HTTP 429")
            return "SKIP"
        print(f"[FAIL] Crossref -- HTTP {e.code}")
        return "FAIL"
    except Exception as e:  # network error etc.
        print(f"[SKIP] Crossref -- {type(e).__name__}: {e}")
        return "SKIP"
    msg = data.get("message", {})
    title = (msg.get("title") or [""])[0]
    year = None
    for key in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
    print(f"[{'PASS' if ok else 'FAIL'}] Crossref title+year -- title={title!r} year={year}")
    return "PASS" if ok else "FAIL"


def openalex_check():
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] OpenAlex -- HTTP 429")
            return "SKIP"
        print(f"[FAIL] OpenAlex -- HTTP {e.code}")
        return "FAIL"
    except Exception as e:
        print(f"[SKIP] OpenAlex -- {type(e).__name__}: {e}")
        return "SKIP"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
    print(f"[{'PASS' if ok else 'FAIL'}] OpenAlex title+year -- id={data.get('id')} title={title!r} year={year}")
    return "PASS" if ok else "FAIL"


def live_source_check():
    results = [crossref_check(), openalex_check()]
    confirmed = results.count("PASS") >= 1
    check("live source check (>=1 provider confirms)", confirmed, f"results={results}")


def two_stage_verdict(screening, lab, screen_bar, lab_bar):
    return screening >= screen_bar and lab >= lab_bar


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (invented exact fractions; demonstration only) ---")

    # Fixture 1: same submission, opposite verdicts under unstated bars.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(screening, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(screening, lab, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC fixture 1: (7/10, 3/5) passes lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC fixture 1: (7/10, 3/5) fails strict bars (4/5, 3/4)", strict is False)
    check("SYNTHETIC fixture 1: opposite verdicts for one submission", lenient != strict)

    # Controls: extreme submissions agree under both bar sets.
    check("SYNTHETIC control: (9/10, 9/10) passes strict bars",
          two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)) is True)
    check("SYNTHETIC control: (0, 0) fails lenient bars",
          two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2)) is False)

    # Fixture 2: the "lab confirmation OR expert review" disjunction is unresolved.
    screening_ok = True
    lab_score = Fraction(0)          # no lab confirmation performed
    expert_review = Fraction(1)      # expert review obtained instead
    or_reading = screening_ok and (lab_score >= Fraction(1, 2) or expert_review >= Fraction(1, 2))
    lab_required = screening_ok and (lab_score >= Fraction(1, 2))
    check("SYNTHETIC fixture 2: expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC fixture 2: expert-only fails lab-required reading", lab_required is False)
    check("SYNTHETIC fixture 2: opposite verdicts from the disjunction", or_reading != lab_required)

    # Fixture 3: ranking flips with unstated stage weighting (scores out of 10).
    def weighted(screen, lab_s, w_screen, w_lab):
        return w_screen * screen + w_lab * lab_s

    x = (Fraction(9), Fraction(1))   # strong screening, weak lab
    y = (Fraction(5), Fraction(5))   # balanced
    x_a = weighted(x[0], x[1], Fraction(9), Fraction(1))   # 82
    y_a = weighted(y[0], y[1], Fraction(9), Fraction(1))   # 50
    x_b = weighted(x[0], x[1], Fraction(1), Fraction(9))   # 18
    y_b = weighted(y[0], y[1], Fraction(1), Fraction(9))   # 50
    check("SYNTHETIC fixture 3: screening-heavy weighting ranks X>Y (82>50)", x_a > y_a,
          f"X={x_a} Y={y_a}")
    check("SYNTHETIC fixture 3: lab-heavy weighting ranks X<Y (18<50)", x_b < y_b,
          f"X={x_b} Y={y_b}")
    check("SYNTHETIC fixture 3: rank flip across weightings", (x_a > y_a) != (x_b > y_b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="skip network checks")
    args = parser.parse_args()

    catalog_checks()
    if not args.offline:
        live_source_check()
    synthetic_fixtures()

    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks: {FAILURES})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
