#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22071.

Problem: FORM-22071 — "The Inverse Conjecture for the Gowers Norm over
Finite Fields in Low Characteristic" (2011, DOI 10.1007/s00026-011-0124-3).

Audit angle (about the CATALOG ENTRY, not the source paper): the entry is
graded tier1_formal / exact_numeric_verifier demanding "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation", but the entry pins no statement, definitions/conventions,
proof system/encoding, or numeric target, and its verifier is pending
(verifiers/pending/form-22071). The source paper is a genuine math paper
about a named conjecture; the loophole is that the catalog entry does not
pin which statement a proof must target.

Modes:
  live (default): verify the DOI title+year via Crossref and OpenAlex
    (>=1 provider must confirm; HTTP 429/404 count as SKIP).
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
    proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22071"
TITLE = "The Inverse Conjecture for the Gowers Norm over Finite Fields in Low Characteristic"
YEAR = 2011
DOI = "10.1007/s00026-011-0124-3"
TIMEOUT = 30


def norm_title(t):
    """Normalize a title for comparison: lowercase, strip punctuation, collapse spaces."""
    t = (t or "").lower()
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return " ".join(t.split())


# ---------------------------------------------------------------- live mode

def http_get_json(url):
    """Return (status, payload) for a JSON GET; payload None on error."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:audit@example.org)",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return None, None


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        node = msg.get(key) or {}
        parts = node.get("date-parts") or []
        if parts and parts[0]:
            try:
                years.append(int(parts[0][0]))
            except (TypeError, ValueError):
                pass
    return years


def check_crossref():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    status, payload = http_get_json(url)
    if status in (429, 404) or payload is None:
        print(f"  Crossref: SKIP (status={status})")
        return "skip"
    msg = payload.get("message") or {}
    titles = msg.get("title") or []
    title_ok = any(norm_title(t) == norm_title(TITLE) for t in titles)
    years = crossref_years(msg)
    year_ok = YEAR in years
    if title_ok and year_ok:
        print(f"  Crossref: CONFIRMED (exact title match, years={years})")
        return "confirmed"
    print(f"  Crossref: FAILED (title_ok={title_ok}, years={years})")
    return "failed"


def check_openalex():
    url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(DOI, safe="")
    status, payload = http_get_json(url)
    if status in (429, 404) or payload is None:
        print(f"  OpenAlex: SKIP (status={status})")
        return "skip"
    title_ok = norm_title(payload.get("display_name")) == norm_title(TITLE)
    year = payload.get("publication_year")
    year_ok = (year == YEAR)
    wid = payload.get("id", "?").rsplit("/", 1)[-1]
    if title_ok and year_ok:
        print(f"  OpenAlex: CONFIRMED ({wid}, exact title match, year={year})")
        return "confirmed"
    print(f"  OpenAlex: FAILED ({wid}, title_ok={title_ok}, year={year})")
    return "failed"


def run_live():
    print(f"Live source check for {PROBLEM_ID} (DOI {DOI})")
    results = [check_crossref(), check_openalex()]
    confirmed = results.count("confirmed")
    skipped = results.count("skip")
    failed = results.count("failed")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return ok


# -------------------------------------------------------------- offline mode

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
SUBJECT_TERMS = ["gowers", "inverse", "finite field", "characteristic"]


def find_record():
    """Locate the FORM-22071 record in the catalog shard."""
    here = Path(__file__).resolve()
    # submissions/solutions/FORM-22071/artifacts/<this file> -> repo root is 4 levels up
    candidates = [
        here.parents[4] / "web/data/shards/formal-sciences.json",
        Path.cwd() / "web/data/shards/formal-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def run_offline():
    print(f"Offline exact test for {PROBLEM_ID}")
    checks = []

    def check(name, cond):
        checks.append(cond)
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

    rec = find_record()
    check("catalog record found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL (record not found)")
        return False

    check("id matches", rec.get("id") == PROBLEM_ID)
    check("title matches", rec.get("title") == TITLE)
    check("publication_year is 2011", rec.get("publication_year") == YEAR)
    check("status is open", rec.get("status") == "open")
    check("entry flags spec_audit needed", rec.get("spec_audit") == "community_audit_needed")

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-22071")
    pinning_keys = [k for k in ver if k not in ("adapter", "compute_runs_on", "criteria", "tier", "verifier_repo")]
    check(f"verification object has zero pinning keys (found {pinning_keys})", pinning_keys == [])

    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    hay = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in hay]
    check(f"statement+criteria name no pinning term (present={present})", present == [])
    subj = [t for t in SUBJECT_TERMS if t in hay]
    check(f"statement+criteria name no subject term (present={subj})", subj == [])
    check("statement is boilerplate (peer-reviewed open frontier)",
          statement.startswith("Peer-reviewed open frontier"))

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("  SYNTHETIC fixtures (exact fractions; illustrative, not real data):")

    # Fixture 1: opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("score 3/5 passes lenient bar 1/2", score >= Fraction(1, 2))
    check("score 3/5 fails strict bar 7/10", score < Fraction(7, 10))
    # Controls.
    check("control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # Fixture 2: target-blindness of the literal criterion.
    # The literal criterion accepts "a formal proof (Lean 4 / Coq) or exact
    # algebraic/numeric verification" without naming a target statement, so a
    # proof of ANY statement satisfies it identically to a proof of the
    # intended (unpinned) target; a submission with no proof fails.
    def literal_verdict(has_proof):
        return has_proof  # literal criterion: only checks a proof exists
    intended = literal_verdict(True)   # proof of the intended target
    unrelated = literal_verdict(True)  # proof of an unrelated lemma
    no_proof = literal_verdict(False)  # no proof at all
    check("unrelated-lemma proof passes literal criterion identically to intended-target proof",
          unrelated == intended == True)
    check("no-proof control fails literal criterion", no_proof == False)

    # Fixture 3: rank flip across unstated weightings.
    # X = (9, 1), Y = (5, 5). Weighting (9,1): X=82 > Y=50. Weighting (1,9): X=18 < Y=50.
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]
    x, y = (9, 1), (5, 5)
    check("weighting (9,1): X(82) > Y(50)", weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50)
    check("weighting (1,9): X(18) < Y(50)", weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50)

    ok = all(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(checks)}/{len(checks)} checks)")
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="run offline catalog + synthetic fixture checks")
    args = parser.parse_args()
    ok = run_offline() if args.offline else run_live()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
