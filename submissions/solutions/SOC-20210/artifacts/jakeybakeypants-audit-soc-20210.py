#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20210.

Live mode (default): verifies the catalog source identity (title + year for
DOI 10.1177/01492063251325188) via Crossref and OpenAlex. Requires >=1
provider to confirm; HTTP 429/404 count as SKIP.

--offline mode: catalog checks on the SOC-20210 record plus labeled
SYNTHETIC exact-fraction fixtures showing that the entry's tier3 criteria,
which pin no hypothesis/metric/dataset/pass bar, yield opposite verdicts
under unstated bars. Synthetic fixtures are illustrative only; they make
no claim about the source paper's subject matter.

Python 3.12 standard library only.
"""
import json
import re
import sys
import urllib.request
import urllib.error
from fractions import Fraction

DOI = "10.1177/01492063251325188"
EXPECTED_TITLE = (
    "A Brave New World of Human Resources Research: Navigating Perils and "
    "Identifying Grand Challenges of the GenAI Revolution"
)
EXPECTED_YEAR = 2025
SHARD = "web/data/shards/social-sciences.json"

checks = 0
failures = 0


def check(name, ok):
    global checks, failures
    checks += 1
    if ok:
        print(f"PASS: {name}")
    else:
        failures += 1
        print(f"FAIL: {name}")


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip().lower()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-spec-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d["message"]
        titles = m.get("title", [])
        title = " ".join(titles) if titles else ""
        years = []
        for k in ("published", "published-print", "published-online", "issued"):
            dp = (m.get(k) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        ok = norm(title) == norm(EXPECTED_TITLE) and EXPECTED_YEAR in years
        print(f"Crossref: title={title!r} years={years} -> {'CONFIRMED' if ok else 'MISMATCH'}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"Crossref: HTTP {e.code} -> SKIP")
            skipped += 1
        else:
            print(f"Crossref: HTTP {e.code} -> FAIL")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"Crossref: error {e} -> SKIP")
        skipped += 1
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = d.get("title") or d.get("display_name") or ""
        year = d.get("publication_year")
        ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        print(f"OpenAlex: title={title!r} year={year} id={d.get('id')} -> {'CONFIRMED' if ok else 'MISMATCH'}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"OpenAlex: HTTP {e.code} -> SKIP")
            skipped += 1
        else:
            print(f"OpenAlex: HTTP {e.code} -> FAIL")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"OpenAlex: error {e} -> SKIP")
        skipped += 1
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms identity", confirmed >= 1)
    check("no provider mismatches identity", failed == 0)


def catalog():
    data = json.load(open(SHARD))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == "SOC-20210"), None)
    check("record SOC-20210 exists", rec is not None)
    if rec is None:
        return
    check("title matches", rec.get("title") == EXPECTED_TITLE)
    check("year matches", rec.get("publication_year") == EXPECTED_YEAR)
    check("status open", rec.get("status") == "open")
    check("entry flags community audit needed", rec.get("spec_audit") == "community_audit_needed")
    v = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/soc-20210")
    check(
        "verification object has zero pinning keys",
        set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
    )
    stmt = (rec.get("statement") or "") + " " + (v.get("criteria") or "")
    pinning = [
        "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group", "effect size",
        "tolerance", "stage weighting", "baseline", "seed", "endpoint",
        "significance", "intervention", "outcome measure", "measurement",
        "population",
    ]
    present = [t for t in pinning if re.search(r"\b" + re.escape(t) + r"\b", stmt.lower())]
    print(f"pinning terms present in statement+criteria: present={present}")
    check("no pinning terms in statement+criteria", present == [])


def synthetic():
    print("SYNTHETIC fixtures (illustrative only; exact fractions):")
    # Stage scores pass lenient bars, fail strict bars.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("synthetic: (7/10,3/5) passes lenient bars (1/2,1/2)", s1 >= lenient[0] and s2 >= lenient[1])
    check("synthetic: (7/10,3/5) fails strict bars (4/5,3/4)", not (s1 >= strict[0] and s2 >= strict[1]))
    # Controls.
    c1, c2 = Fraction(9, 10), Fraction(9, 10)
    check("synthetic control: (9/10,9/10) passes both bar sets", c1 >= strict[0] and c2 >= strict[1])
    check("synthetic control: (0,0) fails both bar sets", not (0 >= lenient[0] and 0 >= lenient[1]))
    # Expert-only submission flips on the unresolved lab-vs-expert disjunction.
    screening, lab, expert = 1, 0, 1
    or_reading = bool(screening and (lab or expert))
    lab_reading = bool(screening and lab)
    check("synthetic: expert-only passes OR-reading", or_reading)
    check("synthetic: expert-only fails lab-required reading", not lab_reading)
    # Stage-weighting rank flip.
    x = (9, 1)
    y = (5, 5)
    w_a = (9, 1)
    w_b = (1, 9)
    score = lambda s, w: Fraction(s[0] * w[0] + s[1] * w[1], w[0] + w[1])  # noqa: E731
    check(
        "synthetic: X>Y under weighting (9,1)",
        score(x, w_a) > score(y, w_a),
    )
    check(
        "synthetic: X<Y under weighting (1,9)",
        score(x, w_b) < score(y, w_b),
    )
    print(f"  X(9,1) vs Y(5,5): w(9,1) {score(x, w_a)}>{score(y, w_a)} ; w(1,9) {score(x, w_b)}<{score(y, w_b)}")


def main():
    if "--offline" in sys.argv:
        catalog()
        synthetic()
    else:
        catalog()
        live()
        synthetic()
    print(f"OVERALL: {'PASS' if failures == 0 else 'FAIL'} ({checks - failures}/{checks} checks)")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
