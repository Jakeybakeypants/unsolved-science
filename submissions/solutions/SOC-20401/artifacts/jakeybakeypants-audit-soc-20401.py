#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20401 (Unsolved Science).

SOC-20401 catalogs "Specialty Grand Challenge Article- Social Neuroergonomics"
(2021, DOI 10.3389/fnrgo.2021.654597) as a tier3_hybrid_lab problem whose
criteria demand "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review."

This artifact demonstrates, from the catalog record itself, that the entry
pins no testable claim: the statement is boilerplate, the verifier is
pending, and neither the statement nor the criteria name a hypothesis,
metric, dataset, threshold, pass bar, or protocol. Under the literal
criteria, the same synthetic submission receives opposite verdicts
depending on unstated choices (pass bars, the lab-vs-expert-review
disjunction, stage weighting).

Modes:
  live (default): verify the source's identity (title + year) via Crossref
      and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404 are
      treated as SKIP.
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures.
      All fixtures are synthetic and make no claim about the paper's
      subject matter.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.3389/fnrgo.2021.654597"
EXPECTED_TITLE = "Specialty Grand Challenge Article- Social Neuroergonomics"
EXPECTED_YEAR = 2021
PROBLEM_ID = "SOC-20401"

CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/https://doi.org/{DOI}"

USER_AGENT = "muse-unsolved-science-spec-audit/1.0 (mailto:Jakeybakeypants@users.noreply.github.com)"

failures = []
checks_run = 0


def check(name, ok, detail=""):
    global checks_run
    checks_run += 1
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def titles_match(a, b):
    def norm(s):
        return " ".join(s.lower().replace("-", " ").split())
    na, nb = norm(a), norm(b)
    return na == nb or na in nb or nb in na


def year_ok(y):
    # Accept print-vs-online off-by-one, as seen with other Frontiers DOIs.
    return isinstance(y, int) and abs(y - EXPECTED_YEAR) <= 1


def live_mode():
    confirmed = 0
    failed = 0
    skipped = 0

    # Crossref
    try:
        data = fetch_json(CROSSREF_URL)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        ok = bool(title) and titles_match(title, EXPECTED_TITLE) and any(year_ok(y) for y in years)
        if ok:
            confirmed += 1
            print(f"[PASS] Crossref confirms DOI {DOI}: title={title!r} years={years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch for DOI {DOI}: title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code} for DOI {DOI}")
    except Exception as e:  # noqa: BLE001 - network errors count as failure to confirm
        failed += 1
        print(f"[FAIL] Crossref error for DOI {DOI}: {e}")

    # OpenAlex
    try:
        data = fetch_json(OPENALEX_URL)
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        ok = bool(title) and titles_match(title, EXPECTED_TITLE) and year_ok(year)
        if ok:
            confirmed += 1
            print(f"[PASS] OpenAlex confirms DOI {DOI}: title={title!r} year={year} id={data.get('id')}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch for DOI {DOI}: title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code} for DOI {DOI}")
    except Exception as e:  # noqa: BLE001
        failed += 1
        print(f"[FAIL] OpenAlex error for DOI {DOI}: {e}")

    ok = confirmed >= 1 and failed == 0
    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    if ok:
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


def load_record():
    here = Path(__file__).resolve()
    # artifact lives at submissions/solutions/SOC-20401/artifacts/<this file>
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline_mode():
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("record id", rec.get("id") == PROBLEM_ID, rec.get("id"))
    check("record title", rec.get("title") == EXPECTED_TITLE, rec.get("title"))
    check("record year", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20401",
        str(ver.get("verifier_repo")),
    )
    check(
        "criteria is the generic two-stage text",
        criteria
        == "Two-stage validation: reproducible in-silico / analytical screening "
        "followed by experimental lab confirmation or expert review.",
        criteria,
    )
    check(
        "statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier (2021,"),
        statement,
    )
    check(
        "entry flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) <= allowed_keys,
        f"keys={sorted(ver.keys())}",
    )

    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar", "sample size",
        "assay", "control group", "effect size", "tolerance", "baseline", "seed",
        "p-value", "confidence interval", "protocol", "neuroergonomics", "ergonomics",
    ]
    present = [t for t in pinning_terms if t in text]
    check(
        "statement+criteria name no pinning term",
        not present,
        f"present={present}" if present else "none present",
    )

    # ---- SYNTHETIC fixtures (exact fractions; no claim about the paper) ----
    print("-- SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic) --")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    check(
        "SYNTHETIC candidate (7/10, 3/5) passes lenient bars (1/2, 1/2)",
        two_stage(cand, lenient) is True,
    )
    check(
        "SYNTHETIC candidate (7/10, 3/5) fails strict bars (4/5, 3/4) -- opposite verdict",
        two_stage(cand, strict) is False,
    )
    strong = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(strong, lenient) and two_stage(strong, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    # Disjunction: "experimental lab confirmation or expert review".
    # Expert-only submission: screening=1, lab=0, expert=1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= 1 and (lab >= 1 or expert >= 1)
    lab_required = screening >= 1 and lab >= 1
    check(
        "SYNTHETIC expert-only submission passes OR-reading, fails lab-required reading",
        or_reading is True and lab_required is False,
    )

    # Stage weighting rank flip: X=(9,1), Y=(5,5).
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    X = (Fraction(9), Fraction(1))
    Y = (Fraction(5), Fraction(5))
    x1, y1 = weighted(X, (9, 1)), weighted(Y, (9, 1))
    x2, y2 = weighted(X, (1, 9)), weighted(Y, (1, 9))
    check(
        "SYNTHETIC weighting (9,1): X=82 > Y=50",
        x1 == 82 and y1 == 50 and x1 > y1,
        f"X={x1} Y={y1}",
    )
    check(
        "SYNTHETIC weighting (1,9): X=18 < Y=50 -- rank flip",
        x2 == 18 and y2 == 50 and x2 < y2,
        f"X={x2} Y={y2}",
    )

    print(f"offline summary: {checks_run - len(failures)}/{checks_run} checks passed")
    if not failures:
        print("OVERALL: PASS")
        return 0
    print(f"OVERALL: FAIL ({len(failures)} failed: {failures})")
    return 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(offline_mode())
    sys.exit(live_mode())
