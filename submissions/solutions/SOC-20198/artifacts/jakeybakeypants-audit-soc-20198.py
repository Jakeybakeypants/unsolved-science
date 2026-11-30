#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20198 (Unsolved Science).

Problem: SOC-20198 -- "Human-Robot Teaming: Grand Challenges" (2023,
DOI 10.1007/s43154-023-00103-1).

The catalog entry grades this grand-challenges paper tier1_formal /
exact_numeric_verifier ("Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR."), but the statement is boilerplate, the verifier is
pending (verifiers/pending/soc-20198), and neither the statement nor the
criteria pin any theorem/statement/definitions/encoding/numeric target.

Modes:
  live (default): catalog checks + live Crossref/OpenAlex identity check
      for the DOI (require >=1 provider to confirm; HTTP 429/404 -> SKIP).
  --offline:      catalog checks + labeled SYNTHETIC exact-fraction
      fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.

This audit makes no claim about the source paper's content. The synthetic
fixtures demonstrate verdict instability of the catalog criteria as
written, not properties of the paper.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20198"
DOI = "10.1007/s43154-023-00103-1"
EXPECTED_TITLE = "Human-Robot Teaming: Grand Challenges"
EXPECTED_YEAR = 2023

REPO_ROOT = Path(__file__).resolve().parents[4]
SHARD = REPO_ROOT / "web" / "data" / "shards" / "social-sciences.json"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{mark}] {name}{suffix}")
    return bool(ok)


def load_record():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    ok = True
    ok &= check("catalog record exists", rec is not None, f"id={PROBLEM_ID}")
    if rec is None:
        return False
    ok &= check("status is open", rec.get("status") == "open", f"status={rec.get('status')}")
    ver = rec.get("verification") or {}
    ok &= check("tier is tier1_formal", ver.get("tier") == "tier1_formal", f"tier={ver.get('tier')}")
    ok &= check(
        "adapter is exact_numeric_verifier",
        ver.get("adapter") == "exact_numeric_verifier",
        f"adapter={ver.get('adapter')}",
    )
    ok &= check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20198",
        f"verifier_repo={ver.get('verifier_repo')}",
    )
    criteria = ver.get("criteria") or ""
    ok &= check(
        "criteria demand a formal proof",
        "Formal proof" in criteria,
        f"criteria={criteria!r}",
    )
    pinning_keys = set(ver.keys()) - {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    ok &= check(
        "verification object has zero pinning keys",
        pinning_keys == set(),
        f"extra keys={sorted(pinning_keys)}",
    )
    statement = rec.get("statement") or ""
    ok &= check(
        "statement is boilerplate",
        "Peer-reviewed open frontier" in statement,
        f"statement={statement!r}",
    )
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis",
        "assumption", "model", "dataset", "metric", "bound", "tolerance",
        "inequality", "encoding", "weighting", "threshold", "refutation",
        "conventions", "proof system",
    ]
    present = [t for t in pinning_terms if t in text]
    ok &= check(
        "statement+criteria name no pinning term",
        present == [],
        f"present={present}",
    )
    subject_terms = ["robot", "teaming", "human-robot", "collaboration", "autonomy"]
    present_subject = [t for t in subject_terms if t in text]
    ok &= check(
        "statement+criteria name no subject term",
        present_subject == [],
        f"present={present_subject}",
    )
    ok &= check(
        "entry itself flags spec_audit: community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        f"spec_audit={rec.get('spec_audit')}",
    )
    sources = rec.get("sources") or [{}]
    ok &= check(
        "source URL is the DOI",
        (sources[0].get("url") or "").endswith(DOI),
        f"url={sources[0].get('url')}",
    )
    ok &= check(
        "catalog title/year match expected identity",
        rec.get("title") == EXPECTED_TITLE and rec.get("publication_year") == EXPECTED_YEAR,
        f"title={rec.get('title')!r} year={rec.get('publication_year')}",
    )
    return ok


def normalize_title(s):
    return " ".join((s or "").lower().replace(":", " ").replace("-", " ").split())


def http_get_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MuseSpecAudit/1.0 (Unsolved Science spec audit)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def year_ok(years):
    """Confirm if any registered year equals the expected year, or differs
    by one (print-vs-online), noting the discrepancy."""
    if EXPECTED_YEAR in years:
        return True, ""
    near = [y for y in years if abs(y - EXPECTED_YEAR) == 1]
    if near:
        return True, f" (year off by one vs catalog: registered {near}, tolerated)"
    return False, f" (registered years {years} != catalog {EXPECTED_YEAR})"


def crossref_check():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] Crossref: HTTP {e.code} for {DOI}")
            return "SKIP"
        print(f"[FAIL] Crossref: HTTP {e.code} for {DOI}")
        return "FAIL"
    except Exception as e:  # network error etc.
        print(f"[SKIP] Crossref: {type(e).__name__}: {e}")
        return "SKIP"
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        dp = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
        if dp and dp[0]:
            years.append(int(dp[0]))
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    y_ok, note = year_ok(sorted(set(years)))
    if title_ok and y_ok:
        print(f"[PASS] Crossref confirms title+year: {title!r}, years={sorted(set(years))}{note}")
        return "CONFIRMED"
    print(f"[FAIL] Crossref mismatch: title={title!r} title_ok={title_ok} years={sorted(set(years))}{note}")
    return "FAIL"


def openalex_check():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] OpenAlex: HTTP {e.code} for {DOI}")
            return "SKIP"
        print(f"[FAIL] OpenAlex: HTTP {e.code} for {DOI}")
        return "FAIL"
    except Exception as e:
        print(f"[SKIP] OpenAlex: {type(e).__name__}: {e}")
        return "SKIP"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    work_id = (data.get("id") or "").rsplit("/", 1)[-1]
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    y_ok, note = year_ok([year] if year else [])
    if title_ok and y_ok:
        print(f"[PASS] OpenAlex confirms title+year: {title!r}, year={year} ({work_id}){note}")
        return "CONFIRMED"
    print(f"[FAIL] OpenAlex mismatch: title={title!r} title_ok={title_ok} year={year}{note}")
    return "FAIL"


def live_checks():
    outcomes = [crossref_check(), openalex_check()]
    confirmed = outcomes.count("CONFIRMED")
    skipped = outcomes.count("SKIP")
    failed = outcomes.count("FAIL")
    print(f"live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    return check(
        "live source check: >=1 provider confirms, 0 fail",
        confirmed >= 1 and failed == 0,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


def offline_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures. These demonstrate that the
    tier1_formal criteria as written (no pinned statement, no pinned numeric
    bar, no pinned weighting) give opposite verdicts for identical inputs.
    They are NOT measurements of the source paper."""
    print("--- SYNTHETIC fixtures (labeled synthetic; criteria-instability demo) ---")
    ok = True

    # Numeric disjunct: same exact score, opposite verdicts under two
    # unstated bars.
    score = Fraction(3, 5)
    bar_lenient = Fraction(1, 2)
    bar_strict = Fraction(7, 10)
    ok &= check(
        "SYNTHETIC score 3/5 passes lenient bar 1/2",
        score >= bar_lenient,
        f"{score} >= {bar_lenient} is {score >= bar_lenient}",
    )
    ok &= check(
        "SYNTHETIC score 3/5 fails strict bar 7/10 (opposite verdict)",
        not (score >= bar_strict),
        f"{score} >= {bar_strict} is {score >= bar_strict}",
    )

    # Controls: high score passes both bars; zero fails both.
    high = Fraction(4, 5)
    ok &= check(
        "SYNTHETIC control 4/5 passes both bars",
        high >= bar_lenient and high >= bar_strict,
        f"{high} vs {bar_lenient}/{bar_strict}",
    )
    zero = Fraction(0)
    ok &= check(
        "SYNTHETIC control 0 fails both bars",
        not (zero >= bar_lenient) and not (zero >= bar_strict),
        f"{zero} vs {bar_lenient}/{bar_strict}",
    )

    # Formal-proof disjunct is target-blind: the criteria name no target
    # statement, so a proof of an unrelated lemma passes the literal
    # criterion identically to a proof of any intended target.
    def literal_formal_verdict(has_formal_proof):
        # The criterion as written only asks for *a* formal proof; it does
        # not pin which statement must be proved.
        return "PASS" if has_formal_proof else "FAIL"

    unrelated = literal_formal_verdict(has_formal_proof=True)  # proof of an unrelated lemma
    intended = literal_formal_verdict(has_formal_proof=True)   # proof of the intended target
    none = literal_formal_verdict(has_formal_proof=False)
    ok &= check(
        "SYNTHETIC target-blind: unrelated-lemma proof == intended-target proof",
        unrelated == intended == "PASS",
        f"unrelated={unrelated} intended={intended}",
    )
    ok &= check(
        "SYNTHETIC control: no proof fails",
        none == "FAIL",
        f"no-proof={none}",
    )

    # Unstated weighting flips rankings: X=(9,1), Y=(5,5).
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    xa, ya = weighted(x, w_a), weighted(y, w_a)
    xb, yb = weighted(x, w_b), weighted(y, w_b)
    ok &= check(
        "SYNTHETIC rank under weighting (9,1): X=82 > Y=50",
        xa == 82 and ya == 50 and xa > ya,
        f"X={xa} Y={ya}",
    )
    ok &= check(
        "SYNTHETIC rank under weighting (1,9): X=18 < Y=50 (flip)",
        xb == 18 and yb == 50 and xb < yb,
        f"X={xb} Y={yb}",
    )
    return ok


def main():
    offline = "--offline" in sys.argv[1:]
    mode = "offline" if offline else "live"
    print(f"SOC-20198 spec-audit artifact -- mode={mode}")
    print(f"shard: {SHARD}")
    rec = load_record()
    ok = catalog_checks(rec)
    if offline:
        ok = offline_fixtures() and ok
    else:
        ok = live_checks() and ok
        ok = offline_fixtures() and ok
    passed = sum(1 for _, v in RESULTS if v)
    total = len(RESULTS)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
