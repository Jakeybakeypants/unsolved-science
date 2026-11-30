#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20440.

Live mode (default): verifies the source identity of DOI
10.1007/s00287-015-0898-5 (title + year) via Crossref and OpenAlex.
Requires >=1 provider to confirm; HTTP 429/404 are treated as SKIP.

Offline mode (--offline): checks the SOC-20440 catalog record in
web/data/shards/social-sciences.json and runs labeled SYNTHETIC
exact-fraction fixtures demonstrating that the tier3_hybrid_lab
criteria, as written, yield opposite verdicts for identical
submissions under different unstated pass bars, disjunction readings,
and stage weightings.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; exits 1 on failure.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00287-015-0898-5"
EXPECTED_TITLE = "Grand Challenge ,,Erhalt des digitalen Kulturerbes“"
EXPECTED_YEAR = 2015
PROBLEM_ID = "SOC-20440"

failures = []
checks_run = 0


def check(name, ok, detail=""):
    global checks_run
    checks_run += 1
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def normalize_title(text):
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def titles_match(a, b):
    na, nb = normalize_title(a), normalize_title(b)
    return bool(na and nb and (na == nb or na in nb or nb in na))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        title_ok = titles_match(title, EXPECTED_TITLE)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref title={title!r} years={years}")
        else:
            failed += 1
            print(f"[FAILED] Crossref title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref HTTP {e.code}")
    except Exception as e:  # network etc. -> treat as skip only if nothing else confirms
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = titles_match(title, EXPECTED_TITLE)
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex ({data.get('id')}) title={title!r} year={year}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    check("live: >=1 provider confirms title+year", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_check():
    rec = load_record()
    check("catalog: record found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog: tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("catalog: adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("catalog: verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20440", str(ver.get("verifier_repo")))
    check("catalog: criteria is the tier3 two-stage text",
          criteria == "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.")
    check("catalog: statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier") and "Ready for anti-loophole formalization" in statement)
    check("catalog: verification object has no pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          str(sorted(ver.keys())))
    check("catalog: entry flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed")
    check("catalog: source DOI matches", (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}")

    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar",
                     "protocol", "sample size", "assay", "control group",
                     "effect size", "tolerance", "stage weighting", "baseline", "seed"]
    for term in pinning_terms:
        check(f"catalog: no pinning term '{term}'", term not in text)
    subject_terms = ["digital", "heritage", "kulturerbe", "preservation"]
    for term in subject_terms:
        check(f"catalog: no subject term '{term}'", term not in text)

    # --- Labeled SYNTHETIC exact-fraction fixtures ---
    print("--- SYNTHETIC fixtures (exact fractions; not real submissions) ---")

    def two_stage_verdict(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    # Fixture 1: same submission, opposite verdicts under unstated bars.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(s1, s2, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(s1, s2, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: (7/10, 3/5) passes lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC: (7/10, 3/5) fails strict bars (4/5, 3/4)", strict is False)

    # Controls: extreme submissions agree under both bar sets.
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets",
          two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC: control (0, 0) fails both bar sets",
          not two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage_verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Fixture 2: unresolved disjunction "lab confirmation OR expert review".
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission passes OR-reading", or_reading is True)
    check("SYNTHETIC: expert-only submission fails lab-required reading", lab_required is False)

    # Fixture 3: unspecified stage weighting flips the ranking.
    def weighted(x1, x2, w1, w2):
        return w1 * x1 + w2 * x2

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    x_a = weighted(x[0], x[1], Fraction(9), Fraction(1))
    y_a = weighted(y[0], y[1], Fraction(9), Fraction(1))
    x_b = weighted(x[0], x[1], Fraction(1), Fraction(9))
    y_b = weighted(y[0], y[1], Fraction(1), Fraction(9))
    check("SYNTHETIC: weighting (9,1) ranks X above Y (82 > 50)", x_a == 82 and y_a == 50 and x_a > y_a)
    check("SYNTHETIC: weighting (1,9) ranks X below Y (18 < 50)", x_b == 18 and y_b == 50 and x_b < y_b)


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    if failures:
        print(f"OVERALL: FAIL ({checks_run - len(failures)}/{checks_run} checks passed; failures: {failures})")
        return 1
    print(f"OVERALL: PASS ({checks_run}/{checks_run} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
