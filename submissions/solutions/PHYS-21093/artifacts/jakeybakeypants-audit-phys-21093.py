#!/usr/bin/env python3
"""Spec audit artifact for PHYS-21093 (Unsolved Science).

Entry under audit: "Scale-up of microbial processes: Impacts, tools and open
questions" (2011, DOI 10.1016/j.jbiotec.2011.12.010), graded
tier2_simulation / docker_benchmark with criteria "Reproducible simulation or
fixed-seed benchmark container objectively beating the public baseline." and
verifier verifiers/pending/phys-21093.

Live mode (default): verify the source identity via Crossref and OpenAlex
(exact title + publication year 2011). Requires >= 1 provider to confirm;
HTTP 429/404 counts as SKIP, not failure.

--offline mode: catalog checks (tier, adapter, criteria text, pending
verifier, boilerplate statement, absence of any pinning term for a baseline /
metric / dataset / split / scoring rule / pass bar / seed / container spec)
plus labeled SYNTHETIC exact-fraction fixtures proving opposite verdicts
under unstated baselines and bars.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.jbiotec.2011.12.010"
TITLE = "Scale-up of microbial processes: Impacts, tools and open questions"
YEAR = 2011
PROBLEM_ID = "PHYS-21093"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "jakeybakeypants-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        msg = fetch_json(url).get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts and parts[0]:
                years.append(int(parts[0]))
        if titles and titles[0].strip().lower() == TITLE.lower() and YEAR in years:
            confirmed += 1
            print(f"Crossref: exact title match, years {years} -- CONFIRMED")
        else:
            failed += 1
            print(f"Crossref: title={titles!r} years={years} -- MISMATCH")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"Crossref: HTTP {e.code} -- SKIP")
        else:
            failed += 1
            print(f"Crossref: HTTP {e.code} -- FAIL")
    except Exception as e:  # noqa: BLE001
        failed += 1
        print(f"Crossref: {e} -- FAIL")

    # OpenAlex
    try:
        url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(DOI, safe="")
        work = fetch_json(url)
        wtitle = (work.get("title") or work.get("display_name") or "").strip()
        wyear = work.get("publication_year")
        if wtitle.lower() == TITLE.lower() and wyear == YEAR:
            confirmed += 1
            print(f"OpenAlex: exact title match, year {wyear}, work {work.get('id')} -- CONFIRMED")
        else:
            failed += 1
            print(f"OpenAlex: title={wtitle!r} year={wyear} -- MISMATCH")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"OpenAlex: HTTP {e.code} -- SKIP")
        else:
            failed += 1
            print(f"OpenAlex: HTTP {e.code} -- FAIL")
    except Exception as e:  # noqa: BLE001
        failed += 1
        print(f"OpenAlex: {e} -- FAIL")

    ok = confirmed >= 1 and failed == 0
    check(
        "live source identity (DOI title+year via Crossref/OpenAlex)",
        ok,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )
    return ok


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in physical-sciences shard")


def offline_checks():
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches source", rec.get("title") == TITLE, repr(rec.get("title")))
    check("catalog year matches source", rec.get("publication_year") == YEAR, repr(rec.get("publication_year")))
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation", repr(ver.get("tier")))
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark", repr(ver.get("adapter")))
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/phys-21093",
        repr(ver.get("verifier_repo")),
    )
    check(
        "criteria demand beating 'the public baseline'",
        "beating the public baseline" in criteria.lower(),
        repr(criteria),
    )
    check(
        "statement is boilerplate (no subject terms)",
        statement.startswith("Peer-reviewed open frontier"),
        repr(statement[:80]),
    )
    check(
        "entry flags spec_audit community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        repr(rec.get("spec_audit")),
    )
    pinning_keys = {"baseline", "metric", "dataset", "split", "scoring_rule", "pass_bar",
                    "margin", "seed", "container", "threshold", "tolerance", "weighting"}
    check(
        "verification object has zero pinning keys",
        pinning_keys.isdisjoint(set(ver.keys())),
        f"keys={sorted(ver.keys())}",
    )
    pinning_terms = ["baseline identity", "reference score", "metric", "dataset", "split",
                     "scoring rule", "pass bar", "margin", "seed value", "container image",
                     "threshold", "tolerance", "weighting", "microbial", "scale-up",
                     "bioprocess", "fermentation"]
    present = [t for t in pinning_terms if t in text]
    check(
        "statement+criteria name no pinning term (baseline/metric/dataset/split/bar/seed)",
        present == [],
        f"present={present}",
    )

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    print("--- SYNTHETIC fixtures (labeled synthetic, exact fractions) ---")
    score = Fraction(3, 5)
    base_lenient, base_strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 beats baseline 1/2", score > base_lenient, f"{score} > {base_lenient}")
    check("SYNTHETIC score 3/5 fails baseline 7/10 (opposite verdict)", not (score > base_strict), f"{score} <= {base_strict}")
    check("SYNTHETIC control 4/5 beats both baselines", Fraction(4, 5) > base_lenient and Fraction(4, 5) > base_strict)
    check("SYNTHETIC control 0 beats neither baseline", not (Fraction(0) > base_lenient) and not (Fraction(0) > base_strict))
    gap = score - base_lenient  # 1/10
    check("SYNTHETIC margin flip: gap 1/10 clears margin 1/20", gap >= Fraction(1, 20), f"gap={gap}")
    check("SYNTHETIC margin flip: gap 1/10 fails margin 1/5", not (gap >= Fraction(1, 5)), f"gap={gap}")
    # Metric-weighting rank flip: X=(9,1), Y=(5,5) over two metric components.
    x_a = 9 * Fraction(9, 10) + 1 * Fraction(1, 10)  # weighting (9,1) normalized: 82/10
    y_a = 5 * Fraction(9, 10) + 5 * Fraction(1, 10)  # 50/10
    x_b = 9 * Fraction(1, 10) + 1 * Fraction(9, 10)  # weighting (1,9): 18/10
    y_b = 5 * Fraction(1, 10) + 5 * Fraction(9, 10)  # 50/10
    check("SYNTHETIC weighting flip: X>Y under weighting (9,1)", x_a > y_a, f"{x_a} > {y_a} (82>50 scaled)")
    check("SYNTHETIC weighting flip: X<Y under weighting (1,9)", x_b < y_b, f"{x_b} < {y_b} (18<50 scaled)")
    return all(ok for _, ok in RESULTS)


def main():
    if "--offline" in sys.argv:
        ok = offline_checks()
    else:
        ok = live_checks()
        ok = offline_checks() and ok
    passed = sum(1 for _, o in RESULTS if o)
    total = len(RESULTS)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
