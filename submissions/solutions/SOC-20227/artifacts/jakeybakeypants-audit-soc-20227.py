#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20227 (Unsolved Science).

Audit claim: the catalog entry for SOC-20227 grades a grand-challenges /
supply-chain management paper ("Coordinating multi-level collective action:
how intermediaries and digital governance can help supply chains tackle grand
challenges", 2022, DOI 10.1108/ijopm-07-2022-0432) as tier1_formal with
criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation", yet the entry pins no theorem/statement, no
definitions or conventions, no proof system or encoding, and no numeric
bound, tolerance, dataset, or weighting, and its verifier is pending
(verifiers/pending/soc-20227). The literal criteria are therefore
target-blind and admit opposite verdicts under unstated bars.

This audit is about the catalog entry, not about the source paper: no claim
is made that the paper itself lacks testable claims.

Modes:
  live (default): verify the source identity (title + year) against Crossref
    and OpenAlex; at least one provider must confirm. HTTP 429/404 responses
    are treated as SKIP (provider unavailable / unregistered), not failure.
  --offline: run the catalog-record checks plus SYNTHETIC exact-fraction
    fixtures (clearly labeled synthetic) that demonstrate the loophole.

Python 3.12 standard library only.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20227"
DOI = "10.1108/ijopm-07-2022-0432"
EXPECTED_TITLE = (
    "Coordinating multi-level collective action: how intermediaries and "
    "digital governance can help supply chains tackle grand challenges"
)
EXPECTED_YEAR = 2022
SHARD_REL = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
SUBJECT_TERMS = [
    "collective action", "supply chain", "intermediaries",
    "digital governance",
]
NON_PINNING_KEYS = {"adapter", "compute_runs_on", "criteria", "tier",
                    "verifier_repo"}

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return ok


def find_shard():
    """Locate the catalog shard relative to cwd or this script's location."""
    candidates = [Path.cwd(), Path(__file__).resolve().parent]
    for base in candidates:
        for parent in [base, *base.parents]:
            shard = parent / SHARD_REL
            if shard.is_file():
                return shard
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, None
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it, shard
    return None, shard


def catalog_checks(record):
    ok = True
    ok &= check("catalog record exists", record is not None)
    if record is None:
        return False
    ver = record.get("verification") or {}
    ok &= check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
                f"tier={ver.get('tier')!r}")
    ok &= check("adapter is exact_numeric_verifier",
                ver.get("adapter") == "exact_numeric_verifier",
                f"adapter={ver.get('adapter')!r}")
    ok &= check("verifier is pending",
                str(ver.get("verifier_repo", "")).startswith(
                    "verifiers/pending/"),
                f"verifier_repo={ver.get('verifier_repo')!r}")
    keys = set(ver.keys())
    ok &= check("verification object has zero pinning keys",
                keys <= NON_PINNING_KEYS, f"keys={sorted(keys)}")
    criteria = str(ver.get("criteria", ""))
    ok &= check("criteria demand a formal proof",
                "Formal proof (Lean 4 / Coq)" in criteria,
                f"criteria={criteria!r}")
    text = (str(record.get("statement", "")) + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    ok &= check("statement+criteria name no pinning term",
                present == [], f"present={present}")
    # Subject terms are checked against the criteria only: the boilerplate
    # statement's "Operations & Supply Chain Management" is a field label,
    # not a pinned target. The criteria name no subject term at all.
    subj = [t for t in SUBJECT_TERMS if t in criteria.lower()]
    ok &= check("criteria name no subject term",
                subj == [], f"present={subj}")
    ok &= check("entry flags spec_audit needed",
                record.get("spec_audit") == "community_audit_needed",
                f"spec_audit={record.get('spec_audit')!r}")
    ok &= check("publication year is 2022",
                record.get("publication_year") == EXPECTED_YEAR,
                f"publication_year={record.get('publication_year')!r}")
    src_url = str((record.get("sources") or [{}])[0].get("url", ""))
    ok &= check("source URL carries the DOI", DOI in src_url,
                f"url={src_url!r}")
    return ok


def synthetic_fixtures():
    """SYNTHETIC exact-fraction fixtures (labeled synthetic; not paper data)."""
    print("-- SYNTHETIC fixtures (exact fractions, not paper data) --")
    ok = True
    score = Fraction(3, 5)
    lenient = Fraction(1, 2)
    strict = Fraction(7, 10)
    ok &= check("SYNTHETIC score 3/5 passes unstated bar 1/2",
                score >= lenient, f"{score} >= {lenient}")
    ok &= check("SYNTHETIC same score 3/5 fails unstated bar 7/10 "
                "(opposite verdict)",
                score < strict, f"{score} < {strict}")
    ok &= check("SYNTHETIC control 4/5 passes both bars",
                Fraction(4, 5) >= strict and Fraction(4, 5) >= lenient)
    ok &= check("SYNTHETIC control 0 fails both bars",
                Fraction(0) < lenient and Fraction(0) < strict)

    # Target-blindness: the literal criterion ("a formal proof exists")
    # cannot distinguish a proof of the intended target from a proof of an
    # unrelated lemma, because the entry pins no statement.
    def literal_criterion(proof_of):
        return proof_of is not None  # any proof at all passes literally

    ok &= check("SYNTHETIC intended-target proof passes literal criterion",
                literal_criterion("intended statement"))
    ok &= check("SYNTHETIC unrelated-lemma proof passes literal criterion "
                "identically (target-blind)",
                literal_criterion("unrelated lemma"))
    ok &= check("SYNTHETIC no-proof control fails literal criterion",
                not literal_criterion(None))

    # Rank flip under unstated weighting.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(v, w):
        return (v[0] * w[0] + v[1] * w[1]) / (w[0] + w[1])

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    ok &= check("SYNTHETIC X beats Y under weighting (9,1)",
                weighted(x, w_a) > weighted(y, w_a),
                f"{weighted(x, w_a)} > {weighted(y, w_a)}")
    ok &= check("SYNTHETIC X loses to Y under weighting (1,9) (rank flip)",
                weighted(x, w_b) < weighted(y, w_b),
                f"{weighted(x, w_b)} < {weighted(y, w_b)}")
    return ok


def http_get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "jakeybakeypants-audit-soc-20227/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join(str(t).lower().replace("’", "'").split())


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:  # network etc.
        return "SKIP", f"{type(e).__name__}: {e}"
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
    years = []
    for field in ("issued", "published-print", "published-online",
                  "published", "created"):
        parts = (msg.get(field) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    year_ok = EXPECTED_YEAR in years or any(
        abs(y - EXPECTED_YEAR) <= 1 for y in years)
    detail = f"title_match={title_ok} years={years}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAIL", detail


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"{type(e).__name__}: {e}"
    title_ok = norm_title(data.get("title") or "") == norm_title(EXPECTED_TITLE)
    year = data.get("publication_year")
    year_ok = year == EXPECTED_YEAR or (
        isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
    detail = f"work={data.get('id')} title_match={title_ok} year={year}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAIL", detail


def live_checks():
    print("-- live source check (Crossref + OpenAlex) --")
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check),
                     ("OpenAlex", openalex_check)):
        status, detail = fn()
        print(f"  {name}: {status} -- {detail}")
        if status == "CONFIRMED":
            confirmed += 1
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1
    print(f"  confirmed={confirmed} skipped={skipped} failed={failed}")
    ok = check("at least one provider confirms title+year", confirmed >= 1)
    ok &= check("no provider contradicts title+year", failed == 0)
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="skip live provider checks")
    args = parser.parse_args()

    record, shard = load_record()
    print(f"shard: {shard}")
    ok = catalog_checks(record)
    ok &= synthetic_fixtures()
    if not args.offline:
        ok &= live_checks()
    else:
        print("-- offline mode: live provider checks skipped --")

    total = len(RESULTS)
    passed = sum(1 for _, o, _ in RESULTS if o)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
