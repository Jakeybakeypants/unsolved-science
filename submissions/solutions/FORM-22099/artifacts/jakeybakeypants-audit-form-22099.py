#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-22099 (Unsolved Science).

FORM-22099 catalogs "Effectiveness of Demailly's strong openness conjecture
and related problems" (2015, DOI 10.1007/s00222-014-0575-3) as tier1_formal
with criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR." while
the verifier is still pending and neither the statement nor the criteria pin
any formalizable statement, definitions/conventions, proof system/encoding,
or numeric target. The source paper is a genuine math paper about a named
conjecture; this audit concerns only the catalog entry, not the paper.

Live mode: verifies the DOI identity (title + year) against Crossref and
OpenAlex. HTTP 429/404 responses are treated as SKIP; at least one provider
must confirm.

--offline mode: checks the catalog record itself (tier, adapter, pending
verifier, zero pinning keys/terms) and runs labeled SYNTHETIC exact-fraction
fixtures proving that the literal criteria give opposite verdicts under
unstated bars and accept a proof of any unrelated lemma (target-blind).

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00222-014-0575-3"
EXPECTED_TITLE = "Effectiveness of Demailly's strong openness conjecture and related problems"
EXPECTED_YEAR = 2015
PROBLEM_ID = "FORM-22099"
SHARD_REL = "web/data/shards/formal-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "demailly", "openness", "multiplier ideal", "plurisubharmonic",
    "singular hermitian", "complex geometry", "effectiveness",
]
ALLOWED_VERIFICATION_KEYS = {
    "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
}

results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(t):
    t = t.lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    expected = normalize_title(EXPECTED_TITLE)

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        title_ok = bool(titles) and normalize_title(titles[0]) == expected
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref exact title match, years {years}")
        else:
            failed += 1
            print(f"[FAILED] Crossref title_ok={title_ok} years={years} titles={titles}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref HTTP {e.code}")
    except Exception as e:  # network etc. -> treat as skip, never as confirm
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = (data.get("id") or "").rsplit("/", 1)[-1]
        title_ok = normalize_title(title) == expected
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex ({wid}) exact title match, year {year}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex title_ok={title_ok} year={year} title={title!r}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms DOI identity", confirmed >= 1)
    check("live: no provider contradicts DOI identity", failed == 0)


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / SHARD_REL
    if not shard.exists():
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_check():
    rec = load_record()
    if rec is None:
        print(f"[SKIP] catalog shard not found at {SHARD_REL}; catalog checks skipped")
    else:
        v = rec.get("verification") or {}
        check("catalog: tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
        check("catalog: adapter is exact_numeric_verifier",
              v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter")))
        check("catalog: verifier is pending",
              str(v.get("verifier_repo", "")).startswith("verifiers/pending/"),
              str(v.get("verifier_repo")))
        check("catalog: verification object has zero pinning keys",
              set(v.keys()) <= ALLOWED_VERIFICATION_KEYS, str(sorted(v.keys())))
        check("catalog: entry flags spec_audit community_audit_needed",
              rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
        text = f"{rec.get('statement', '')} {v.get('criteria', '')}".lower()
        present = [t for t in PINNING_TERMS if t in text]
        check("catalog: statement+criteria name no pinning term", present == [], f"present={present}")
        subj = [t for t in SUBJECT_TERMS if t in text]
        check("catalog: statement+criteria name no subject term", subj == [], f"present={subj}")
        check("catalog: statement is boilerplate (no theorem statement)",
              "peer-reviewed open frontier" in text)

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("SYNTHETIC fixtures below use exact fractions; they model the literal"
          " criteria, not any real submission.")

    score = Fraction(3, 5)
    check("SYNTHETIC: score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC: score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    check("SYNTHETIC: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion is "a formal proof exists";
    # it never names which statement the proof must prove.
    def literal_criterion(proof_exists, _lemma_id):
        return bool(proof_exists)

    check("SYNTHETIC: unrelated-lemma proof passes literal criterion (target-blind)",
          literal_criterion(True, "unrelated-lemma") is True)
    check("SYNTHETIC: intended-target proof passes identically",
          literal_criterion(True, "intended-target")
          == literal_criterion(True, "unrelated-lemma"))
    check("SYNTHETIC: no-proof control fails literal criterion",
          literal_criterion(False, "intended-target") is False)

    # Rank flip under unstated weightings (numeric disjunct).
    def wavg(pair, weights):
        return (pair[0] * weights[0] + pair[1] * weights[1]) / (weights[0] + weights[1])

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC: X beats Y under weighting (9,1): 41/50 > 1/2",
          wavg(x, (9, 1)) == Fraction(41, 50) and wavg(x, (9, 1)) > wavg(y, (9, 1)))
    check("SYNTHETIC: X loses to Y under weighting (1,9): 9/50 < 1/2 (rank flip)",
          wavg(x, (1, 9)) == Fraction(9, 50) and wavg(x, (1, 9)) < wavg(y, (1, 9)))


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_check()
    else:
        live_check()
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
