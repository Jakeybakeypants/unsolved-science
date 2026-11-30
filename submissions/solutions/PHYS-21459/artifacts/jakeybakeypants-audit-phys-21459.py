#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21459 ("Quantum focusing conjecture", 2016).

Live mode (default): verifies the catalog entry's source identity by querying
Crossref and OpenAlex for DOI 10.1103/physrevd.93.064044 and checking title
and publication year. At least one provider must confirm; HTTP 429/404 are
treated as SKIP for that provider.

Offline mode (--offline): checks the catalog record itself (tier, adapter,
pending verifier, boilerplate statement, absence of pinning terms) and then
runs labeled SYNTHETIC exact-fraction fixtures demonstrating that the stated
acceptance criteria admit opposite verdicts under unstated bars/weightings
and are target-blind. The fixtures make no claim about the quantum focusing
conjecture itself.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1103/physrevd.93.064044"
EXPECTED_TITLE = "quantum focusing conjecture"
EXPECTED_YEAR = 2016
PROBLEM_ID = "PHYS-21459"
SHARD_REL = Path("web/data/shards/physical-sciences.json")

# Terms that would pin a formalizable target. Generic words that appear in the
# boilerplate criteria itself (e.g. "proof", "verification") are excluded.
PINNING_TERMS = [
    "quantum", "focusing", "conjecture", "theorem", "lemma", "definition",
    "entropy", "expansion", "bound", "inequality", "tolerance", "dataset",
    "metric", "encoding", "assumption", "hypothesis", "refutation",
]

PASS = True


def report(ok, label):
    global PASS
    status = "PASS" if ok else "FAIL"
    if not ok:
        PASS = False
    print(f"[{status}] {label}")


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 "
                          "(https://unsolvedscience.org)"
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0

    # --- Crossref ---
    try:
        data = fetch_json(
            "https://api.crossref.org/works/" + DOI.replace("/", "%2F")
        )
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title = titles[0].strip().lower()
        year = None
        for key in ("published", "published-print", "published-online",
                    "issued"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok = (EXPECTED_TITLE in title) and (year == EXPECTED_YEAR)
        report(ok, f"Crossref title match ({title!r}) and year {year}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] Crossref returned HTTP {e.code}")
        else:
            report(False, f"Crossref HTTP error {e.code}")
    except Exception as e:  # network failure etc.
        print(f"[SKIP] Crossref unreachable: {e}")

    # --- OpenAlex ---
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = (data.get("title") or "").strip().lower()
        year = data.get("publication_year")
        ok = (EXPECTED_TITLE in title) and (year == EXPECTED_YEAR)
        report(ok, f"OpenAlex title match ({title!r}) and year {year}")
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] OpenAlex returned HTTP {e.code}")
        else:
            report(False, f"OpenAlex HTTP error {e.code}")
    except Exception as e:
        print(f"[SKIP] OpenAlex unreachable: {e}")

    report(confirmed >= 1, "at least one provider confirmed title+year")


def find_shard():
    here = Path(__file__).resolve()
    for parent in [Path.cwd()] + list(here.parents):
        cand = parent / SHARD_REL
        if cand.exists():
            return cand
    return None


def offline_check():
    shard = find_shard()
    if shard is None:
        report(False, f"catalog shard {SHARD_REL} not found")
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        report(False, f"{PROBLEM_ID} record present in shard")
        return
    report(True, f"{PROBLEM_ID} record present in shard")

    ver = rec.get("verification") or {}
    report(ver.get("tier") == "tier1_formal",
           f"tier is tier1_formal (got {ver.get('tier')!r})")
    report(ver.get("adapter") == "exact_numeric_verifier",
           f"adapter is exact_numeric_verifier (got {ver.get('adapter')!r})")
    report(str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
           f"verifier is pending (got {ver.get('verifier_repo')!r})")

    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    report("Peer-reviewed open frontier" in statement,
           "statement is boilerplate ('Peer-reviewed open frontier')")
    report("Formal proof (Lean 4 / Coq)" in criteria,
           "criteria demand a formal proof")
    haystack = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in haystack]
    report(not found,
           f"statement+criteria name no pinning terms (found: {found})")
    pinning_keys = [k for k in ver
                    if k not in ("tier", "adapter", "verifier_repo",
                                 "criteria", "compute_runs_on")]
    report(not pinning_keys,
           f"verification object has zero pinning keys (found: {pinning_keys})")

    # --- SYNTHETIC fixtures (exact fractions; labeled synthetic) ---
    print("SYNTHETIC fixtures below: exact-fraction demonstrations that the "
          "stated criteria admit opposite verdicts; no claim about the "
          "quantum focusing conjecture itself.")

    # (1) Same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    report(score >= lenient and score < strict,
           "SYNTHETIC score 3/5 passes bar 1/2 but fails bar 7/10 "
           "(opposite verdicts)")
    report(Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict,
           "SYNTHETIC control 4/5 passes both bars")
    report(Fraction(0) < lenient and Fraction(0) < strict,
           "SYNTHETIC control 0 fails both bars")

    # (2) Target-blindness: the literal criterion ("a formal proof was
    # submitted") cannot distinguish a proof of the intended target from a
    # proof of an unrelated lemma, because no target is named.
    def literal_criterion(has_formal_proof, target_matches):
        # The catalog criteria name no target statement, so target_matches
        # is unknowable to any verifier built from the entry alone.
        return has_formal_proof

    report(literal_criterion(True, True) is True,
           "SYNTHETIC intended-target proof passes literal criterion")
    report(literal_criterion(True, False) is True,
           "SYNTHETIC unrelated-lemma proof passes literal criterion "
           "(target-blind)")
    report(literal_criterion(False, True) is False,
           "SYNTHETIC no-proof control fails literal criterion")

    # (3) Rank flip under two unstated weightings.
    x, y = (9, 1), (5, 5)

    def weighted(pair, w):
        return w[0] * pair[0] + w[1] * pair[1]

    w_a, w_b = (9, 1), (1, 9)
    report(weighted(x, w_a) == 82 and weighted(y, w_a) == 50
           and weighted(x, w_a) > weighted(y, w_a),
           "SYNTHETIC weighting (9,1): X=82 > Y=50")
    report(weighted(x, w_b) == 18 and weighted(y, w_b) == 50
           and weighted(x, w_b) < weighted(y, w_b),
           "SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)")


def main():
    if "--offline" in sys.argv[1:]:
        offline_check()
    else:
        live_check()
    print("OVERALL: PASS" if PASS else "OVERALL: FAIL")
    return 0 if PASS else 1


if __name__ == "__main__":
    sys.exit(main())
