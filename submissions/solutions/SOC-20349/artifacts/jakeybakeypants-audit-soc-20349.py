#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20349 (Unsolved Science).

Catalog entry SOC-20349 grades the 2009 Academic Medicine "Perspective"
piece "Perspective: A Grand Challenge to Academic Medicine: Speak Out on
Gay Rights" (DOI 10.1097/acm.0b013e3181a3de9c) as tier3_hybrid_lab with
the generic two-stage criteria "reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review",
while the statement is boilerplate and the verifier is pending.

Live mode (default): verify the source identity (title + year) through
Crossref and OpenAlex. At least one provider must confirm; HTTP 429/404
or network errors are treated as SKIP for that provider.

Offline mode (--offline): verify the catalog record itself and run
labeled SYNTHETIC fixtures (exact fractions) showing that the criteria
as written admit opposite verdicts for the same submission, because no
hypothesis, metric, dataset, threshold, pass bar, protocol, or stage
weighting is named.

Python 3.12 standard library only. No claim is made about the paper's
subject matter; the fixtures are synthetic and labeled as such.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1097/acm.0b013e3181a3de9c"
EXPECTED_TITLE_FRAGMENT = "grand challenge to academic medicine"
EXPECTED_YEAR = 2009
PROBLEM_ID = "SOC-20349"

PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "protocol",
    "sample size",
    "assay",
    "control group",
    "effect size",
    "tolerance",
    "p-value",
    "confidence interval",
]

PINNING_KEYS = {
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass_bar",
    "protocol",
    "sample_size",
    "assay",
    "control_group",
    "effect_size",
    "tolerance",
    "weighting",
    "stage_weights",
}


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.invalid)",
            "Accept": "application/json",
        },
    )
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
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok_title = EXPECTED_TITLE_FRAGMENT in title.lower()
        ok_year = year == EXPECTED_YEAR
        print(f"Crossref: title={title!r} year={year} title_match={ok_title} year_match={ok_year}")
        if ok_title and ok_year:
            confirmed += 1
            print("Crossref: PASS")
        else:
            print("Crossref: FAIL")
    except urllib.error.HTTPError as e:
        print(f"Crossref: SKIP (HTTP {e.code})")
    except Exception as e:  # network, parse, etc.
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        work_id = (data.get("id") or "").rsplit("/", 1)[-1]
        ok_title = EXPECTED_TITLE_FRAGMENT in title.lower()
        ok_year = year == EXPECTED_YEAR
        print(f"OpenAlex: id={work_id} title={title!r} year={year} title_match={ok_title} year_match={ok_year}")
        if ok_title and ok_year:
            confirmed += 1
            print("OpenAlex: PASS")
        else:
            print("OpenAlex: FAIL")
    except urllib.error.HTTPError as e:
        print(f"OpenAlex: SKIP (HTTP {e.code})")
    except Exception as e:
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")

    if confirmed >= 1:
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL (no provider confirmed source identity)")
    return 1


def repo_root():
    here = Path(__file__).resolve()
    # submissions/solutions/<ID>/artifacts/<file> -> repo root is 4 parents up
    for cand in [here.parents[4], Path.cwd()]:
        if (cand / "web" / "data" / "shards" / "social-sciences.json").exists():
            return cand
    return here.parents[4]


def offline_check():
    failures = []

    def check(name, cond):
        print(f"{'PASS' if cond else 'FAIL'}: {name}")
        if not cond:
            failures.append(name)

    root = repo_root()
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record exists", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending", (ver.get("verifier_repo") or "").startswith("verifiers/pending/"))
    check("criteria is the generic two-stage boilerplate",
          "in-silico" in criteria and "lab confirmation or expert review" in criteria)
    check("statement is boilerplate (names no claim)",
          statement.startswith("Peer-reviewed open frontier"))
    check("verification object has zero pinning keys",
          len(PINNING_KEYS & set(ver.keys())) == 0)
    text = (statement + " " + criteria).lower()
    check("statement+criteria name no pinning term",
          not any(t in text for t in PINNING_TERMS))
    check("source is the 2009 DOI",
          (rec.get("sources") or [{}])[0].get("url", "").endswith(DOI))

    # ---- SYNTHETIC fixtures (exact fractions; no empirical claim) ----
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    mid = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC: mid submission (7/10, 3/5) passes lenient bars (1/2, 1/2)",
          two_stage(mid, lenient))
    check("SYNTHETIC: same mid submission fails strict bars (4/5, 3/4) -> opposite verdicts",
          not two_stage(mid, strict))
    high = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
          two_stage(high, lenient) and two_stage(high, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control: (0, 0) fails both bar sets",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    # Disjunction flip: "lab confirmation or expert review"
    lab, expert = Fraction(0), Fraction(1)
    or_reading = lab >= Fraction(1, 2) or expert >= Fraction(1, 2)
    lab_required = lab >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission (lab 0, expert 1) passes OR-reading",
          or_reading)
    check("SYNTHETIC: same expert-only submission fails lab-required reading -> flip",
          not lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5)
    def weighted(pair, w1):
        return pair[0] * w1 + pair[1] * (1 - w1)

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC: X(9,1) > Y(5,5) under stage-1 weight 9/10 (82 > 50)",
          weighted(x, Fraction(9, 10)) * 10 == 82 and weighted(y, Fraction(9, 10)) * 10 == 50)
    check("SYNTHETIC: X(9,1) < Y(5,5) under stage-1 weight 1/10 (18 < 50) -> rank flip",
          weighted(x, Fraction(1, 10)) * 10 == 18 and weighted(y, Fraction(1, 10)) * 10 == 50)

    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


def main(argv):
    if "--offline" in argv:
        return offline_check()
    return live_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
