#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20233 (Unsolved Science).

SOC-20233 is "Hope Cultures in Organizations: Tackling the Grand Challenge
of Commercial Sex Exploitation" (2021, DOI 10.1177/00018392211055506), a
conceptual organizational-behavior paper. The catalog grades it
tier3_hybrid_lab / protocol_peer_review with criteria "Two-stage
validation: reproducible in-silico / analytical screening followed by
experimental lab confirmation or expert review", verifier
verifiers/pending/soc-20233.

Live mode (default): verifies the source identity against Crossref and
OpenAlex (title + year). A provider returning 404/429 or a network error
is treated as SKIP; at least one provider must confirm.

Offline mode (--offline): reads the catalog entry from
web/data/shards/social-sciences.json, checks that the entry pins no
hypothesis/metric/dataset/protocol/pass bar, and proves with exact
SYNTHETIC fixtures (labeled synthetic; exact fractions) that one and the
same submission receives opposite verdicts under two readings that are
both consistent with the written criteria. No claim about the paper's
subject matter is made.

Python 3.12 standard library only. Exit code 0 iff OVERALL: PASS.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20233"
DOI = "10.1177/00018392211055506"
EXPECTED_TITLE = (
    "Hope Cultures in Organizations: Tackling the Grand Challenge "
    "of Commercial Sex Exploitation"
)
EXPECTED_YEAR = 2021
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20233"

PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "tolerance",
    "sample size",
    "assay",
    "control group",
    "effect size",
]
PINNING_KEYS = {
    "hypothesis",
    "metric",
    "dataset",
    "protocol",
    "threshold",
    "pass_bar",
    "pass_bars",
    "tolerance",
    "sample_size",
    "assay",
    "stage_weighting",
    "weights",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def norm_title(s):
    return " ".join((s or "").lower().replace("\u2013", "-").replace("\u2014", "-").split())


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "muse-unsolved-science-audit/1.0 "
            "(mailto:jakeybakeypants@users.noreply.github.com)"
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(
            "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        )
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("crossref title+year", ok, f"title={title!r} year={year}")
        if ok:
            confirmed += 1
    except Exception as exc:  # 404/429/network -> SKIP this provider
        print(f"SKIP  crossref ({exc})")
    # OpenAlex
    try:
        data = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
        title = data.get("title") or ""
        year = data.get("publication_year")
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check(
            "openalex title+year",
            ok,
            f"id={data.get('id')} title={title!r} year={year} "
            f"cited_by_count={data.get('cited_by_count')}",
        )
        if ok:
            confirmed += 1
    except Exception as exc:
        print(f"SKIP  openalex ({exc})")
    check("at least one provider confirms identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


def find_catalog_entry():
    here = Path(__file__).resolve()
    candidates = []
    for parent in here.parents:
        candidates.append(parent / "web" / "data" / "shards" / "social-sciences.json")
    candidates.append(Path.cwd() / "web" / "data" / "shards" / "social-sciences.json")
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", [])
            )
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def verdict(screening, lab, screen_bar, lab_bar):
    return screening >= screen_bar and lab >= lab_bar


def offline_check():
    entry = find_catalog_entry()
    check("catalog entry found", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER, str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == EXPECTED_ADAPTER,
          str(ver.get("adapter")))
    check("verifier is pending", ver.get("verifier_repo") == EXPECTED_VERIFIER,
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("criteria demand two-stage validation with lab confirmation",
          "lab confirmation" in criteria.lower(), criteria[:80])
    text = ((entry.get("statement") or "") + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", not present,
          f"present={present}" if present else "none of " + ",".join(PINNING_TERMS))
    pinning_keys = sorted(set(ver.keys()) & PINNING_KEYS)
    check("verification object has no pinning keys", not pinning_keys,
          f"keys={sorted(ver.keys())}")
    src = ((entry.get("sources") or [{}])[0].get("url") or "")
    check("catalog source is the DOI", DOI in src, src)

    # --- SYNTHETIC fixtures (exact fractions; labeled synthetic) ---
    print("--- SYNTHETIC fixtures (exact fractions, no real submission) ---")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s, l = Fraction(7, 10), Fraction(3, 5)
    check("SYNTHETIC scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          verdict(s, l, *lenient))
    check("SYNTHETIC scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not verdict(s, l, *strict))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          verdict(Fraction(9, 10), Fraction(9, 10), *lenient)
          and verdict(Fraction(9, 10), Fraction(9, 10), *strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not verdict(Fraction(0), Fraction(0), *lenient)
          and not verdict(Fraction(0), Fraction(0), *strict))
    # Disjunction: "lab confirmation or expert review"
    lab_score, expert_score = Fraction(0), Fraction(1)
    or_reading = lab_score >= Fraction(1, 2) or expert_score >= Fraction(1, 2)
    lab_required = lab_score >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading",
          not lab_required)
    # Stage weighting rank flip
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(5, 10), Fraction(5, 10))
    def weighted(pair, w_screen):
        return w_screen * pair[0] + (1 - w_screen) * pair[1]
    x1, y1 = weighted(x, Fraction(9, 10)), weighted(y, Fraction(9, 10))
    x2, y2 = weighted(x, Fraction(1, 10)), weighted(y, Fraction(1, 10))
    check("SYNTHETIC rank flip: screening-weighted X>Y (82>50)",
          x1 == Fraction(82, 100) and y1 == Fraction(50, 100) and x1 > y1,
          f"X={x1} Y={y1}")
    check("SYNTHETIC rank flip: lab-weighted X<Y (18<50)",
          x2 == Fraction(18, 100) and y2 == Fraction(50, 100) and x2 < y2,
          f"X={x2} Y={y2}")


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    ok = all(passed for _, passed in results) and results
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
