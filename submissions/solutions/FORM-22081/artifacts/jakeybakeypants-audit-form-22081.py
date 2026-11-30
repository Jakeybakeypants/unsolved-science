#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22081 (Unsolved Science).

Catalog entry FORM-22081 wraps the paper "Localizing the Elliott conjecture
at strongly self-absorbing C*-algebras" (2012; DOI 10.1515/crelle-2012-0082)
as a tier1_formal / exact_numeric_verifier problem whose acceptance criteria
read: "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation, submitted via reproducible PR."  The verifier is
still pending (verifiers/pending/form-22081) and the catalog entry pins no
statement, definitions/conventions, proof system/encoding, or numeric
target, so the literal criteria are target-blind and admit opposite verdicts
under different unstated bars.

This artifact does two things:

  * live mode (default): verifies the source identity (title + year) for
    DOI 10.1515/crelle-2012-0082 against Crossref and OpenAlex.  At least
    one provider must confirm; HTTP 429/404 responses count as SKIP.
  * --offline mode: re-reads the catalog record from
    web/data/shards/formal-sciences.json, checks the entry's structure, and
    then runs labeled SYNTHETIC exact-fraction fixtures demonstrating that
    the unpinned criteria flip verdicts (pass-bar flip, target-blind proof
    acceptance, weighting rank flip).  All fixtures are synthetic and are
    labeled as such; they make no claim about the source paper's content.

Python 3.12 standard library only.  Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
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

PROBLEM_ID = "FORM-22081"
DOI = "10.1515/crelle-2012-0082"
EXPECTED_TITLE = "Localizing the Elliott conjecture at strongly self-absorbing C*-algebras"
EXPECTED_YEAR = 2012
SHARD_REL = Path("web/data/shards/formal-sciences.json")

# Terms that would pin down a formal target if any of them appeared in the
# catalog statement or criteria.  Word-boundary matched (case-insensitive).
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
# Subject terms from the paper title; a pinned entry would name at least one.
SUBJECT_TERMS = ["elliott", "c*-algebra", "self-absorbing", "localizing"]

RESULTS = []  # (name, ok, detail)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)


def normalize_title(text):
    text = re.sub(r"<[^>]+>", " ", text or "")  # strip HTML markup (Crossref titles)
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def titles_match(a, b):
    na, nb = normalize_title(a), normalize_title(b)
    return na == nb or na in nb or nb in na


def fetch_json(url):
    """Return (status, payload). status in {ok, skip, error}."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "skip", f"HTTP {e.code}"
        return "error", f"HTTP {e.code}"
    except Exception as e:  # network, JSON, etc.
        return "error", repr(e)


def crossref_years(msg):
    years = []
    for key in ("published-print", "published-online", "issued", "created"):
        node = msg.get(key) or {}
        for part in node.get("date-parts") or []:
            if part and isinstance(part[0], int):
                years.append(part[0])
    return years


def live_checks():
    confirmed = skipped = failed = 0

    # --- Crossref ---
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(url)
    if status == "skip":
        skipped += 1
        print(f"[SKIP] Crossref lookup for DOI {DOI} -- {payload}")
    elif status == "error":
        failed += 1
        check("Crossref lookup", False, str(payload))
    else:
        msg = payload.get("message") or {}
        titles = msg.get("title") or []
        title_ok = any(titles_match(t, EXPECTED_TITLE) for t in titles)
        years = crossref_years(msg)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref title+year", True, f"titles={titles} years={years}")
        else:
            failed += 1
            check("Crossref title+year", False, f"titles={titles} years={years}")

    # --- OpenAlex ---
    url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(url)
    if status == "skip":
        skipped += 1
        print(f"[SKIP] OpenAlex lookup for DOI {DOI} -- {payload}")
    elif status == "error":
        failed += 1
        check("OpenAlex lookup", False, str(payload))
    else:
        title = payload.get("display_name") or payload.get("title") or ""
        year = payload.get("publication_year")
        title_ok = titles_match(title, EXPECTED_TITLE)
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex title+year", True, f"title={title!r} year={year} id={payload.get('id')}")
        else:
            failed += 1
            check("OpenAlex title+year", False, f"title={title!r} year={year}")

    check(
        ">=1 provider confirms source identity",
        confirmed >= 1 and failed == 0,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )
    return confirmed, skipped, failed


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / SHARD_REL
        if candidate.is_file():
            return candidate
    cwd_candidate = Path.cwd() / SHARD_REL
    if cwd_candidate.is_file():
        return cwd_candidate
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, "shard not found"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it, str(shard)
    return None, f"{PROBLEM_ID} not in {shard}"


def term_present(term, text):
    return re.search(r"\b" + re.escape(term) + r"\b", text, flags=re.IGNORECASE) is not None


def catalog_checks():
    rec, where = load_record()
    check("catalog record loads", rec is not None, where)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    combined = statement + " " + criteria

    check("record id", rec.get("id") == PROBLEM_ID, rec.get("id"))
    check("record status open", rec.get("status") == "open", rec.get("status"))
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", ver.get("tier"))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier", ver.get("adapter"))
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/form-22081", ver.get("verifier_repo"))
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}",
    )
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement, statement[:60])
    check("criteria demand formal proof", "Formal proof" in criteria, criteria[:60])
    check("entry self-flags spec_audit", rec.get("spec_audit") == "community_audit_needed", rec.get("spec_audit"))
    check("publication year 2012", rec.get("publication_year") == EXPECTED_YEAR, rec.get("publication_year"))

    present = [t for t in PINNING_TERMS if term_present(t, combined)]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    subject_present = [t for t in SUBJECT_TERMS if term_present(t, combined)]
    check("statement+criteria name no subject term", subject_present == [], f"present={subject_present}")


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; no claim about the source paper) ---")

    # 1) Pass-bar flip: the criteria state no numeric bar for the
    #    "exact algebraic/numeric verification" disjunct, so the same score
    #    passes one unstated bar and fails another.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # 2) Target-blindness: the literal criterion "a formal proof exists"
    #    cannot distinguish a proof of the intended (unpinned) target from a
    #    proof of an unrelated lemma, because no target statement is pinned.
    def literal_criterion(proof):
        return proof is not None  # "Formal proof ... submitted via reproducible PR"

    intended = literal_criterion("proof-of-intended-target")
    unrelated = literal_criterion("proof-of-unrelated-lemma")
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically", intended and unrelated)
    check("SYNTHETIC no-proof control fails literal criterion", not literal_criterion(None))

    # 3) Weighting rank flip: with no pinned metric weighting, two candidate
    #    submissions swap ranks under different unstated weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(v, w):
        return (v[0] * w[0] + v[1] * w[1]) / (w[0] + w[1])

    w1, w2 = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    check("SYNTHETIC X>Y under weighting (9,1)", weighted(x, w1) > weighted(y, w1),
          f"X={weighted(x, w1)} Y={weighted(y, w1)}")
    check("SYNTHETIC X<Y under weighting (1,9)", weighted(x, w2) < weighted(y, w2),
          f"X={weighted(x, w2)} Y={weighted(y, w2)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="skip live provider checks")
    args = parser.parse_args()

    if not args.offline:
        live_checks()
    catalog_checks()
    synthetic_fixtures()

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    overall = passed == total and total > 0
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} ({passed}/{total} checks)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
