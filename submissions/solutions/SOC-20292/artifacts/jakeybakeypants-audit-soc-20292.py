#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20292.

Problem: SOC-20292 -- "Proactive Corporate Sustainability via Social
Innovation--A Case Study of the Hennes & Mauritz Grand Challenge in
Bangladesh" (2022, DOI 10.3390/su14020599), graded tier3_hybrid_lab /
protocol_peer_review with two-stage lab-confirmation criteria.

Live mode (default): verifies the source identity (title + year) against
Crossref and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404 and
network errors are treated as SKIP for that provider.

Offline mode (--offline): checks the catalog record itself and runs
SYNTHETIC exact-fraction fixtures proving that the stated criteria admit
opposite verdicts on identical evidence (unstated pass bars, unresolved
lab-vs-expert-review disjunction, unspecified stage weighting).

All fixtures are SYNTHETIC and labeled as such. No claim about the paper's
subject matter is made. Python 3.12 standard library only.

Prints "OVERALL: PASS" and exits 0 on success; exits 1 otherwise.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.3390/su14020599"
EXPECTED_YEAR = 2022
TITLE_KEYS = ["proactive corporate sustainability", "hennes", "bangladesh"]
PROBLEM_ID = "SOC-20292"
SHARD_REL = Path("web/data/shards/social-sciences.json")

failures = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        failures.append(label)
    return ok


def normalize(text):
    return " ".join(text.lower().replace("\u2014", " ").replace("-", " ").split())


def title_matches(title):
    t = normalize(title or "")
    return all(k in t for k in TITLE_KEYS)


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0

    # --- Crossref ---
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title = titles[0] if titles else ""
        year = None
        for key in ("published", "issued", "published-print", "published-online"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok = title_matches(title) and year == EXPECTED_YEAR
        check("Crossref title+year", ok, f"title={title!r} year={year}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            check("Crossref fetch", False, f"HTTP {e.code}")
    except Exception as e:  # network errors etc.
        print(f"[SKIP] Crossref unavailable: {e}")

    # --- OpenAlex ---
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        ok = title_matches(title) and year == EXPECTED_YEAR
        check("OpenAlex title+year", ok, f"title={title!r} year={year}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            check("OpenAlex fetch", False, f"HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] OpenAlex unavailable: {e}")

    check(">=1 provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed}")


def find_shard():
    candidates = []
    try:
        here = Path(__file__).resolve()
        candidates.append(here.parents[4] / SHARD_REL)
    except Exception:
        pass
    candidates.append(Path.cwd() / SHARD_REL)
    for c in candidates:
        if c.exists():
            return c
    return None


def offline_checks():
    shard = find_shard()
    check("catalog shard located", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record found", rec is not None, PROBLEM_ID)
    if rec is None:
        return

    check("record title names the case study",
          "Hennes & Mauritz" in rec.get("title", "") and
          "Bangladesh" in rec.get("title", ""), rec.get("title", ""))
    check("record year is 2022", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("record source is the DOI", DOI in src, src)

    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier is pending (not implemented)",
          ver.get("verifier_repo") == "verifiers/pending/soc-20292",
          str(ver.get("verifier_repo")))

    pinning_keys = {
        "hypothesis", "claim", "metric", "dataset", "data", "threshold",
        "pass_bar", "pass_threshold", "tolerance", "sample_size", "assay",
        "control_group", "effect_size", "protocol", "stage_weights",
        "weighting", "scoring", "rubric",
    }
    present = pinning_keys & set(ver.keys())
    check("verification object has zero pinning keys", not present,
          f"present={sorted(present)} keys={sorted(ver.keys())}")

    text = normalize((rec.get("statement") or "") + " " +
                     (ver.get("criteria") or ""))
    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar",
        "tolerance", "sample size", "assay", "control group",
        "effect size", "weighting", "rubric", "score of at least",
        "at least", "%", "percent",
    ]
    found = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", not found,
          f"found={found}")
    check("criteria contain unresolved 'or expert review' disjunction",
          "or expert review" in text, ver.get("criteria", ""))

    # ---- SYNTHETIC fixtures (exact fractions, labeled synthetic) ----
    print("--- SYNTHETIC fixtures (not real evidence) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC (7/10,3/5) passes lenient bars, fails strict bars",
          two_stage(s, lenient) and not two_stage(s, strict),
          f"lenient={two_stage(s, lenient)} strict={two_stage(s, strict)}")

    hi = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage(hi, lenient) and two_stage(hi, strict))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage(lo, lenient) and not two_stage(lo, strict))

    lab, expert = Fraction(0), Fraction(1)
    or_reading = (lab >= Fraction(1, 2)) or (expert >= Fraction(1, 2))
    lab_required = lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading, fails lab-required",
          or_reading and not lab_required,
          f"or={or_reading} lab_required={lab_required}")

    def weighted(x, w):
        return w[0] * x[0] + w[1] * x[1]

    X = (Fraction(9), Fraction(1))
    Y = (Fraction(5), Fraction(5))
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    x1, y1 = weighted(X, w1), weighted(Y, w1)   # 82/10 vs 50/10
    x2, y2 = weighted(X, w2), weighted(Y, w2)   # 18/10 vs 50/10
    check("SYNTHETIC stage-weighting rank flip X(9,1) vs Y(5,5)",
          x1 > y1 and x2 < y2,
          f"stage1-heavy X={x1} Y={y1}; stage2-heavy X={x2} Y={y2} "
          f"(x10: {x1*10}>{y1*10} vs {x2*10}<{y2*10})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog + synthetic fixture checks only")
    args = ap.parse_args()

    if args.offline:
        offline_checks()
    else:
        live_checks()

    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing: {failures})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
