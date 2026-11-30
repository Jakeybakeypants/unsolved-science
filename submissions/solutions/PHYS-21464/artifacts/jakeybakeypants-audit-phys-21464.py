#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21464 ("Weak gravity conjecture").

Two modes:
  (default)  Live source check: verify DOI 10.1103/revmodphys.95.035003
             title + year via Crossref and OpenAlex. Requires >=1 provider
             to CONFIRM; HTTP 429/404 and network errors are SKIP.
  --offline  Catalog checks against web/data/shards/physical-sciences.json
             plus labeled SYNTHETIC exact-fraction fixtures showing that the
             entry's tier1_formal criteria admit opposite verdicts under
             unstated bars and are target-blind.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1103/revmodphys.95.035003"
EXPECTED_TITLE = "Weak gravity conjecture"
EXPECTED_YEAR = 2023
PROBLEM_ID = "PHYS-21464"

RESULTS = []  # (name, ok_or_none, detail)  ok None => SKIP


def record(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    status = "SKIP" if ok is None else ("PASS" if ok else "FAIL")
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def http_get_json(url, timeout=20):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-audit/1.0 (Jakeybakeypants; mailto:jakemba7@gmail.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").strip().casefold().split())


def year_ok(years):
    """Accept exact year; tolerate print-vs-online off-by-one with a note."""
    if EXPECTED_YEAR in years:
        return True, f"year {EXPECTED_YEAR} confirmed"
    near = [y for y in years if abs(y - EXPECTED_YEAR) == 1]
    if near:
        return True, f"year {near[0]} accepted (print-vs-online off-by-one vs catalog {EXPECTED_YEAR})"
    return False, f"no year near {EXPECTED_YEAR} in {years}"


def check_crossref():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            record("crossref", None, f"HTTP {e.code} -> SKIP")
            return "SKIP"
        record("crossref", False, f"HTTP {e.code}")
        return "FAIL"
    except Exception as e:  # network errors etc.
        record("crossref", None, f"{type(e).__name__}: {e} -> SKIP")
        return "SKIP"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published-print", "published-online", "issued", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and isinstance(dp[0][0], int):
            years.append(dp[0][0])
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        record("crossref", False, f"title mismatch: {title!r}")
        return "FAIL"
    ok, note = year_ok(years)
    record("crossref", ok, f"exact title match; {note}; years={years}")
    return "CONFIRMED" if ok else "FAIL"


def check_openalex():
    url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe="")
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            record("openalex", None, f"HTTP {e.code} -> SKIP")
            return "SKIP"
        record("openalex", False, f"HTTP {e.code}")
        return "FAIL"
    except Exception as e:
        record("openalex", None, f"{type(e).__name__}: {e} -> SKIP")
        return "SKIP"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        record("openalex", False, f"title mismatch: {title!r}")
        return "FAIL"
    ok, note = year_ok([year] if isinstance(year, int) else [])
    wid = data.get("id", "")
    cited = data.get("cited_by_count")
    record("openalex", ok, f"exact title match; {note}; id={wid} cited_by={cited}")
    return "CONFIRMED" if ok else "FAIL"


def live_mode():
    outcomes = [check_crossref(), check_openalex()]
    confirmed = outcomes.count("CONFIRMED")
    failed = outcomes.count("FAIL")
    skipped = outcomes.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    record("live: >=1 provider confirms, none fail", ok,
           f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def find_shard():
    candidates = [
        Path("web/data/shards/physical-sciences.json"),
        Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def offline_mode():
    ok_all = True
    shard = find_shard()
    if shard is None:
        record("catalog shard found", False, "web/data/shards/physical-sciences.json not found")
        return False
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        record("catalog record present", False, f"{PROBLEM_ID} not in shard")
        return False
    record("catalog record present", True, f"title={rec.get('title')!r}")

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).casefold()

    checks = []
    checks.append(("tier is tier1_formal", ver.get("tier") == "tier1_formal",
                   f"tier={ver.get('tier')}"))
    checks.append(("adapter is exact_numeric_verifier",
                   ver.get("adapter") == "exact_numeric_verifier",
                   f"adapter={ver.get('adapter')}"))
    checks.append(("verifier is pending (not implemented)",
                   (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
                   f"verifier_repo={ver.get('verifier_repo')}"))
    checks.append(("entry self-flags spec_audit: community_audit_needed",
                   rec.get("spec_audit") == "community_audit_needed",
                   f"spec_audit={rec.get('spec_audit')}"))
    checks.append(("criteria demand formal proof / zero-approximation numeric check",
                   "formal proof" in criteria.casefold() and "zero approximation" in criteria.casefold(),
                   f"criteria={criteria!r}"))
    checks.append(("statement is boilerplate (no problem-specific content)",
                   statement.startswith("Peer-reviewed open frontier")
                   and "ready for anti-loophole formalization" in statement.casefold(),
                   f"statement={statement!r}"))

    pinning_terms = ["theorem", "lemma", "definition", "hypothesis", "assumption",
                     "model", "dataset", "metric", "bound", "tolerance",
                     "inequality", "encoding", "weighting", "threshold",
                     "refutation", "conjecture", "weak gravity"]
    present = [t for t in pinning_terms if t in text]
    checks.append(("statement+criteria name NO pinning terms", not present,
                   f"present={present}"))

    pinning_keys = {"statement", "theorem", "conjecture", "dataset", "metric",
                    "bound", "tolerance", "encoding", "baseline", "seed",
                    "pass_bar", "threshold", "weighting"}
    extra = sorted(set(ver) & pinning_keys)
    checks.append(("verification object has zero pinning keys", not extra,
                   f"keys={sorted(ver)} pinning={extra}"))

    for name, ok, detail in checks:
        record(f"catalog: {name}", ok, detail)
        ok_all = ok_all and ok

    # --- Labeled SYNTHETIC exact-fraction fixtures ---------------------------
    # These fixtures are synthetic illustrations of the criteria's logic, NOT
    # measurements of any real submission.
    print("--- SYNTHETIC fixtures (illustrative, exact fractions) ---")

    # Fixture 1: opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    bar_lenient, bar_strict = Fraction(1, 2), Fraction(7, 10)
    f1 = (score >= bar_lenient) and not (score >= bar_strict)
    record("SYNTHETIC: score 3/5 passes bar 1/2, fails bar 7/10 (opposite verdicts)",
           f1, f"3/5>={bar_lenient} is {score >= bar_lenient}; 3/5>={bar_strict} is {score >= bar_strict}")
    ok_all = ok_all and f1

    # Controls: a strong score passes both bars; zero fails both.
    c1 = Fraction(4, 5) >= bar_strict and Fraction(4, 5) >= bar_lenient
    record("SYNTHETIC control: score 4/5 passes both bars", c1)
    ok_all = ok_all and c1
    c2 = not (Fraction(0) >= bar_lenient) and not (Fraction(0) >= bar_strict)
    record("SYNTHETIC control: score 0 fails both bars", c2)
    ok_all = ok_all and c2

    # Fixture 2: target-blindness of the literal criterion. With no pinned
    # statement, the literal criterion "a formal proof exists" cannot
    # distinguish a proof of the intended target from a proof of an
    # unrelated lemma.
    def literal_verdict(has_formal_proof):
        return has_formal_proof  # the only check the unpinned criteria state

    intended = literal_verdict(True)
    unrelated = literal_verdict(True)
    f2 = intended and unrelated and (intended == unrelated)
    record("SYNTHETIC: unrelated-lemma proof passes literal criterion identically "
           "to intended-target proof (target-blind)", f2)
    ok_all = ok_all and f2
    c3 = not literal_verdict(False)
    record("SYNTHETIC control: no proof fails literal criterion", c3)
    ok_all = ok_all and c3

    # Fixture 3: rank flip under unstated weighting (numeric disjunct).
    X, Y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    def wsum(v, w):
        return v[0] * w[0] + v[1] * w[1]
    w_a, w_b = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    xa, ya = wsum(X, w_a), wsum(Y, w_a)
    xb, yb = wsum(X, w_b), wsum(Y, w_b)
    f3 = (xa > ya) and (xb < yb)
    record("SYNTHETIC: X(9,1) vs Y(5,5) rank flip across weightings (9,1) vs (1,9)",
           f3, f"w=(9,1): X={xa} > Y={ya}; w=(1,9): X={xb} < Y={yb}")
    ok_all = ok_all and f3

    return ok_all


def main():
    offline = "--offline" in sys.argv[1:]
    ok = offline_mode() if offline else live_mode()
    passed = sum(1 for _, o, _ in RESULTS if o is True)
    total = len(RESULTS)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
