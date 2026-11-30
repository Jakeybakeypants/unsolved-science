#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20288.

SOC-20288: "A Grand Challenge: Immortal Information and Through-Life
Knowledge Management (KIM)" (2008; DOI 10.2218/ijdc.v1i1.5).

Live mode (default): verify the source identity (title + year) via the
Crossref and OpenAlex APIs. HTTP 429/404 from a provider is treated as
SKIP; at least one provider must confirm title and year.

Offline mode (--offline): check the catalog record itself (tier, adapter,
pending verifier, boilerplate statement, absence of any pinning keys or
pinning terms) and demonstrate, with exact labeled SYNTHETIC fixtures
(Fractions, no floating point), that the tier3 criteria as written give
opposite verdicts for identical work depending on unstated pass bars, on
the unresolved "lab confirmation or expert review" disjunction, and on
unstated stage weighting.

Synthetic fixtures are labeled SYNTHETIC. No claim about the source
paper's subject matter is made. Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.2218/ijdc.v1i1.5"
EXPECTED_YEAR = 2008
TITLE_NEEDLE = "immortal information"

PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "passbar",
    "tolerance", "sample_size", "assay", "control_group", "effect_size",
    "protocol", "baseline", "bound", "weighting", "weights",
}
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "protocol", "baseline", "weighting",
]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network errors etc.
        return "SKIP", f"Crossref unreachable: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    year = None
    for key in ("issued", "published", "published-print", "published-online", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    ok = TITLE_NEEDLE in title.lower() and year == EXPECTED_YEAR
    return ("PASS" if ok else "FAIL"), f"Crossref title={title!r} year={year}"


def check_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex unreachable: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    ok = TITLE_NEEDLE in title.lower() and year == EXPECTED_YEAR
    return ("PASS" if ok else "FAIL"), f"OpenAlex title={title!r} year={year} id={data.get('id')}"


def live():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"{name}: {status} ({detail})")
        results.append(status)
    confirmed = results.count("PASS")
    failed = results.count("FAIL")
    if confirmed >= 1 and failed == 0:
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


def catalog_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == "SOC-20288":
            return it
    raise SystemExit("SOC-20288 not found in shard")


def offline():
    ok = True

    def check(label, cond):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'}: {label}")
        ok = ok and cond

    rec = catalog_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("catalog adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending (verifiers/pending/soc-20288)",
          ver.get("verifier_repo") == "verifiers/pending/soc-20288")
    check("criteria demand two-stage validation with lab confirmation or expert review",
          "Two-stage validation" in criteria and "lab confirmation or expert review" in criteria)
    check("statement is boilerplate ('Peer-reviewed open frontier')",
          "Peer-reviewed open frontier" in statement)
    check("verification object has zero pinning keys",
          not (set(ver.keys()) & PINNING_KEYS))
    haystack = (statement + " " + criteria).lower()
    check("statement+criteria name no pinning term (hypothesis/metric/dataset/...)",
          not any(t in haystack for t in PINNING_TERMS))

    # ---- SYNTHETIC fixtures (exact fractions; illustrative only) ----
    def two_stage_pass(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    # Fixture 1: one fixed submission, opposite verdicts under unstated bars.
    sub = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC fixture 1: scores (7/10,3/5) pass lenient bars (1/2,1/2)",
          two_stage_pass(sub, lenient))
    check("SYNTHETIC fixture 1: same scores fail strict bars (4/5,3/4)",
          not two_stage_pass(sub, strict))
    check("SYNTHETIC control: (9/10,9/10) passes both bar sets",
          two_stage_pass((Fraction(9, 10), Fraction(9, 10)), lenient)
          and two_stage_pass((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC control: (0,0) fails both bar sets",
          not two_stage_pass((Fraction(0), Fraction(0)), lenient)
          and not two_stage_pass((Fraction(0), Fraction(0)), strict))

    # Fixture 2: the "lab confirmation or expert review" disjunction.
    lab, expert = Fraction(0), Fraction(1)
    or_reading = (lab >= 1) or (expert >= 1)
    lab_required = lab >= 1
    check("SYNTHETIC fixture 2: expert-only (lab 0, expert 1) passes OR-reading",
          or_reading)
    check("SYNTHETIC fixture 2: expert-only fails lab-required reading",
          not lab_required)

    # Fixture 3: rank flip under two admissible stage weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    def combine(s, w):
        return s[0] * w[0] + s[1] * w[1]
    check("SYNTHETIC fixture 3: weighting (9/10,1/10) ranks X(41/50) > Y(1/2)",
          combine(x, w1) == Fraction(41, 50) and combine(x, w1) > combine(y, w1))
    check("SYNTHETIC fixture 3: weighting (1/10,9/10) ranks X(9/50) < Y(1/2)",
          combine(x, w2) == Fraction(9, 50) and combine(x, w2) < combine(y, w2))

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
