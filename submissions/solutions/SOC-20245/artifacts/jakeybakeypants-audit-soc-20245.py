#!/usr/bin/env python3
"""Spec audit artifact for SOC-20245 (Unsolved Science).

Problem: SOC-20245 — "Confronting sustainability grand challenges: how do
standard-setters shape sustainability reporting standards and accountability
practices?" (2025, DOI 10.1108/aaaj-06-2024-7142).

The catalog grades this paper `tier3_hybrid_lab` with criteria "Two-stage
validation: reproducible in-silico / analytical screening followed by
experimental lab confirmation or expert review." This artifact shows that
the catalog entry itself pins no hypothesis/claim, metric, dataset,
threshold/pass bar, protocol, or stage weighting, and its verifier is
pending (verifiers/pending/soc-20245), so the literal criteria are
unfalsifiable and give opposite verdicts under unstated bars.

Modes:
  live (default): verifies the source paper's identity (title + year) for
      DOI 10.1108/aaaj-06-2024-7142 via Crossref and OpenAlex. At least one
      provider must CONFIRM; HTTP 429/404 from a provider is a SKIP.
  --offline: catalog checks against the shard record plus labeled
      SYNTHETIC exact-fraction fixtures (not measurements of the paper).

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20245"
DOI = "10.1108/aaaj-06-2024-7142"
EXPECTED_TITLE = (
    "Confronting sustainability grand challenges: how do standard-setters "
    "shape sustainability reporting standards and accountability practices?"
)
EXPECTED_YEAR = 2025
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "sustainability", "grand challenge", "standard-setter", "reporting",
    "accountability", "standard", "disclosure", "assurance",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def normalize_title(t):
    t = t.lower()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def http_get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    try:
        d = http_get_json(
            "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        )["message"]
        titles = d.get("title") or []
        years = []
        for k in ("published-print", "published-online", "issued", "created", "deposited"):
            v = d.get(k, {}).get("date-parts", [[None]])[0][0]
            if v:
                years.append(v)
        title_ok = any(
            normalize_title(t) == normalize_title(EXPECTED_TITLE) for t in titles
        )
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("live Crossref title+year", True, f"years={years}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live Crossref — HTTP {e.code}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network failure counts as skip, not confirm
        skipped += 1
        print(f"[SKIP] live Crossref — {e}")

    # OpenAlex
    try:
        d = http_get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = normalize_title(d.get("title") or "") == normalize_title(EXPECTED_TITLE)
        year_ok = d.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check(
                "live OpenAlex title+year",
                True,
                f"{d.get('id')} year={d.get('publication_year')}",
            )
        else:
            failed += 1
            check(
                "live OpenAlex title+year",
                False,
                f"title={d.get('title')!r} year={d.get('publication_year')}",
            )
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live OpenAlex — HTTP {e.code}")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] live OpenAlex — {e}")

    check(
        "live >=1 provider confirms",
        confirmed >= 1 and failed == 0,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


def load_record():
    shard = (
        Path(__file__).resolve().parents[4]
        / "web" / "data" / "shards" / "social-sciences.json"
    )
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_checks():
    rec = load_record()
    check("catalog record exists", rec is not None)
    if rec is None:
        return
    check("status open", rec.get("status") == "open")
    check(
        "entry flags spec_audit community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
    )
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check(
        "verifier pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20245",
    )
    check("criteria exact tier3 boilerplate", ver.get("criteria") == EXPECTED_CRITERIA)
    check(
        "verification object has zero pinning keys",
        set(ver.keys())
        == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}",
    )
    stmt = rec.get("statement") or ""
    check(
        "statement is boilerplate",
        "Peer-reviewed open frontier" in stmt
        and "Ready for anti-loophole formalization" in stmt,
    )
    text = (stmt + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("no pinning term in statement+criteria", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check(
        "no subject term in statement+criteria",
        present_subj == [],
        f"present={present_subj}",
    )
    check(
        "record year + DOI source",
        rec.get("publication_year") == EXPECTED_YEAR
        and (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
    )

    # --- SYNTHETIC exact-fraction fixtures (not measurements of the paper) ---
    print("SYNTHETIC fixtures below: exact fractions, not paper measurements.")

    def verdict(stage_scores, bars):
        return all(s >= b for s, b in zip(stage_scores, bars))

    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("synthetic scores pass lenient bars", verdict(scores, lenient))
    check("synthetic scores fail strict bars (opposite verdict)", not verdict(scores, strict))
    check(
        "synthetic control (9/10,9/10) passes both bar sets",
        verdict((Fraction(9, 10), Fraction(9, 10)), lenient)
        and verdict((Fraction(9, 10), Fraction(9, 10)), strict),
    )
    check(
        "synthetic control (0,0) fails both bar sets",
        not verdict((Fraction(0), Fraction(0)), lenient)
        and not verdict((Fraction(0), Fraction(0)), strict),
    )

    # Expert-only submission: screening 1, lab 0, expert 1.
    or_reading = Fraction(1) >= Fraction(1, 2) and (Fraction(0) >= Fraction(1, 2) or Fraction(1) >= Fraction(1, 2))
    lab_required = Fraction(1) >= Fraction(1, 2) and Fraction(0) >= Fraction(1, 2)
    check("synthetic expert-only passes OR-reading", or_reading)
    check("synthetic expert-only fails lab-required reading (flip)", not lab_required)

    # Stage-weighting rank flip.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    check(
        "synthetic rank flip X>Y at weighting (9,1)",
        weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)),
    )
    check(
        "synthetic rank flip X<Y at weighting (1,9)",
        weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)),
    )


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    n = len(RESULTS)
    ok = sum(RESULTS)
    print(f"OVERALL: {'PASS' if ok == n else 'FAIL'} ({ok}/{n} checks)")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
