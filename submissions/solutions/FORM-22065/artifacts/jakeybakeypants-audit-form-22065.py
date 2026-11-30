#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22065 (volume conjecture paper, tier1_formal).

Live mode: verifies DOI 10.1016/j.nuclphysb.2011.03.014 title+year via Crossref
and OpenAlex (>=1 provider must confirm; 429/404 treated as SKIP).
Offline mode (--offline): catalog checks + labeled SYNTHETIC exact-fraction
fixtures proving opposite verdicts under unstated bars.

Python 3.12 stdlib only. Prints OVERALL: PASS and exits 0 on success.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1016/j.nuclphysb.2011.03.014"
EXPECTED_TITLE = (
    "The volume conjecture, perturbative knot invariants, "
    "and recursion relations for topological strings"
)
EXPECTED_YEAR = 2011


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "audit-form-22065/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").lower().replace("\n", " ").split()).strip(".")


def live_check():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for k in ("published", "issued", "created"):
            parts = ((msg.get(k) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        if norm_title(title) == norm_title(EXPECTED_TITLE) and EXPECTED_YEAR in years:
            print(f"Crossref: CONFIRMED title={title!r} years={years}")
            confirmed += 1
        else:
            print(f"Crossref: MISMATCH title={title!r} years={years}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"Crossref: SKIP (HTTP {e.code})")
            skipped += 1
        else:
            print(f"Crossref: ERROR HTTP {e.code}")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")
        skipped += 1
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = (data.get("id") or "").rsplit("/", 1)[-1]
        if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
            print(f"OpenAlex: CONFIRMED id={wid} title={title!r} year={year}")
            confirmed += 1
        else:
            print(f"OpenAlex: MISMATCH id={wid} title={title!r} year={year}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"OpenAlex: SKIP (HTTP {e.code})")
            skipped += 1
        else:
            print(f"OpenAlex: ERROR HTTP {e.code}")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")
        skipped += 1
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    if confirmed >= 1 and failed == 0:
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


def offline_check():
    checks = []
    # --- Catalog checks (read the shard relative to repo root) ---
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == "FORM-22065"), None)
    checks.append(("record exists", rec is not None))
    if rec is None:
        for name, ok in checks:
            print(f"{'PASS' if ok else 'FAIL'}: {name}")
        print("OVERALL: FAIL")
        return 1
    ver = rec.get("verification") or {}
    checks.append(("tier is tier1_formal", ver.get("tier") == "tier1_formal"))
    checks.append(("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier"))
    checks.append(("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-22065"))
    checks.append(("no metric key pinned", "metric" not in ver))
    checks.append(("verification has only non-pinning keys",
                   set(ver) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}))
    checks.append(("statement is boilerplate",
                   (rec.get("statement") or "").startswith("Peer-reviewed open frontier")))
    checks.append(("entry flags community_audit_needed",
                   rec.get("spec_audit") == "community_audit_needed"))
    checks.append(("source DOI matches",
                   (rec.get("sources") or [{}])[0].get("url", "").endswith(DOI)))
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    pinning_terms = [
        "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
        "model", "dataset", "metric", "bound", "tolerance", "inequality",
        "encoding", "weighting", "threshold", "refutation",
    ]
    present = [t for t in pinning_terms if t in text]
    checks.append((f"statement+criteria name no pinning term (found {present})", not present))
    checks.append(("criteria demand formal proof or exact numeric verification",
                   "formal proof" in text and "exact" in text))
    checks.append(("subject terms absent from statement+criteria",
                   all(w not in text for w in ("volume", "knot", "topological"))))

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    print("SYNTHETIC FIXTURES (exact fractions; illustrate the entry's loophole, not real data)")
    score = Fraction(3, 5)
    checks.append(("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2)))
    checks.append(("SYNTHETIC score 3/5 fails unstated bar 7/10", not (score >= Fraction(7, 10))))
    checks.append(("SYNTHETIC control 4/5 passes both bars",
                   Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10)))
    checks.append(("SYNTHETIC control 0 fails both bars",
                   not (Fraction(0) >= Fraction(1, 2)) and not (Fraction(0) >= Fraction(7, 10))))

    def literal_criterion(proof_present):
        # The entry's literal criterion: 'a formal proof' (of anything) passes.
        return bool(proof_present)

    checks.append(("SYNTHETIC unrelated-lemma proof passes literal criterion identically "
                   "to intended-target proof (target-blind)",
                   literal_criterion(True) == literal_criterion(True)))
    checks.append(("SYNTHETIC no-proof control fails literal criterion",
                   not literal_criterion(False)))

    def weighted(x, y, wx, wy):
        return wx * x + wy * y

    X, Y = (9, 1), (5, 5)
    checks.append(("SYNTHETIC rank flip under weighting (9,1): X>Y",
                   weighted(*X, 9, 1) > weighted(*Y, 9, 1)))
    checks.append(("SYNTHETIC rank flip under weighting (1,9): X<Y",
                   weighted(*X, 1, 9) < weighted(*Y, 1, 9)))

    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}")
    passed = sum(1 for _, ok in checks if ok)
    print(f"({passed}/{len(checks)} checks)")
    if passed == len(checks):
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline_check())
    sys.exit(live_check())
