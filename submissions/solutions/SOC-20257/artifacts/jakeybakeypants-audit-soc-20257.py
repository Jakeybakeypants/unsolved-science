#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20257 (Unsolved Science).

SOC-20257 catalogs "Mobilizing the power of higher education to tackle the
grand challenge of sustainability: Lessons from novel initiatives" (2016,
DOI 10.12952/journal.elementa.000090) as tier3_hybrid_lab / protocol_peer_review
with criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review" and a
pending verifier (verifiers/pending/soc-20257). The statement is boilerplate
("Peer-reviewed open frontier (2016, 39 citations) in Education > Higher
Education...") and neither the statement nor the criteria name any hypothesis,
metric, dataset, threshold, pass bar, or protocol.

Live mode: verify the DOI's title and year against Crossref and OpenAlex
(at least one provider must confirm; HTTP 429/404 count as SKIP).
Offline mode (--offline): verify the catalog record itself, then demonstrate
with labeled SYNTHETIC exact-fraction fixtures that the unstated bars and the
unresolved "lab confirmation or expert review" disjunction admit opposite
verdicts for identical inputs.

Python 3.12 standard library only. No claim is made about the paper's subject
matter; all numeric fixtures are synthetic and labeled as such.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.12952/journal.elementa.000090"
EXPECTED_YEAR = 2016
TITLE_FRAGMENT = "mobilizing the power of higher education"

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "tolerance",
    "sample size", "assay", "control group", "effect size", "protocol",
    "baseline",
]
KNOWN_VERIFICATION_KEYS = {"tier", "adapter", "verifier_repo", "criteria",
                           "compute_runs_on"}


def http_get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    try:
        data = http_get_json(f"https://api.crossref.org/works/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return ("SKIP", f"Crossref HTTP {e.code}")
        return ("FAIL", f"Crossref HTTP {e.code}")
    except Exception as e:  # network errors etc.
        return ("SKIP", f"Crossref unavailable: {e}")
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    year = None
    for key in ("published", "issued", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    ok = TITLE_FRAGMENT in title.lower() and year == EXPECTED_YEAR
    return ("PASS" if ok else "FAIL",
            f"Crossref title={title!r} year={year}")


def check_openalex():
    try:
        data = http_get_json(f"https://api.openalex.org/works/doi:{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return ("SKIP", f"OpenAlex HTTP {e.code}")
        return ("FAIL", f"OpenAlex HTTP {e.code}")
    except Exception as e:
        return ("SKIP", f"OpenAlex unavailable: {e}")
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    ok = TITLE_FRAGMENT in title.lower() and year == EXPECTED_YEAR
    return ("PASS" if ok else "FAIL",
            f"OpenAlex title={title!r} year={year} id={data.get('id')}")


def live():
    results = [check_crossref(), check_openalex()]
    for status, detail in results:
        print(f"{status}: {detail}")
    passes = sum(1 for s, _ in results if s == "PASS")
    fails = sum(1 for s, _ in results if s == "FAIL")
    ok = passes >= 1 and fails == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"({passes} provider(s) confirmed, {fails} failed)")
    return 0 if ok else 1


def find_shard():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web/data/shards/social-sciences.json",
        Path("web/data/shards/social-sciences.json"),
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def catalog_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == "SOC-20257":
            return it
    return None


def check(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}: {name}" + (f" — {detail}" if detail else ""))
    return bool(cond)


def offline():
    ok = True
    rec = catalog_record()
    ok &= check("catalog record SOC-20257 found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1
    ver = rec.get("verification") or {}
    ok &= check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
                str(ver.get("tier")))
    ok &= check("adapter is protocol_peer_review",
                ver.get("adapter") == "protocol_peer_review",
                str(ver.get("adapter")))
    ok &= check("verifier is pending",
                str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
                str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    statement = rec.get("statement") or ""
    ok &= check("criteria demand two-stage validation",
                "Two-stage validation" in criteria, criteria[:60])
    ok &= check("statement is boilerplate frontier text",
                statement.startswith("Peer-reviewed open frontier"),
                statement[:60])
    ok &= check("verification object has zero pinning keys",
                set(ver.keys()) <= KNOWN_VERIFICATION_KEYS,
                f"keys={sorted(ver.keys())}")
    blob = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in blob]
    ok &= check("statement+criteria name no pinning term", not present,
                f"present={present}")

    # ---- SYNTHETIC fixtures (exact fractions; not measurements) ----
    print("SYNTHETIC fixtures (exact fractions, illustrative only):")

    def two_stage(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    mid = (Fraction(7, 10), Fraction(3, 5))
    ok &= check("SYNTHETIC mid scores pass lenient bars",
                two_stage(mid, lenient) is True, f"{mid} vs {lenient}")
    ok &= check("SYNTHETIC same mid scores fail strict bars (opposite verdict)",
                two_stage(mid, strict) is False, f"{mid} vs {strict}")
    ok &= check("SYNTHETIC control (9/10,9/10) passes both bar sets",
                two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
                and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    ok &= check("SYNTHETIC control (0,0) fails both bar sets",
                not two_stage((Fraction(0), Fraction(0)), lenient)
                and not two_stage((Fraction(0), Fraction(0)), strict))

    def or_reading(lab, expert):
        return lab >= Fraction(1, 2) or expert >= Fraction(1, 2)

    def lab_required(lab, expert):
        return lab >= Fraction(1, 2) and expert >= Fraction(1, 2)

    ok &= check("SYNTHETIC expert-only (lab 0, expert 1) passes OR-reading",
                or_reading(Fraction(0), Fraction(1)) is True)
    ok &= check("SYNTHETIC expert-only fails lab-required reading (flip)",
                lab_required(Fraction(0), Fraction(1)) is False)

    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights))

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(5, 10), Fraction(5, 10))
    w1 = (Fraction(9, 10), Fraction(1, 10))
    w2 = (Fraction(1, 10), Fraction(9, 10))
    ok &= check("SYNTHETIC rank flip: X>Y under screening-heavy weights",
                weighted(x, w1) > weighted(y, w1),
                f"X={weighted(x, w1)} Y={weighted(y, w1)}")
    ok &= check("SYNTHETIC rank flip: X<Y under confirmation-heavy weights",
                weighted(x, w2) < weighted(y, w2),
                f"X={weighted(x, w2)} Y={weighted(y, w2)}")

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures, no network")
    args = ap.parse_args()
    return offline() if args.offline else live()


if __name__ == "__main__":
    sys.exit(main())
