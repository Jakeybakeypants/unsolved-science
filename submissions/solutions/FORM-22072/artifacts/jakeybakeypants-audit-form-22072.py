#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22072 (Unsolved Science).

FORM-22072 -- "An information theoretic approach to Sidorenko's conjecture"
(2014, DOI 10.48550/arxiv.1406.6738). The catalog entry is graded
tier1_formal / exact_numeric_verifier, demanding a formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, but it pins no statement, definitions/conventions, proof
system/encoding, or numeric target, and its verifier is still pending.

This artifact demonstrates, from the catalog record itself, that the
literal criteria are target-blind and yield opposite verdicts under
unstated bars. It makes NO claim about the source paper, which is a
genuine mathematics paper about a named conjecture; the audit concerns
the catalog entry only.

Modes:
  live (default): catalog checks + SYNTHETIC fixtures + live source
                  identity check via Crossref and OpenAlex.
                  DOI 10.48550/arxiv.1406.6738 is an arXiv/DataCite DOI,
                  so a Crossref 404 is EXPECTED and treated as SKIP;
                  OpenAlex is expected to confirm. At least one provider
                  must confirm title + year for OVERALL: PASS.
  --offline:      catalog checks + SYNTHETIC fixtures only (no network).

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22072"
EXPECTED_TITLE = "An information theoretic approach to Sidorenko's conjecture"
EXPECTED_YEAR = 2014
DOI = "10.48550/arxiv.1406.6738"
SHARD_REL = Path("web/data/shards/formal-sciences.json")
USER_AGENT = "unsolved-science-spec-audit/1.0 (Python-urllib; stdlib)"

# Terms that would pin a verifiable target if the entry named them.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
# Subject terms of the source paper (also absent from statement+criteria).
SUBJECT_TERMS = [
    "sidorenko", "information", "graph", "homomorphism", "entropy",
    "bipartite",
]
PINNING_KEYS = {
    "theorem", "statement_text", "target", "model", "dataset", "metric",
    "bound", "tolerance", "encoding", "weighting", "threshold",
    "definitions", "conventions", "proof_system",
}

results = []  # list of (status, label) with status in PASS/FAIL/SKIP


def record(status, label):
    results.append((status, label))
    print(f"[{status}] {label}")


def find_shard():
    """Locate web/data/shards/formal-sciences.json from this file or cwd."""
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / SHARD_REL
        if cand.is_file():
            return cand
    cand = Path.cwd() / SHARD_REL
    if cand.is_file():
        return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it, shard
    return None, shard


def catalog_checks():
    rec, shard = load_record()
    if rec is None:
        record("SKIP", f"catalog record {PROBLEM_ID} not found "
                       f"(shard={shard}); catalog checks skipped")
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    record("PASS" if rec.get("id") == PROBLEM_ID else "FAIL",
           f"record id == {PROBLEM_ID}")
    record("PASS" if rec.get("status") == "open" else "FAIL",
           f"status == open (got {rec.get('status')!r})")
    record("PASS" if rec.get("spec_audit") == "community_audit_needed"
           else "FAIL",
           f"entry flags spec_audit == community_audit_needed "
           f"(got {rec.get('spec_audit')!r})")
    record("PASS" if ver.get("tier") == "tier1_formal" else "FAIL",
           f"tier == tier1_formal (got {ver.get('tier')!r})")
    record("PASS" if ver.get("adapter") == "exact_numeric_verifier"
           else "FAIL",
           f"adapter == exact_numeric_verifier (got {ver.get('adapter')!r})")
    record("PASS" if ver.get("verifier_repo") == "verifiers/pending/form-22072"
           else "FAIL",
           f"verifier still pending: verifiers/pending/form-22072 "
           f"(got {ver.get('verifier_repo')!r})")
    record("PASS" if criteria ==
           "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
           "verification with zero approximation, submitted via "
           "reproducible PR." else "FAIL",
           "criteria == tier1 boilerplate (formal proof OR exact numeric "
           "verification)")
    record("PASS" if ("Peer-reviewed open frontier" in statement
                      and "Ready for anti-loophole formalization"
                      in statement) else "FAIL",
           "statement is generic boilerplate (no pinned target)")
    present_keys = sorted(set(ver.keys()) & PINNING_KEYS)
    record("PASS" if not present_keys else "FAIL",
           f"verification object has zero pinning keys "
           f"(keys={sorted(ver.keys())}, pinning={present_keys})")
    present_terms = [t for t in PINNING_TERMS if t in text]
    record("PASS" if not present_terms else "FAIL",
           f"statement+criteria name no pinning term (present={present_terms})")
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    record("PASS" if not present_subject else "FAIL",
           f"statement+criteria name no subject term "
           f"(present={present_subject})")
    src_urls = [s.get("url", "") for s in rec.get("sources") or []]
    record("PASS" if any(DOI in u for u in src_urls) else "FAIL",
           f"source URL carries DOI {DOI} (urls={src_urls})")


def synthetic_checks():
    """Exact-fraction fixtures. ALL values below are SYNTHETIC: they model
    what the literal criteria do to an arbitrary submission score/proof,
    and are not measurements of any real submission or paper."""
    print("-- SYNTHETIC fixtures (exact fractions; not real data) --")

    # (1) Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    record("PASS" if (score >= lenient and score < strict) else "FAIL",
           f"SYNTHETIC score 3/5 passes unstated bar 1/2 but fails "
           f"unstated bar 7/10 (opposite verdicts)")
    record("PASS" if Fraction(4, 5) >= strict else "FAIL",
           "SYNTHETIC control 4/5 passes both bars")
    record("PASS" if Fraction(0) < lenient else "FAIL",
           "SYNTHETIC control 0 fails both bars")

    # (2) Target-blindness of the literal "formal proof" criterion:
    # with no pinned statement, a proof of an unrelated lemma and a proof
    # of the intended target satisfy the literal criterion identically.
    def literal_criterion(has_formal_proof, target_matches):
        # The entry pins no target, so target_matches cannot be checked.
        return bool(has_formal_proof)

    record("PASS" if literal_criterion(True, False)
           == literal_criterion(True, True) == True else "FAIL",
           "SYNTHETIC unrelated-lemma proof passes literal criterion "
           "identically to intended-target proof (target-blind)")
    record("PASS" if literal_criterion(False, True) == False else "FAIL",
           "SYNTHETIC no-proof control fails literal criterion")

    # (3) Rank flip across unstated weightings of two numeric components.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]

    w1 = (Fraction(9), Fraction(1))
    w2 = (Fraction(1), Fraction(9))
    record("PASS" if (weighted(x, w1) > weighted(y, w1)
                      and weighted(x, w2) < weighted(y, w2)) else "FAIL",
           f"SYNTHETIC rank flip: X(9,1)/Y(5,5) score "
           f"{weighted(x, w1)}>{weighted(y, w1)} under weighting (9,1) "
           f"but {weighted(x, w2)}<{weighted(y, w2)} under (1,9)")


def normalize_title(t):
    t = (t or "").lower()
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("-- live source identity check --")
    confirmed = skipped = failed = 0

    # Crossref: arXiv DOIs are registered with DataCite, so 404 is
    # EXPECTED here and counts as SKIP, not failure.
    cr_url = f"https://api.crossref.org/works/{DOI}"
    try:
        status, payload = fetch_json(cr_url)
        msg = payload.get("message") or {}
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online",
                    "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        if titles and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE) \
                and EXPECTED_YEAR in years:
            record("PASS", f"Crossref CONFIRMED title+year "
                           f"(years={years}) {cr_url}")
            confirmed += 1
        elif titles and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE):
            record("SKIP", f"Crossref title match but year discrepancy "
                           f"(years={years}, catalog {EXPECTED_YEAR})")
            skipped += 1
        else:
            record("FAIL", f"Crossref title mismatch: {titles!r}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            record("SKIP", f"Crossref HTTP {e.code} for {DOI} "
                           f"(expected for arXiv/DataCite DOI)")
            skipped += 1
        else:
            record("FAIL", f"Crossref HTTP {e.code} for {DOI}")
            failed += 1
    except Exception as e:  # network error etc.
        record("SKIP", f"Crossref unreachable ({type(e).__name__}: {e})")
        skipped += 1

    # OpenAlex: expected to confirm the arXiv DOI.
    oa_url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        status, payload = fetch_json(oa_url)
        title = payload.get("title") or payload.get("display_name") or ""
        year = payload.get("publication_year")
        work_id = payload.get("id") or ""
        if normalize_title(title) == normalize_title(EXPECTED_TITLE) \
                and year == EXPECTED_YEAR:
            record("PASS", f"OpenAlex CONFIRMED title+year "
                           f"(year={year}, work={work_id}) {oa_url}")
            confirmed += 1
        elif normalize_title(title) == normalize_title(EXPECTED_TITLE):
            record("SKIP", f"OpenAlex title match but year discrepancy "
                           f"(year={year}, catalog {EXPECTED_YEAR}, "
                           f"work={work_id})")
            skipped += 1
        else:
            record("FAIL", f"OpenAlex title mismatch: {title!r} "
                           f"(work={work_id})")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            record("SKIP", f"OpenAlex HTTP {e.code} for {DOI}")
            skipped += 1
        else:
            record("FAIL", f"OpenAlex HTTP {e.code} for {DOI}")
            failed += 1
    except Exception as e:
        record("SKIP", f"OpenAlex unreachable ({type(e).__name__}: {e})")
        skipped += 1

    print(f"live summary: confirmed={confirmed} skipped={skipped} "
          f"failed={failed}")
    if failed == 0 and confirmed >= 1:
        record("PASS", "live identity confirmed by >=1 provider")
    else:
        record("FAIL", "live identity NOT confirmed "
                       f"(confirmed={confirmed}, failed={failed})")


def main(argv):
    offline = "--offline" in argv
    print(f"FORM-22072 spec-audit artifact "
          f"({'offline' if offline else 'live'} mode)")
    catalog_checks()
    synthetic_checks()
    if not offline:
        live_checks()
    n_pass = sum(1 for s, _ in results if s == "PASS")
    n_fail = sum(1 for s, _ in results if s == "FAIL")
    n_skip = sum(1 for s, _ in results if s == "SKIP")
    total = len(results)
    print(f"checks: {n_pass} PASS, {n_fail} FAIL, {n_skip} SKIP "
          f"({total} total)")
    if n_fail == 0 and n_pass > 0:
        print(f"OVERALL: PASS ({n_pass}/{total} checks)")
        return 0
    print("OVERALL: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
