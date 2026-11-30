#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20215 (Unsolved Science).

Demonstrates that the catalog entry for SOC-20215 grades a grand-challenges
paper as tier1_formal ("Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation") while pinning no
theorem/conjecture statement, definitions/conventions, proof system or
encoding, and no numeric target (bound/tolerance/dataset/weighting). The
verifier is still verifiers/pending/soc-20215.

Modes:
  live (default): verify the source identity (DOI title + year) via the
                  Crossref and OpenAlex APIs. Require >= 1 provider to
                  confirm; HTTP 429/404 are treated as SKIP.
  --offline:      catalog-record checks + labeled SYNTHETIC exact-fraction
                  fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/0037549715590594"
EXPECTED_TITLE = (
    "Grand challenges for modeling and simulation: simulation "
    "everywhere—from cyberinfrastructure to clouds to citizens"
)
EXPECTED_YEAR = 2015
PROBLEM_ID = "SOC-20215"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append(ok)
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def normalize_title(text):
    text = re.sub(r"<[^>]+>", " ", text)  # strip HTML markup (e.g. <i>, <sup>)
    text = text.replace("—", " ").replace("–", " ").replace("-", " ")
    text = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-spec-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    skipped = 0
    failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # --- Crossref ---
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        title_ok = normalize_title(title) == expected_norm
        year_ok = EXPECTED_YEAR in years or any(
            abs(y - EXPECTED_YEAR) <= 1 for y in years
        )
        note = f"title match={title_ok}, years={years}"
        if title_ok and year_ok and EXPECTED_YEAR not in years:
            note += " (print/online off-by-one tolerated)"
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref: {note}")
        else:
            failed += 1
            print(f"[FAILED] Crossref: {note}")
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref: HTTP {exc.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref: HTTP {exc.code}")
    except Exception as exc:  # network errors etc.
        skipped += 1
        print(f"[SKIP] Crossref: {exc!r}")

    # --- OpenAlex ---
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == expected_norm
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        note = f"title match={title_ok}, year={year}, id={data.get('id')}"
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex: {note}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex: {note}")
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex: HTTP {exc.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex: HTTP {exc.code}")
    except Exception as exc:
        skipped += 1
        print(f"[SKIP] OpenAlex: {exc!r}")

    print(f"live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms source identity", confirmed >= 1)
    check("no provider contradicts source identity", failed == 0)


def catalog_checks():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record exists", rec is not None)
    if rec is None:
        return
    check("record id", rec.get("id") == PROBLEM_ID)
    check("record status open", rec.get("status") == "open")
    check("record self-flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    check("record title matches", normalize_title(rec.get("title", "")) == normalize_title(EXPECTED_TITLE))
    check("record year matches", rec.get("publication_year") == EXPECTED_YEAR)

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20215",
          str(ver.get("verifier_repo")))
    check("criteria demand formal proof / zero-approximation numeric verification",
          "Formal proof" in (ver.get("criteria") or "")
          and "zero approximation" in (ver.get("criteria") or ""))
    pinning_keys = {"statement", "theorem", "conjecture", "claim", "model",
                    "dataset", "metric", "bound", "tolerance", "encoding",
                    "weighting", "proof_system", "definitions"}
    check("verification object has zero pinning keys",
          pinning_keys.isdisjoint(ver.keys()),
          f"keys={sorted(ver.keys())}")

    text = f"{rec.get('statement', '')} {ver.get('criteria', '')}"
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "definitions",
        "hypothesis", "assumption", "model", "dataset", "metric", "bound",
        "tolerance", "inequality", "encoding", "weighting", "threshold",
        "refutation", "statement", "conventions", "proof system", "claim",
    ]
    present = [t for t in pinning_terms
               if re.search(rf"\b{re.escape(t)}\b", text, re.IGNORECASE)]
    check("statement+criteria name no pinning term", present == [], f"present={present}")

    subject_terms = ["modeling", "simulation", "cyberinfrastructure", "clouds", "citizens"]
    present_subject = [t for t in subject_terms
                       if re.search(rf"\b{re.escape(t)}\b", text, re.IGNORECASE)]
    check("statement+criteria name no subject term", present_subject == [],
          f"present={present_subject}")


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; labeled synthetic, "
          "they demonstrate criteria ambiguity, not paper properties) ---")

    # Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    lenient = Fraction(1, 2)
    strict = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= lenient)
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < strict)
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)

    # Target-blindness of the literal formal-proof criterion: with no pinned
    # statement, a proof of an unrelated lemma and a proof of the intended
    # target are indistinguishable to the criterion as written.
    def literal_formal_criterion(has_proof):
        return bool(has_proof)  # criterion names no target statement

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_formal_criterion(True) is True)
    check("SYNTHETIC intended-target proof passes literal criterion identically",
          literal_formal_criterion(True) == literal_formal_criterion(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_formal_criterion(False) is False)

    # Rank flip under unstated weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    check("SYNTHETIC X ranks above Y under weighting (9,1): 41/5 > 5",
          weighted(x, w_a) == Fraction(41, 5) and weighted(x, w_a) > weighted(y, w_a))
    check("SYNTHETIC X ranks below Y under weighting (1,9): 9/5 < 5",
          weighted(x, w_b) == Fraction(9, 5) and weighted(x, w_b) < weighted(y, w_b))


def main():
    if "--offline" in sys.argv:
        print("mode: offline")
        catalog_checks()
        synthetic_fixtures()
    else:
        print("mode: live")
        live_check()
    total = len(CHECKS)
    passed = sum(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
