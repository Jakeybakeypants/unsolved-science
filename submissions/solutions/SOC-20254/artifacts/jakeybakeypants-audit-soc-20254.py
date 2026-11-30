#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20254.

SOC-20254 catalogues "Collective sensemaking in the local response to a grand
challenge: Recovery, alleviation and change-oriented responses to a refugee
crisis" (2021, DOI 10.1177/00187267211004688) as tier3_hybrid_lab /
protocol_peer_review with criteria "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab confirmation or
expert review", a pending verifier (verifiers/pending/soc-20254), and a
boilerplate statement that names no hypothesis, metric, dataset, threshold,
pass bar, protocol, or stage weighting.

Modes:
  (default)  Live source check: confirm the DOI's title and year (2021) via
             Crossref and OpenAlex. HTTP 429/404 from a provider is a SKIP;
             at least one provider must confirm.
  --offline  Catalog checks against the shard record plus labeled SYNTHETIC
             exact-fraction fixtures proving the acceptance criteria give
             opposite verdicts under unstated bars/readings/weightings.

Python 3.12 standard library only. Synthetic fixtures are labeled SYNTHETIC;
no claim is made about the paper's subject matter.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/00187267211004688"
EXPECTED_TITLE = (
    "Collective sensemaking in the local response to a grand challenge: "
    "Recovery, alleviation and change-oriented responses to a refugee crisis"
)
EXPECTED_YEAR = 2021
PROBLEM_ID = "SOC-20254"

results: list[tuple[str, str]] = []


def record(name: str, status: str, detail: str = "") -> None:
    results.append((name, status))
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def title_matches(candidate: str) -> bool:
    c, e = normalize(candidate), normalize(EXPECTED_TITLE)
    return c == e or c in e or e in c


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks() -> None:
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = set()
        for key in ("published-print", "published-online", "issued"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                years.add(parts[0][0])
        # Print vs online-first years can differ (here Crossref print=2022,
        # online/catalog=2021); identity requires title match + expected year
        # present in at least one Crossref date field.
        ok = bool(titles) and title_matches(titles[0]) and EXPECTED_YEAR in years
        record("crossref title+year", "PASS" if ok else "FAIL",
               f"title={titles[0]!r} years={sorted(years)}" if titles else "no title")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        record("crossref title+year", "SKIP" if e.code in (404, 429) else "FAIL", f"HTTP {e.code}")
    except Exception as e:  # network etc.
        record("crossref title+year", "SKIP", f"{type(e).__name__}: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = title_matches(title) and year == EXPECTED_YEAR
        record("openalex title+year", "PASS" if ok else "FAIL",
               f"id={data.get('id')} title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        record("openalex title+year", "SKIP" if e.code in (404, 429) else "FAIL", f"HTTP {e.code}")
    except Exception as e:
        record("openalex title+year", "SKIP", f"{type(e).__name__}: {e}")
    record("at least one provider confirms DOI identity",
           "PASS" if confirmed >= 1 else "FAIL", f"confirmed={confirmed}")


def find_record():
    here = Path.cwd()
    for root in [here, *here.parents]:
        shard = root / "web/data/shards/social-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_checks() -> None:
    rec = find_record()
    if rec is None:
        record("catalog record present", "FAIL", "SOC-20254 not found in shard")
        return
    record("catalog record present", "PASS", f"status={rec.get('status')}")
    ver = rec.get("verification") or {}
    record("tier is tier3_hybrid_lab", "PASS" if ver.get("tier") == "tier3_hybrid_lab" else "FAIL",
           str(ver.get("tier")))
    record("adapter is protocol_peer_review",
           "PASS" if ver.get("adapter") == "protocol_peer_review" else "FAIL", str(ver.get("adapter")))
    record("verifier is pending (not implemented)",
           "PASS" if "pending" in str(ver.get("verifier_repo", "")) else "FAIL",
           str(ver.get("verifier_repo")))
    criteria = str(ver.get("criteria", ""))
    record("criteria is the generic two-stage boilerplate",
           "PASS" if criteria.startswith("Two-stage validation") else "FAIL", criteria[:80])
    statement = str(rec.get("statement", ""))
    record("statement is boilerplate (no problem content)",
           "PASS" if statement.startswith("Peer-reviewed open frontier") else "FAIL", statement[:80])
    pinning_keys = {"hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
                    "sample_size", "effect_size", "weighting", "assay", "control_group"}
    present = pinning_keys & set(ver.keys())
    record("verification object has zero pinning keys",
           "PASS" if not present else "FAIL", f"present={sorted(present)}")
    text = normalize(statement + " " + criteria)
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar", "tolerance",
                     "sample size", "assay", "control group", "effect size", "weighting",
                     "protocol", "replication"]
    named = [t for t in pinning_terms if t in text]
    record("statement+criteria name no pinning term",
           "PASS" if not named else "FAIL", f"named={named}")

    # --- SYNTHETIC fixtures (exact fractions; labeled synthetic) ---
    def verdict(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    record("SYNTHETIC: stage scores (7/10,3/5) pass lenient bars, fail strict bars",
           "PASS" if verdict(scores, lenient) and not verdict(scores, strict) else "FAIL",
           "opposite verdicts under unstated bars")
    record("SYNTHETIC: control (9/10,9/10) passes both bar sets",
           "PASS" if verdict((Fraction(9, 10), Fraction(9, 10)), lenient)
           and verdict((Fraction(9, 10), Fraction(9, 10)), strict) else "FAIL")
    record("SYNTHETIC: control (0,0) fails both bar sets",
           "PASS" if not verdict((Fraction(0), Fraction(0)), lenient)
           and not verdict((Fraction(0), Fraction(0)), strict) else "FAIL")

    lab, expert = Fraction(0), Fraction(1)
    or_reading = (lab >= Fraction(1, 2)) or (expert >= Fraction(1, 2))
    lab_required = lab >= Fraction(1, 2)
    record("SYNTHETIC: expert-only submission flips on lab-vs-expert disjunction",
           "PASS" if or_reading and not lab_required else "FAIL",
           "passes OR-reading, fails lab-required reading")

    def weighted(x, y, w):
        return x * w[0] + y * w[1]

    X, Y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    w1, w2 = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    flip = weighted(*X, w1) > weighted(*Y, w1) and weighted(*X, w2) < weighted(*Y, w2)
    record("SYNTHETIC: stage-weighting rank flip X(9,1) vs Y(5,5)",
           "PASS" if flip else "FAIL",
           f"w=(9,1): {weighted(*X, w1)}>{weighted(*Y, w1)}; w=(1,9): {weighted(*X, w2)}<{weighted(*Y, w2)}")


def main() -> int:
    if "--offline" in sys.argv[1:]:
        offline_checks()
    else:
        live_checks()
    failed = [n for n, s in results if s == "FAIL"]
    overall = "PASS" if not failed else "FAIL"
    print(f"OVERALL: {overall}")
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
