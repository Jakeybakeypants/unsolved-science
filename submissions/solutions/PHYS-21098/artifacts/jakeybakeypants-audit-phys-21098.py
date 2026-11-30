#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21098 (Unsolved Science).

Demonstrates a concrete failure in the catalog acceptance criteria for
PHYS-21098 ("6G: The Personal Tactile Internet—And Open Questions for
Information Theory", 2021, DOI 10.1109/mbits.2021.3118662):

  * The entry is graded tier1_formal / exact_numeric_verifier demanding a
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
    with zero approximation", but the catalog entry pins no statement,
    definitions/conventions, proof system/encoding, or numeric target, and
    the verifier is still pending. The literal criteria are therefore
    target-blind and admit opposite verdicts under unstated bars.

This artifact does NOT claim anything about the source paper's content; the
audit is about the catalog entry only.

Modes:
  live (default): verify the source identity (title + year) via Crossref
    and OpenAlex (at least one provider must confirm; 429/404 treated as
    SKIP), plus catalog-record checks.
  --offline: catalog-record checks plus SYNTHETIC exact-fraction fixtures
    (clearly labeled synthetic; they are not measurements of anything).

Exit code 0 and "OVERALL: PASS" on success; 1 otherwise.
Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21098"
DOI = "10.1109/mbits.2021.3118662"
EXPECTED_TITLE = "6G: The Personal Tactile Internet—And Open Questions for Information Theory"
EXPECTED_YEAR = 2021
EXPECTED_TIER = "tier1_formal"
EXPECTED_VERIFIER = "verifiers/pending/phys-21098"

# Terms that would pin a formal-proof / exact-numeric target. If the catalog
# entry pinned any of these, the criteria would not be target-blind.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
# Subject terms of the paper itself; the boilerplate statement names none.
SUBJECT_TERMS = [
    "6g", "tactile internet", "information theory", "open questions",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def load_record():
    """Load the PHYS-21098 record from the physical-sciences shard."""
    shard = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if rec is None:
        check("catalog record PHYS-21098 present", False, "record not found in shard")
        return
    check("catalog record PHYS-21098 present", True)

    check("title matches expected", rec.get("title") == EXPECTED_TITLE, repr(rec.get("title")))
    check("publication_year is 2021", rec.get("publication_year") == EXPECTED_YEAR,
          repr(rec.get("publication_year")))

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == EXPECTED_TIER, repr(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier",
          repr(ver.get("adapter")))
    check("verifier still pending", ver.get("verifier_repo") == EXPECTED_VERIFIER,
          repr(ver.get("verifier_repo")))

    # The verification object must carry no pinning keys beyond the boilerplate
    # metadata; otherwise the target would be pinned somewhere.
    expected_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(ver.keys()) == expected_keys,
          f"keys={sorted(ver.keys())}")

    criteria = ver.get("criteria", "")
    check("criteria demand formal proof or zero-approximation verification",
          "Formal proof" in criteria and "zero approximation" in criteria,
          repr(criteria))

    statement = rec.get("statement", "")
    check("statement is boilerplate (peer-reviewed open frontier)",
          statement.startswith("Peer-reviewed open frontier"),
          repr(statement[:80]))

    combined = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in combined]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in combined]
    check("statement+criteria name no subject term", present_subj == [], f"present={present_subj}")

    check("entry itself flags spec_audit needed",
          rec.get("spec_audit") == "community_audit_needed",
          repr(rec.get("spec_audit")))

    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the expected DOI", src == f"https://doi.org/{DOI}", repr(src))


def synthetic_fixtures():
    """Labeled SYNTHETIC fixtures (exact fractions). These are not
    measurements; they demonstrate that the unpinned criteria admit
    opposite verdicts for identical inputs under different unstated bars."""
    print("\n--- SYNTHETIC exact-fraction fixtures (not measurements) ---")

    def passes(score, bar):
        return score >= bar

    # A numeric-verification score of 3/5 flips verdict with the bar.
    check("SYNTHETIC score 3/5 passes bar 1/2", passes(Fraction(3, 5), Fraction(1, 2)))
    check("SYNTHETIC score 3/5 fails bar 7/10", not passes(Fraction(3, 5), Fraction(7, 10)))
    check("SYNTHETIC control 4/5 passes both bars",
          passes(Fraction(4, 5), Fraction(1, 2)) and passes(Fraction(4, 5), Fraction(7, 10)))
    check("SYNTHETIC control 0 fails both bars",
          not passes(Fraction(0), Fraction(1, 2)) and not passes(Fraction(0), Fraction(7, 10)))

    # Target-blindness: the literal criterion ("a formal proof exists") is
    # satisfied identically by a proof of the intended target and by a proof
    # of an unrelated lemma, because no target statement is pinned.
    def literal_formal_criterion(proof):
        return proof is not None and proof.get("machine_checked") is True

    intended = {"machine_checked": True, "target": "intended-statement"}
    unrelated = {"machine_checked": True, "target": "unrelated-lemma"}
    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_formal_criterion(intended))
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically (target-blind)",
          literal_formal_criterion(unrelated) == literal_formal_criterion(intended))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_formal_criterion(None))

    # Rank flip: two-component scores X=(9,1), Y=(5,5) swap order when the
    # unstated component weighting changes.
    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC X outranks Y under weighting (9,1)",
          weighted(x, (Fraction(9), Fraction(1))) > weighted(y, (Fraction(9), Fraction(1))))
    check("SYNTHETIC X ranks below Y under weighting (1,9) (rank flip)",
          weighted(x, (Fraction(1), Fraction(9))) < weighted(y, (Fraction(1), Fraction(9))))


def normalize_title(t):
    t = t.lower()
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("\n--- Live source identity checks ---")
    confirmed = 0
    skipped = 0
    failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published-print", "published-online", "published", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        title_ok = bool(titles) and normalize_title(titles[0]) == expected_norm
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref: title match, years={years}")
        else:
            failed += 1
            print(f"[FAILED] Crossref: title_ok={title_ok} years={years} title={titles[:1]}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == expected_norm
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex ({data.get('id')}): title match, year={year}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex: title_ok={title_ok} year={year} title={title!r}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one live provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no live provider contradicts source identity", failed == 0,
          f"failed={failed}")


def main():
    offline = "--offline" in sys.argv[1:]
    catalog_checks()
    synthetic_fixtures()
    if not offline:
        live_checks()

    total = len(results)
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\nOVERALL: {'PASS' if passed == total else 'FAIL'} ({passed}/{total} checks)")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
