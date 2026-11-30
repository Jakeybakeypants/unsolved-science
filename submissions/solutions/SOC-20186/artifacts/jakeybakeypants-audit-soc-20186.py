#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20186.

SOC-20186 is "Indigenous perspectives for strengthening social responses to
global environmental changes: A response to the social work grand challenge
on environmental change" (2019, DOI 10.1080/10705422.2019.1658677).

The catalog grades it tier3_hybrid_lab / protocol_peer_review requiring
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review", with a boilerplate
statement, no hypothesis/metric/dataset/protocol named, and a pending
verifier. This artifact verifies the source identity live (Crossref +
OpenAlex) and proves, with labeled SYNTHETIC exact fixtures, that the
criterion yields opposite verdicts under different unstated bars and under
both readings of its own disjunction. No social-work or environmental claim
is made.
"""
import argparse
import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1080/10705422.2019.1658677"
EXPECTED_TITLE = ("Indigenous perspectives for strengthening social responses "
                  "to global environmental changes: A response to the social "
                  "work grand challenge on environmental change")
EXPECTED_YEAR = 2019
CATALOG_TITLE = EXPECTED_TITLE

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
    "intervention", "population", "sample", "endpoint", "effect size",
    "p-value", "confidence interval", "randomized", "control group",
    "measurement", "variable",
]
PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
    "intervention", "population", "endpoint", "variable", "sample_size",
    "pass_bar", "success_criterion",
}


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_check():
    ok = True
    confirmed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        title = (d.get("title") or [""])[0]
        year = ((d.get("published") or d.get("issued") or {})
                .get("date-parts", [[None]])[0][0])
        match = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        print(f"Crossref: title={title!r} year={year} -> "
              f"{'PASS' if match else 'FAIL'}")
        ok = ok and match
        confirmed += bool(match)
    except Exception as e:
        print(f"Crossref: SKIP ({e})")
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = d.get("title") or ""
        year = d.get("publication_year")
        match = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        print(f"OpenAlex: title={title!r} year={year} id={d.get('id')} -> "
              f"{'PASS' if match else 'FAIL'}")
        ok = ok and match
        confirmed += bool(match)
    except Exception as e:
        print(f"OpenAlex: SKIP ({e})")
    if confirmed == 0:
        print("Live source check: FAIL (no provider confirmed)")
        return False
    print(f"Live source check: {'PASS' if ok else 'FAIL'} "
          f"({confirmed} provider(s) confirmed)")
    return ok


def catalog_check():
    ok = True
    shard = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "social-sciences.json"
    if not shard.exists():
        print(f"Catalog check: FAIL (shard not found: {shard})")
        return False
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == "SOC-20186"), None)
    if entry is None:
        print("Catalog check: FAIL (SOC-20186 not in shard)")
        return False
    v = entry.get("verification") or {}
    checks = [
        ("title matches", norm(entry.get("title")) == norm(CATALOG_TITLE)),
        ("status open", entry.get("status") == "open"),
        ("year 2019", entry.get("publication_year") == EXPECTED_YEAR),
        ("tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab"),
        ("protocol_peer_review", v.get("adapter") == "protocol_peer_review"),
        ("verifier pending",
         v.get("verifier_repo") == "verifiers/pending/soc-20186"),
        ("lab-confirmation criteria",
         "experimental lab confirmation" in (v.get("criteria") or "")),
        ("boilerplate statement",
         (entry.get("statement") or "").startswith("Peer-reviewed open frontier")),
    ]
    for name, passed in checks:
        print(f"Catalog check {name}: {'PASS' if passed else 'FAIL'}")
        ok = ok and passed
    text = norm((entry.get("statement") or "") + " " + (v.get("criteria") or ""))
    found_terms = [t for t in PINNING_TERMS
                   if re.search(r"\b" + re.escape(t) + r"\b", text)]
    found_keys = sorted(PINNING_KEYS & set(v.keys()))
    print(f"Pinning terms in statement+criteria: {found_terms}")
    print(f"Pinning keys in verification object: {found_keys}")
    if found_terms or found_keys:
        print("Catalog check no-pinning: FAIL")
        ok = False
    else:
        print("Catalog check no-pinning: PASS")
    return ok


def offline_test():
    ok = True
    ok = catalog_check() and ok

    # SYNTHETIC fixture 1: two-stage bars. Same screening/lab scores pass
    # lenient bars, fail strict bars -> opposite verdicts, nothing pinned.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)

    def two_stage(s, l, s_bar, l_bar):
        return s >= s_bar and l >= l_bar

    lenient = two_stage(screening, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(screening, lab, Fraction(4, 5), Fraction(3, 4))
    print(f"SYNTHETIC fixture 1: screening={screening} lab={lab} "
          f"lenient(1/2,1/2)={lenient} strict(4/5,3/4)={strict}")
    if not (lenient and not strict):
        print("SYNTHETIC fixture 1: FAIL")
        ok = False
    else:
        print("SYNTHETIC fixture 1: PASS (opposite verdicts)")

    # SYNTHETIC fixture 2: zero control fails every bar.
    zero = two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
    print(f"SYNTHETIC fixture 2: zero control passes={zero}")
    if zero:
        print("SYNTHETIC fixture 2: FAIL")
        ok = False
    else:
        print("SYNTHETIC fixture 2: PASS (control)")

    # SYNTHETIC fixture 3: the criterion's own disjunction
    # ("lab confirmation or expert review") flips an expert-only submission.
    has_lab = False
    has_expert = True
    or_reading = has_lab or has_expert
    lab_required = has_lab
    print(f"SYNTHETIC fixture 3: expert-only submission "
          f"or-reading={or_reading} lab-required={lab_required}")
    if not (or_reading and not lab_required):
        print("SYNTHETIC fixture 3: FAIL")
        ok = False
    else:
        print("SYNTHETIC fixture 3: PASS (disjunction flip)")

    # SYNTHETIC fixture 4: metric rank flip across weightings.
    x = (9, 1)
    y = (5, 5)

    def score(p, w):
        return p[0] * w[0] + p[1] * w[1]

    w1, w2 = (9, 1), (1, 9)
    print(f"SYNTHETIC fixture 4: X{w1}={score(x, w1)} Y{w1}={score(y, w1)}; "
          f"X{w2}={score(x, w2)} Y{w2}={score(y, w2)}")
    if not (score(x, w1) > score(y, w1) and score(x, w2) < score(y, w2)):
        print("SYNTHETIC fixture 4: FAIL")
        ok = False
    else:
        print("SYNTHETIC fixture 4: PASS (rank flip)")

    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run only the offline exact test")
    args = ap.parse_args()
    results = []
    if not args.offline:
        results.append(live_check())
    results.append(offline_test())
    overall = all(results)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
