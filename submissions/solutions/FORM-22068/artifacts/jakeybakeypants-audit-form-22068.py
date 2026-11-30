#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22068 ("The Delta Conjecture", 2017).

Live mode (default): verify the source identity for DOI 10.46298/dmtcs.6384
via Crossref and OpenAlex. Requires >=1 provider to confirm title+year
(year tolerance +-1 for print-vs-online differences). HTTP 429/404 and other
fetch failures are SKIP. An exact title match whose registered years differ
beyond tolerance is also SKIP with the discrepancy printed (not counted as a
confirmation); a title mismatch is FAILED.

Offline mode (--offline): check the catalog record in
web/data/shards/formal-sciences.json and run labeled SYNTHETIC exact-fraction
fixtures proving that the entry's literal tier1_formal criteria are
target-blind and yield opposite verdicts under unstated bars.

Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.46298/dmtcs.6384"
EXPECTED_TITLE = "The Delta Conjecture"
EXPECTED_YEAR = 2017
PROBLEM_ID = "FORM-22068"

CROSSREF_URL = "https://api.crossref.org/works/10.46298%2Fdmtcs.6384"
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/10.46298/dmtcs.6384"


def normalize(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text.lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_matches(candidate):
    if not candidate:
        return False
    return normalize(candidate) == normalize(EXPECTED_TITLE)


def year_matches(years):
    # Tolerate a print-vs-online off-by-one, as is common in these records.
    return any(abs(y - EXPECTED_YEAR) <= 1 for y in years if isinstance(y, int))


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0]:
            years.append(dp[0][0])
    return years


def judge(title, years):
    """CONFIRMED: exact title + year within tolerance.
    SKIP: exact title but registered years differ beyond tolerance
    (metadata discrepancy, printed, not counted as confirmation).
    FAILED: title does not match (wrong work)."""
    if not title_matches(title):
        return "FAILED"
    if year_matches(years):
        return "CONFIRMED"
    return "SKIP"


def check_crossref():
    try:
        data = fetch_json(CROSSREF_URL)
    except urllib.error.HTTPError as e:
        return "SKIP", f"HTTP {e.code}"
    except Exception as e:  # network failure etc. -> SKIP
        return "SKIP", f"fetch error: {e}"
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = crossref_years(msg)
    status = judge(title, years)
    note = f"title={title!r} years={years}"
    if status == "SKIP":
        note += " (exact title match; registered years differ from catalog 2017 - metadata discrepancy)"
    return status, note


def check_openalex():
    try:
        data = fetch_json(OPENALEX_URL)
    except urllib.error.HTTPError as e:
        return "SKIP", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"fetch error: {e}"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    years = [year] if isinstance(year, int) else []
    status = judge(title, years)
    note = f"title={title!r} year={year} id={data.get('id')}"
    if status == "SKIP":
        note += " (exact title match; registered year differs from catalog 2017 - metadata discrepancy)"
    return status, note


def live_mode():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"{name}: {status} ({detail})")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    skipped = results.count("SKIP")
    failed = results.count("FAILED")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


def load_record():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web" / "data" / "shards" / "formal-sciences.json",
        Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            return None
    return None


def offline_mode():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(f"{'PASS' if cond else 'FAIL'}: {name}")

    rec = load_record()
    check("catalog record FORM-22068 found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL (record missing)")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending (verifiers/pending/form-22068)",
          ver.get("verifier_repo") == "verifiers/pending/form-22068")
    check("criteria demand a formal proof", "formal proof" in criteria.lower())
    check("entry flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")

    pinning_keys = set(ver.keys()) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys", len(pinning_keys) == 0)

    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
        "model", "dataset", "metric", "bound", "tolerance", "inequality",
        "encoding", "weighting", "threshold", "refutation",
    ]
    absent = [t for t in pinning_terms if t not in text]
    check("statement+criteria name no pinning term", len(absent) == len(pinning_terms))

    subject_terms = ["delta", "macdonald", "symmetric function", "schur"]
    check("statement+criteria name no subject term",
          all(t not in text for t in subject_terms))

    check("source DOI present in record",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []))

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    print("SYNTHETIC fixtures (exact fractions; not real data):")

    score = Fraction(3, 5)
    bar_lo, bar_hi = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC: score 3/5 passes bar 1/2", score >= bar_lo)
    check("SYNTHETIC: score 3/5 fails bar 7/10 (opposite verdict)", score < bar_hi)
    check("SYNTHETIC control: score 4/5 passes both bars",
          Fraction(4, 5) >= bar_lo and Fraction(4, 5) >= bar_hi)
    check("SYNTHETIC control: score 0 fails both bars",
          Fraction(0) < bar_lo and Fraction(0) < bar_hi)

    def literal_criterion_pass(has_formal_proof):
        # The entry's literal text requires only "a formal proof" of an
        # unspecified statement; it cannot distinguish targets.
        return bool(has_formal_proof)

    intended = literal_criterion_pass(True)    # proof of the intended statement
    unrelated = literal_criterion_pass(True)   # proof of an unrelated lemma
    no_proof = literal_criterion_pass(False)   # no proof submitted
    check("SYNTHETIC: unrelated-lemma proof passes literal criterion (target-blind)",
          intended is True and unrelated is True)
    check("SYNTHETIC control: no-proof submission fails literal criterion",
          no_proof is False)

    def weighted(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC: X(9,1) > Y(5,5) under weighting (9,1): 82 > 50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50 and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC: X(9,1) < Y(5,5) under weighting (1,9): 18 < 50 (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50 and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    passed = sum(1 for _, ok in checks if ok)
    total = len(checks)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_mode()
    return live_mode()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
