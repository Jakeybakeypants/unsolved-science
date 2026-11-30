#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20007.

'Open problems in queueing theory inspired by datacenter computing'
(2021, DOI 10.1007/s11134-020-09684-6).

Live mode: verifies the source identity (title + year) via Crossref and
OpenAlex. Requires >=1 provider to confirm; HTTP 429/404 count as SKIP.

--offline mode: checks the catalog entry itself (tier, verifier, and that
statement+criteria name no pinning term) and proves opposite verdicts
under unstated bars with labeled SYNTHETIC exact-fraction fixtures.
The synthetic fixtures demonstrate the catalog criteria's
under-specification only; they make no claim about queueing theory.

Python 3.12 standard library only. Deterministic. Exit 0 on PASS.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11134-020-09684-6"
EXPECTED_TITLE = "Open problems in queueing theory inspired by datacenter computing"
EXPECTED_YEAR = 2021
PROBLEM_ID = "SOC-20007"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
SUBJECT_TERMS = ["queueing", "queue", "datacenter", "data center", "arrival", "service"]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-audit/1.0 (mailto:none)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return None, None


def norm_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def live_check():
    confirmed = skipped = failed = 0

    status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status in (429, 404) or data is None:
        print(f"[SKIP] Crossref DOI lookup (HTTP {status})")
        skipped += 1
    else:
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and EXPECTED_YEAR in years
        print(f"[{'CONFIRMED' if ok else 'FAILED'}] Crossref title={title!r} years={years}")
        if ok:
            confirmed += 1
        else:
            failed += 1

    status, data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status in (429, 404) or data is None:
        print(f"[SKIP] OpenAlex DOI lookup (HTTP {status})")
        skipped += 1
    else:
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        print(f"[{'CONFIRMED' if ok else 'FAILED'}] OpenAlex title={title!r} year={year} id={data.get('id')}")
        if ok:
            confirmed += 1
        else:
            failed += 1

    check("live: >=1 provider confirms DOI title+year", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: no provider contradicts", failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return confirmed >= 1 and failed == 0


def load_record():
    here = Path(__file__).resolve()
    # .../submissions/solutions/SOC-20007/artifacts/<this file> -> repo root is 4 levels up
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if rec is None:
        check("catalog: SOC-20007 record found", False)
        return False
    check("catalog: SOC-20007 record found", True)
    check("catalog: title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("catalog: publication_year 2021", rec.get("publication_year") == EXPECTED_YEAR)
    ver = rec.get("verification") or {}
    check("catalog: tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("catalog: adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("catalog: verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20007", str(ver.get("verifier_repo")))
    check("catalog: entry flags spec_audit needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    pinning_keys = set(ver.keys()) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("catalog: verification object has zero pinning keys", pinning_keys == set(),
          f"extra={sorted(pinning_keys)}")
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("catalog: statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("catalog: statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    return True


def synthetic_checks():
    print("SYNTHETIC fixtures below (exact fractions; labeled synthetic; "
          "they demonstrate criteria under-specification only).")

    # Opposite verdicts under unstated bars (numeric disjunct).
    score = Fraction(3, 5)
    check("synthetic: score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("synthetic: score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: literal criterion accepts any verified proof,
    # since no target statement is pinned.
    def literal_formal_verdict(has_verified_proof, proof_target):
        # The entry pins no target, so the verdict cannot depend on it.
        return bool(has_verified_proof)

    intended = literal_formal_verdict(True, "intended open problem")
    unrelated = literal_formal_verdict(True, "unrelated lemma")
    check("synthetic: unrelated-lemma proof passes literal criterion identically",
          intended == unrelated == True)
    check("synthetic: no-proof control fails literal criterion",
          literal_formal_verdict(False, "intended open problem") == False)

    # Rank flip under unstated weighting.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    check("synthetic: X outranks Y under weighting (9,1)",
          weighted(x, w_a) > weighted(y, w_a),
          f"X={weighted(x, w_a)} Y={weighted(y, w_a)}")
    check("synthetic: Y outranks X under weighting (1,9)",
          weighted(y, w_b) > weighted(x, w_b),
          f"X={weighted(x, w_b)} Y={weighted(y, w_b)}")
    return True


def main():
    offline = "--offline" in sys.argv
    ok = True
    if offline:
        ok = catalog_checks() and ok
        ok = synthetic_checks() and ok
    else:
        ok = live_check() and ok
        ok = catalog_checks() and ok
        ok = synthetic_checks() and ok
    passed = sum(1 for r in RESULTS if r)
    total = len(RESULTS)
    overall = ok and passed == total
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} ({passed}/{total} checks)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
