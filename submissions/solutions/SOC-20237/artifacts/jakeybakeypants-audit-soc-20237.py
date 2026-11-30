#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20237.

Problem: SOC-20237 - "Grand challenges for the Indian construction industry"
(2014, DOI 10.1108/bepam-10-2013-0055).

Audit angle (verified from the catalog record itself): the entry is graded
tier1_formal / exact_numeric_verifier with criteria "Formal proof
(Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR.", but the entry pins no
statement, definitions/conventions, proof system/encoding, or numeric
target, and the verifier is verifiers/pending/soc-20237. The literal
criteria are therefore target-blind and give opposite verdicts under
unstated bars. This audit is about the catalog entry, not the source
paper's content.

Live mode (default): verify the source paper identity (title + year)
via Crossref and OpenAlex. At least one provider must confirm; HTTP
429/404 are treated as SKIP.

Offline mode (--offline): catalog checks plus labeled SYNTHETIC
exact-fraction fixtures proving opposite verdicts under unstated bars
(score 3/5 passes bar 1/2, fails bar 7/10; controls; target-blind
unrelated-lemma proof; rank flip). The fixtures are synthetic models
of the criteria text, not measurements of the paper.

Prints OVERALL: PASS and exits 0 on success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1108/bepam-10-2013-0055"
EXPECTED_TITLE = "Grand challenges for the Indian construction industry"
EXPECTED_YEAR = 2014
PROBLEM_ID = "SOC-20237"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
SUBJECT_TERMS = ["construction", "indian", "india", "industry", "challenge"]

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, ok))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" - {detail}" if detail else ""))
    return ok


def fetch_json(url):
    """Return (status, payload). status: 'ok', 'skip' (429/404), 'error'."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            return "skip", None
        return "error", None
    except Exception:
        return "error", None


def norm_title(t):
    return " ".join((t or "").lower().replace("\u2013", "-").split())


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    status, payload = fetch_json(url)
    if status != "ok":
        return status, f"Crossref fetch -> {status}"
    msg = payload.get("message", {})
    titles = msg.get("title") or []
    title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])
        if parts and parts[0] and parts[0][0]:
            years.append(parts[0][0])
    year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    detail = f"titles={titles} years={years}"
    if EXPECTED_YEAR not in years and year_ok:
        detail += " (print-vs-online off-by-one tolerated)"
    if title_ok and year_ok:
        return "confirm", detail
    return "fail", detail


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    status, payload = fetch_json(url)
    if status != "ok":
        return status, f"OpenAlex fetch -> {status}"
    title = payload.get("display_name") or payload.get("title") or ""
    year = payload.get("publication_year")
    work_id = payload.get("id", "")
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
    detail = f"id={work_id} title={title!r} year={year}"
    if title_ok and year_ok:
        return "confirm", detail
    return "fail", detail


def live_checks():
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        outcome, detail = fn()
        if outcome == "confirm":
            confirmed += 1
            record(f"live {name} confirms DOI {DOI} title+year", True, detail)
        elif outcome == "skip":
            skipped += 1
            print(f"[SKIP] live {name} - {detail}")
        else:
            failed += 1
            record(f"live {name} confirms DOI {DOI} title+year", False, detail)
    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    record("live: at least one provider confirms", confirmed >= 1)
    record("live: no provider contradicts", failed == 0)


def catalog_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web/data/shards/social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_checks():
    rec = catalog_record()
    record("catalog: record exists", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    record("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    record("catalog: adapter is exact_numeric_verifier",
           ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    record("catalog: criteria demand formal proof / zero approximation",
           "Formal proof" in criteria and "zero approximation" in criteria, criteria)
    record("catalog: verifier is pending",
           str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
           str(ver.get("verifier_repo")))
    record("catalog: statement is boilerplate",
           statement.startswith("Peer-reviewed open frontier"), statement[:80])
    pinning_keys = {"metric", "statement", "encoding", "bound", "tolerance",
                    "dataset", "threshold", "weighting", "proof_system"}
    record("catalog: verification object has zero pinning keys",
           not (set(ver.keys()) & pinning_keys), f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    record("catalog: statement+criteria name no pinning term", present == [],
           f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in criteria.lower()]
    record("catalog: criteria name no subject term", subj == [], f"present={subj}")
    record("catalog: entry flags community_audit_needed",
           rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    src_url = ((rec.get("sources") or [{}])[0]).get("url", "")
    record("catalog: source DOI matches", src_url == f"https://doi.org/{DOI}", src_url)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    print("--- SYNTHETIC fixtures (models of the criteria text, not paper measurements) ---")
    bar_low, bar_high = Fraction(1, 2), Fraction(7, 10)
    score = Fraction(3, 5)
    record("SYNTHETIC: score 3/5 passes unstated bar 1/2", score >= bar_low,
           f"{score} >= {bar_low}")
    record("SYNTHETIC: score 3/5 fails unstated bar 7/10 (opposite verdict)",
           score < bar_high, f"{score} < {bar_high}")
    record("SYNTHETIC control: 4/5 passes both bars",
           Fraction(4, 5) >= bar_low and Fraction(4, 5) >= bar_high)
    record("SYNTHETIC control: 0 fails both bars",
           Fraction(0) < bar_low and Fraction(0) < bar_high)

    # Target-blind: the literal criterion checks only "a formal proof
    # exists", never what it proves, because no target statement is pinned.
    def literal_criterion(proof):
        return bool(proof.get("formal_proof_exists"))

    intended = {"formal_proof_exists": True, "proves": "intended target statement"}
    unrelated = {"formal_proof_exists": True, "proves": "unrelated lemma"}
    none = {"formal_proof_exists": False, "proves": None}
    record("SYNTHETIC: intended-target proof passes literal criterion",
           literal_criterion(intended))
    record("SYNTHETIC: unrelated-lemma proof passes identically (target-blind)",
           literal_criterion(unrelated) == literal_criterion(intended))
    record("SYNTHETIC control: no proof fails literal criterion",
           not literal_criterion(none))

    # Rank flip under unstated weighting of the two disjuncts.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(v, w):
        return w[0] * v[0] + w[1] * v[1]

    record("SYNTHETIC: X beats Y under weighting (9,1)",
           weighted(x, (9, 1)) > weighted(y, (9, 1)),
           f"{weighted(x, (9, 1))} > {weighted(y, (9, 1))}")
    record("SYNTHETIC: X loses to Y under weighting (1,9) (rank flip)",
           weighted(x, (1, 9)) < weighted(y, (1, 9)),
           f"{weighted(x, (1, 9))} < {weighted(y, (1, 9))}")


def main():
    offline = "--offline" in sys.argv
    print(f"SOC-20237 spec audit artifact (mode={'offline' if offline else 'live'})")
    if offline:
        offline_checks()
    else:
        live_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
