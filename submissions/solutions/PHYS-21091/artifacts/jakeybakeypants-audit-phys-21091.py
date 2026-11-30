#!/usr/bin/env python3
"""Spec-audit artifact for Unsolved Science problem PHYS-21091.

PHYS-21091 catalogs the 2022 review paper "Mediterranean cyclones: current
knowledge and open questions on dynamics, prediction, climatology and
impacts" (DOI 10.5194/wcd-3-173-2022) as tier1_formal /
exact_numeric_verifier with criteria "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR." and a pending verifier (verifiers/pending/phys-21091).

This artifact demonstrates, from the catalog record itself, that the entry
pins no statement, dataset, metric, bound, or tolerance, so the literal
criteria are target-blind and admit opposite verdicts under unstated bars.

Modes:
  live (default): verify the DOI title+year via Crossref and OpenAlex.
                  Requires >=1 provider to confirm; HTTP 429/404 -> SKIP.
  --offline:      catalog-record checks plus labeled SYNTHETIC exact-fraction
                  fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21091"
DOI = "10.5194/wcd-3-173-2022"
EXPECTED_TITLE = (
    "Mediterranean cyclones: current knowledge and open questions on "
    "dynamics, prediction, climatology and impacts"
)
EXPECTED_YEAR = 2022
EXPECTED_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
EXPECTED_VERIFIER = "verifiers/pending/phys-21091"
SHARD = Path("web/data/shards/physical-sciences.json")

# Terms that would pin a formal/numeric target if present in the entry's
# statement+criteria. Generic boilerplate words from the criteria text
# itself ("formal", "exact", "numeric", "proof") are deliberately excluded:
# they name no target and pin nothing.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
]
SUBJECT_TERMS = ["cyclone", "mediterranean"]


def load_record():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t.lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    """Return ('CONFIRMED'|'SKIP'|'FAILED', detail)."""
    url = "https://api.crossref.org/works/" + DOI
    try:
        msg = fetch_json(url)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAILED", f"Crossref HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"Crossref error: {e}"
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        try:
            years.append(msg[key]["date-parts"][0][0])
        except Exception:
            pass
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    detail = f"Crossref title={title!r} years={years}"
    if title_ok and year_ok:
        note = "" if EXPECTED_YEAR in years else " (print/online year +-1)"
        return "CONFIRMED", detail + note
    return "FAILED", detail


def check_openalex():
    """Return ('CONFIRMED'|'SKIP'|'FAILED', detail)."""
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        work = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAILED", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex error: {e}"
    title = work.get("title") or work.get("display_name") or ""
    year = work.get("publication_year")
    wid = work.get("id", "")
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
    detail = f"OpenAlex {wid} title={title!r} year={year}"
    if title_ok and year_ok:
        note = "" if year == EXPECTED_YEAR else " (print/online year +-1)"
        return "CONFIRMED", detail + note
    return "FAILED", detail


def run_live():
    results = [check_crossref(), check_openalex()]
    confirmed = sum(1 for s, _ in results if s == "CONFIRMED")
    skipped = sum(1 for s, _ in results if s == "SKIP")
    failed = sum(1 for s, _ in results if s == "FAILED")
    for status, detail in results:
        print(f"[{status}] {detail}")
    ok = confirmed >= 1 and failed == 0
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


class Checks:
    def __init__(self):
        self.passed = 0
        self.total = 0

    def check(self, name, cond, detail=""):
        self.total += 1
        status = "PASS" if cond else "FAIL"
        if cond:
            self.passed += 1
        line = f"[{status}] {name}"
        if detail:
            line += f" -- {detail}"
        print(line)
        return cond


def run_offline():
    c = Checks()
    rec = load_record()
    c.check("catalog record exists", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    c.check("status is open", rec.get("status") == "open",
            f"status={rec.get('status')!r}")
    c.check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
            f"tier={ver.get('tier')!r}")
    c.check("adapter is exact_numeric_verifier",
            ver.get("adapter") == "exact_numeric_verifier",
            f"adapter={ver.get('adapter')!r}")
    c.check("verifier is pending",
            ver.get("verifier_repo") == EXPECTED_VERIFIER,
            f"verifier_repo={ver.get('verifier_repo')!r}")
    c.check("criteria text is the tier1 boilerplate",
            criteria == EXPECTED_CRITERIA)
    pinning_keys = set(ver.keys()) - {
        "tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    c.check("verification object has zero pinning keys",
            pinning_keys == set(), f"extra keys={sorted(pinning_keys)}")
    present = [t for t in PINNING_TERMS if t in text]
    c.check("statement+criteria name no pinning term", present == [],
            f"present={present}")
    subject = [t for t in SUBJECT_TERMS if t in text]
    c.check("statement+criteria name no subject term", subject == [],
            f"present={subject}")
    c.check("statement is generic boilerplate",
            "Peer-reviewed open frontier" in statement
            and "Ready for anti-loophole" in statement)
    c.check("entry self-flags spec_audit community_audit_needed",
            rec.get("spec_audit") == "community_audit_needed",
            f"spec_audit={rec.get('spec_audit')!r}")
    src_urls = [s.get("url", "") for s in rec.get("sources") or []]
    c.check("source URL is the DOI",
            f"https://doi.org/{DOI}" in src_urls, f"sources={src_urls}")
    c.check("publication year is 2022",
            rec.get("publication_year") == EXPECTED_YEAR,
            f"year={rec.get('publication_year')!r}")

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    # These fixtures are invented numbers. They prove only that the literal
    # criteria text, which pins no bar, admits opposite verdicts.
    print("--- SYNTHETIC fixtures (invented exact fractions) ---")
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    c.check("SYNTHETIC score 3/5 passes unstated bar 1/2",
            score >= lenient, f"{score} >= {lenient}")
    c.check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
            score < strict, f"{score} < {strict}")
    c.check("SYNTHETIC control 4/5 passes both bars",
            Fraction(4, 5) >= strict)
    c.check("SYNTHETIC control 0 fails both bars",
            Fraction(0) < lenient)

    def literal_formal_pass(submission):
        # The criteria demand "a formal proof" but pin no target statement,
        # so any proof artifact satisfies the literal text.
        return bool(submission.get("has_formal_proof"))

    intended = {"has_formal_proof": True, "proves": "intended statement"}
    unrelated = {"has_formal_proof": True, "proves": "unrelated lemma"}
    noproof = {"has_formal_proof": False, "proves": None}
    c.check("SYNTHETIC intended-target proof passes literal criterion",
            literal_formal_pass(intended))
    c.check("SYNTHETIC unrelated-lemma proof passes identically "
            "(target-blind)", literal_formal_pass(unrelated))
    c.check("SYNTHETIC no-proof control fails literal criterion",
            not literal_formal_pass(noproof))

    x, y = (9, 1), (5, 5)

    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]

    c.check("SYNTHETIC rank flip: weighting (9,1) gives X=82 > Y=50",
            weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
            and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    c.check("SYNTHETIC rank flip: weighting (1,9) gives X=18 < Y=50",
            weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
            and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    ok = c.passed == c.total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"({c.passed}/{c.total} checks)")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures offline")
    args = ap.parse_args(argv)
    return run_offline() if args.offline else run_live()


if __name__ == "__main__":
    sys.exit(main())
