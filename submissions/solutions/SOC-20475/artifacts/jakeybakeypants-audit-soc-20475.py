#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20475 (Unsolved Science).

SOC-20475 — "Teaching Note—Closing the Health Gap and Social Work Education:
A Grand Challenge" (2019, DOI 10.1080/10437797.2018.1498416) is graded
tier3_hybrid_lab / protocol_peer_review with criteria: "Two-stage
validation: reproducible in-silico / analytical screening followed by
experimental lab confirmation or expert review." The catalog statement is
boilerplate, the verifier is pending (verifiers/pending/soc-20475), and
statement+criteria name no hypothesis, metric, dataset, threshold, pass
bar, protocol, sample size, or stage weighting. The source is a
social-work-education teaching note, so no lab-confirmable claim is on
record in the entry.

Live mode verifies the DOI identity via Crossref and OpenAlex (at least
one provider must confirm exact title + year; 429/404 count as SKIP).
Offline mode checks the catalog record and proves with exact rational
arithmetic (Fractions) that one and the same SYNTHETIC submission receives
opposite verdicts under different unstated readings of the entry: stage
scores pass lenient bars but fail strict bars; an expert-review-only
submission passes the OR-reading but fails the lab-required reading; and
the rank order of two synthetic candidates flips under different
unstated stage weightings. All fixtures are synthetic and labeled as
such; no claim about the paper's subject matter is made.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1080/10437797.2018.1498416"
EXPECTED_TITLE = "Teaching Note\u2014Closing the Health Gap and Social Work Education: A Grand Challenge"
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20475"
SHARD = "web/data/shards/social-sciences.json"
UA = {"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "published-online", "published-print", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        if title == EXPECTED_TITLE and EXPECTED_YEAR in years:
            confirmed += 1
            print(f"[CONFIRMED] Crossref exact title match, years {years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex ({data.get('id','')}) exact title match, year {year}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")
    check("live: at least one provider confirms DOI identity",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print(f"OVERALL: {'PASS' if all(results) else 'FAIL'}")
    return 0 if all(results) else 1


def catalog_record():
    data = json.load(open(SHARD))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline():
    rec = catalog_record()
    check("catalog record present", rec is not None)
    v = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/soc-20475")
    check("criteria match tier3 text",
          v.get("criteria") == "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.")
    check("entry flags spec_audit needed", rec.get("spec_audit") == "community_audit_needed")
    check("status open", rec.get("status") == "open")
    pinning_keys = [k for k in v if k not in ("adapter", "compute_runs_on", "criteria", "tier", "verifier_repo")]
    check("verification object has zero pinning keys", pinning_keys == [], f"keys={sorted(v)}")
    text = (rec.get("statement", "") + " " + (v.get("criteria") or "")).lower()
    terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol", "sample size",
             "assay", "control group", "effect size", "tolerance", "stage weighting", "baseline",
             "seed", "endpoint", "significance", "intervention", "outcome measure", "claim"]
    present = [t for t in terms if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")

    # SYNTHETIC exact fixtures (all synthetic; prove the entry admits
    # opposite verdicts for the same submission under unstated bars).
    print("--- SYNTHETIC fixtures (exact rational arithmetic; no real data) ---")
    stage = (Fraction(7, 10), Fraction(3, 5))  # (screening, lab)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores pass lenient bars", stage[0] >= lenient[0] and stage[1] >= lenient[1],
          f"stage={stage} bars={lenient}")
    check("SYNTHETIC same scores fail strict bars", not (stage[0] >= strict[0] and stage[1] >= strict[1]),
          f"stage={stage} bars={strict}")
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10,9/10) passes both bars",
          hi[0] >= strict[0] and hi[1] >= strict[1])
    check("SYNTHETIC control (0,0) fails both bars",
          not (lo[0] >= lenient[0] and lo[1] >= lenient[1]))
    # Disjunction flip: expert-review-only submission.
    scr, lab, exp = Fraction(1), Fraction(0), Fraction(1)
    or_reading = scr >= 1 and (lab >= 1 or exp >= 1)
    lab_required = scr >= 1 and lab >= 1
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading", not lab_required)
    # Stage-weighting rank flip.
    X = (Fraction(9), Fraction(1))  # strong screening, weak lab
    Y = (Fraction(5), Fraction(5))  # balanced
    w_screen = (Fraction(9), Fraction(1))
    w_lab = (Fraction(1), Fraction(9))
    def score(c, w):
        return (w[0] * c[0] + w[1] * c[1]) / (w[0] + w[1]) * 10
    check("SYNTHETIC X beats Y under screening-heavy weighting",
          score(X, w_screen) > score(Y, w_screen),
          f"X={score(X, w_screen)} Y={score(Y, w_screen)}")
    check("SYNTHETIC X loses to Y under lab-heavy weighting",
          score(X, w_lab) < score(Y, w_lab),
          f"X={score(X, w_lab)} Y={score(Y, w_lab)}")
    n_pass = sum(1 for r in results if r)
    print(f"OVERALL: {'PASS' if all(results) else 'FAIL'} ({n_pass}/{len(results)} checks)")
    return 0 if all(results) else 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline())
    sys.exit(live())
