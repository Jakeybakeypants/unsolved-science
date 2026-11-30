#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20319.

"The grand challenge for psychology: integrate and fire!"
(Frontiers in Psychology, 2010, DOI 10.3389/fpsyg.2010.00012)

Live mode (default): verifies the source identity (title + year) via the
Crossref and OpenAlex APIs. A provider returning 429/404 (or any network
error) is treated as SKIP; at least one provider must confirm.

Offline mode (--offline): reads the catalog record from
web/data/shards/social-sciences.json and checks the audit angle directly
against the record (tier, adapter, pending verifier, boilerplate statement,
zero pinning keys, no pinning terms in statement+criteria), then runs exact
SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic) proving
that the written tier3 criteria admit opposite verdicts on identical
evidence: unstated pass bars, the unresolved "lab confirmation or expert
review" disjunction, and unstated stage weighting.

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

DOI = "10.3389/fpsyg.2010.00012"
EXPECTED_TITLE = "The grand challenge for psychology: integrate and fire!"
EXPECTED_YEAR = 2010
PROBLEM_ID = "SOC-20319"

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def normalize_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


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
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        year = None
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                year = parts[0]
                break
        ok_title = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        ok_year = year == EXPECTED_YEAR
        if check("crossref title+year", ok_title and ok_year, f"title={title!r} year={year}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] crossref -- HTTP {e.code}")
    except Exception as e:  # network errors etc. are SKIP, not FAIL
        print(f"[SKIP] crossref -- {type(e).__name__}: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok_title = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        ok_year = year == EXPECTED_YEAR
        if check("openalex title+year", ok_title and ok_year, f"title={title!r} year={year}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] openalex -- HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] openalex -- {type(e).__name__}: {e}")
    check("at least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "social-sciences.json"
        if cand.exists():
            return cand
    cand = Path("web/data/shards/social-sciences.json")
    return cand if cand.exists() else None


def offline_check():
    shard = find_shard()
    if not check("catalog shard located", shard is not None, str(shard)):
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not check("catalog record present", rec is not None):
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20319", str(ver.get("verifier_repo")))
    check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("catalog title matches", normalize_title(rec.get("title")) == normalize_title(EXPECTED_TITLE), str(rec.get("title")))
    pinning_keys = {"hypothesis", "metric", "dataset", "threshold", "pass_bar", "pass_threshold",
                    "protocol", "sample_size", "assay", "control_group", "effect_size",
                    "tolerance", "weights", "stage_weights", "baseline"}
    present = pinning_keys & set(ver.keys())
    check("verification object has zero pinning keys", not present, f"present={sorted(present)}")
    text = (rec.get("statement") or "") + " " + (ver.get("criteria") or "")
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar", "tolerance",
                     "sample size", "assay", "control group", "effect size", "baseline",
                     "protocol:", "weight"]
    found = [t for t in pinning_terms if t in text.lower()]
    check("statement+criteria name no pinning term", not found, f"found={found}")
    check("statement is boilerplate",
          (rec.get("statement") or "").startswith("Peer-reviewed open frontier"),
          (rec.get("statement") or "")[:60])

    # ---- SYNTHETIC fixtures (exact fractions; illustrative, not real data) ----
    print("SYNTHETIC fixtures (exact Fraction arithmetic; no real measurements):")

    def verdict(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    # (1) Unstated pass bars: same scores, opposite verdicts.
    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("synthetic: (7/10,3/5) passes lenient bars (1/2,1/2)", verdict(scores, lenient) is True)
    check("synthetic: (7/10,3/5) fails strict bars (4/5,3/4)", verdict(scores, strict) is False)
    # Controls: extreme scores agree under both readings.
    check("synthetic control: (9/10,9/10) passes both bar sets",
          verdict((Fraction(9, 10), Fraction(9, 10)), lenient) and verdict((Fraction(9, 10), Fraction(9, 10)), strict))
    check("synthetic control: (0,0) fails both bar sets",
          not verdict((Fraction(0), Fraction(0)), lenient) and not verdict((Fraction(0), Fraction(0)), strict))

    # (2) Unresolved disjunction: expert-review-only submission.
    lab, expert = Fraction(0), Fraction(1)
    or_reading = (lab >= Fraction(1, 2)) or (expert >= Fraction(1, 2))
    lab_required = (lab >= Fraction(1, 2)) and (expert >= Fraction(1, 2))
    check("synthetic: expert-only passes OR reading", or_reading is True)
    check("synthetic: expert-only fails lab-required reading", lab_required is False)

    # (3) Unstated stage weighting: rank flip between X(9,1) and Y(5,5).
    def weighted(x, y, w1, w2):
        return w1 * x + w2 * y

    x = weighted(9, 1, 9, 1)   # 82
    y = weighted(5, 5, 9, 1)   # 50
    check("synthetic: weighting (9,1) ranks X(9,1)=82 above Y(5,5)=50", x == 82 and y == 50 and x > y)
    x2 = weighted(9, 1, 1, 9)  # 18
    y2 = weighted(5, 5, 1, 9)  # 50
    check("synthetic: weighting (1,9) ranks X(9,1)=18 below Y(5,5)=50", x2 == 18 and y2 == 50 and x2 < y2)


def main():
    if "--offline" in sys.argv[1:]:
        offline_check()
    else:
        live_check()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks: {', '.join(FAILURES)})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
