#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22106 (Unsolved Science).

FORM-22106 -- "Onsager's Conjecture for the Incompressible Euler Equations
in Bounded Domains" (2017, DOI 10.1007/s00205-017-1189-x).

The catalog entry grades this item tier1_formal / exact_numeric_verifier,
demanding a formal proof or zero-approximation numeric verification, yet it
pins no statement, definitions/conventions, proof system/encoding, or numeric
target, and its verifier is still pending (verifiers/pending/form-22106).

This artifact:
  * Live mode (default): verifies the source identity (title + year) via
    Crossref and OpenAlex. HTTP 429/404 from a provider is treated as SKIP;
    at least one provider must CONFIRM, and any provider that answers with a
    mismatched title/year counts as a failure.
  * Offline mode (--offline): re-reads the catalog record and confirms the
    missing pinning directly from it, then runs clearly labeled SYNTHETIC
    exact-fraction fixtures demonstrating that the literal criteria are
    target-blind and admit opposite verdicts under unstated bars.

The synthetic fixtures are illustrations of the criteria's logic only; they
are not measurements of the source paper or of any real submission. This
audit makes no claim that the source paper lacks a target -- it is a genuine
math paper about a named conjecture; the loophole is in the catalog entry.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import sys
import unicodedata
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00205-017-1189-x"
EXPECTED_TITLE = "Onsager's Conjecture for the Incompressible Euler Equations in Bounded Domains"
EXPECTED_YEAR = 2017
PROBLEM_ID = "FORM-22106"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "onsager", "euler", "incompressible", "bounded domain", "velocity",
    "energy", "regularity", "weak solution", "holder", "dissipation",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def skip(name, detail=""):
    print(f"[SKIP] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(t):
    t = unicodedata.normalize("NFKC", t or "")
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(t.lower().split())


def fetch_json(url):
    """Return (status, payload). status in {'ok','skip','error'}."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "skip", f"HTTP {e.code}"
        return "error", f"HTTP {e.code}"
    except Exception as e:  # network failure etc. -> treat as skip, never crash
        return "skip", str(e)


def crossref_years(msg):
    years = []
    for key in ("published", "issued", "published-print", "published-online", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and isinstance(dp[0][0], int):
            years.append(dp[0][0])
    return years


def live_checks():
    confirmed = 0
    failed = 0

    status, payload = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status == "ok":
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        got = normalize_title(titles[0]) if titles else ""
        years = crossref_years(msg)
        title_ok = got == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref title+year match (years={years})")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch: title_ok={title_ok} years={years} got={got!r}")
    elif status == "skip":
        skip("Crossref", payload)
    else:
        failed += 1
        print(f"[FAIL] Crossref error: {payload}")

    status, payload = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status == "ok":
        got = normalize_title(payload.get("title") or payload.get("display_name") or "")
        year = payload.get("publication_year")
        title_ok = got == normalize_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex title+year match (year={year}, id={payload.get('id')})")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch: title_ok={title_ok} year={year} got={got!r}")
    elif status == "skip":
        skip("OpenAlex", payload)
    else:
        failed += 1
        print(f"[FAIL] OpenAlex error: {payload}")

    print(f"confirmed={confirmed} failed={failed}")
    check("live: at least one provider confirms identity", confirmed >= 1)
    check("live: no provider contradicts identity", failed == 0)


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if cand.is_file():
            return cand
    cand = Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json"
    return cand if cand.is_file() else None


def offline_checks():
    shard = find_shard()
    if shard is None:
        skip("catalog checks", "formal-sciences shard not found next to artifact/cwd")
    else:
        data = json.loads(shard.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
        rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
        check("catalog: record FORM-22106 exists", rec is not None)
        if rec is not None:
            ver = rec.get("verification") or {}
            check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal",
                  f"tier={ver.get('tier')}")
            check("catalog: adapter is exact_numeric_verifier",
                  ver.get("adapter") == "exact_numeric_verifier",
                  f"adapter={ver.get('adapter')}")
            check("catalog: verifier still pending",
                  (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
                  f"verifier_repo={ver.get('verifier_repo')}")
            check("catalog: entry flags community_audit_needed",
                  rec.get("spec_audit") == "community_audit_needed",
                  f"spec_audit={rec.get('spec_audit')}")
            pinning_keys = set(ver.keys()) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
            check("catalog: verification object has zero pinning keys",
                  pinning_keys == set(), f"extra keys={sorted(pinning_keys)}")
            text = normalize_title((rec.get("statement") or "") + " " + (ver.get("criteria") or ""))
            present_pin = [t for t in PINNING_TERMS if t in text]
            present_subj = [t for t in SUBJECT_TERMS if t in text]
            check("catalog: statement+criteria name no pinning term",
                  present_pin == [], f"present={present_pin}")
            check("catalog: statement+criteria name no subject term",
                  present_subj == [], f"present={present_subj}")
            check("catalog: source DOI matches",
                  any(DOI in (s.get("url") or "") for s in rec.get("sources") or []))

    print("\nSYNTHETIC exact-fraction fixtures (illustrations of the criteria's logic only):")

    # Opposite verdicts under unstated bars: score 3/5 passes bar 1/2, fails 7/10.
    score = Fraction(3, 5)
    check("synthetic: 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("synthetic: 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion "a formal proof exists" cannot
    # distinguish a proof of the intended (unpinned) target from a proof of
    # an unrelated lemma.
    def literal_criterion(proof):
        return proof is not None  # entry pins no target, so any proof "passes"

    check("synthetic: intended-target proof passes literal criterion",
          literal_criterion("proof-of-intended-target"))
    check("synthetic: unrelated-lemma proof passes identically (target-blind)",
          literal_criterion("proof-of-unrelated-lemma"))
    check("synthetic: no-proof control fails literal criterion",
          not literal_criterion(None))

    # Rank flip under unstated weighting.
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(c, w):
        return (w[0] * c[0] + w[1] * c[1]) / (w[0] + w[1])

    x1, y1 = weighted(X, (9, 1)), weighted(Y, (9, 1))
    x2, y2 = weighted(X, (1, 9)), weighted(Y, (1, 9))
    check("synthetic: weighting (9,1) ranks X>Y (41/50 > 1/2)",
          x1 == Fraction(41, 50) and y1 == Fraction(1, 2) and x1 > y1)
    check("synthetic: weighting (1,9) ranks X<Y (9/50 < 1/2)",
          x2 == Fraction(9, 50) and y2 == Fraction(1, 2) and x2 < y2)


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total and total > 0:
        print(f"\nOVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"\nOVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
