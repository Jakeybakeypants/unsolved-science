#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20996 (Unsolved Science).

Claim: the catalog grades an overview paper ("Remarkable aspects and and
unsolved problems in quantum gravity theory", 2022, DOI 10.20935/al927) as
tier1_formal / exact_numeric_verifier demanding a Lean 4 / Coq formal proof
or zero-approximation numeric verification, but the entry names no theorem,
definition, dataset, metric, numeric target, or pass bar, and its verifier is
verifiers/pending/phys-20996. The acceptance criterion is therefore
target-blind and yields opposite verdicts under unstated readings.

Live mode (default): verifies the source identity against Crossref and
OpenAlex (HTTP 429 from either is treated as SKIP; at least one provider
must confirm). Offline mode (--offline): checks the catalog entry fields
and demonstrates the verdict flips with exact synthetic fixtures (labeled
SYNTHETIC; no quantum-gravity claim is made).

Python 3.12 standard library only. Exit code 0 iff OVERALL: PASS.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from html import unescape
from pathlib import Path

DOI = "10.20935/al927"
EXPECTED_TITLE = "Remarkable aspects and and unsolved problems in quantum gravity theory"
EXPECTED_YEAR = 2022
USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:noreply@example.org)"

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm(s):
    return " ".join(unescape(s or "").lower().split())


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                year = parts[0]
                break
        ok_title = norm(title) == norm(EXPECTED_TITLE)
        ok_year = year == EXPECTED_YEAR
        check("crossref title match", ok_title, f"got {title!r}")
        check("crossref year match", ok_year, f"got {year}")
        if ok_title and ok_year:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP  crossref (HTTP 429)")
        else:
            check("crossref reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("crossref reachable", False, repr(e))

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok_title = norm(title) == norm(EXPECTED_TITLE)
        ok_year = year == EXPECTED_YEAR
        check("openalex title match", ok_title, f"got {title!r}, work {data.get('id')}")
        check("openalex year match", ok_year, f"got {year}")
        if ok_title and ok_year:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP  openalex (HTTP 429)")
        else:
            check("openalex reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("openalex reachable", False, repr(e))

    check("at least one provider confirms identity", confirmed >= 1, f"{confirmed} confirmed")


def find_catalog_entry():
    # Walk up from this file to the repo root, then read the shard.
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == "PHYS-20996":
                    return it
    return None


def offline_checks():
    entry = find_catalog_entry()
    check("catalog entry PHYS-20996 found", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    check("title matches expected", entry.get("title") == EXPECTED_TITLE, repr(entry.get("title")))
    check("status open", entry.get("status") == "open")
    check("publication_year 2022", entry.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", repr(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-20996", repr(ver.get("verifier_repo")))
    check("criteria demand formal proof", "Formal proof" in (ver.get("criteria") or ""))
    check("statement is boilerplate", (entry.get("statement") or "").startswith("Peer-reviewed open frontier"))

    pinning_terms = ["theorem", "lemma", "definition", "dataset", "metric", "numeric target",
                     "equation", "hamiltonian", "lagrangian", "planck", "threshold", "bound"]
    text = norm((entry.get("statement") or "") + " " + (ver.get("criteria") or ""))
    present = [t for t in pinning_terms if t in text]
    check("no pinning terms in statement+criteria", present == [], f"found {present}")
    pinning_keys = [k for k in ver if k not in ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")]
    check("no pinning keys in verification object", pinning_keys == [], f"found {pinning_keys}")

    # --- SYNTHETIC fixtures (exact arithmetic; no physics claim) ---
    # Fixture 1: one fixed synthetic score, two unstated bars -> opposite verdicts.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes weak bar 1/2", score >= weak_bar)
    check("SYNTHETIC score 3/5 fails strong bar 7/10 (opposite verdict)", score < strong_bar)
    control = Fraction(4, 5)
    check("SYNTHETIC control 4/5 passes both bars", control >= weak_bar and control >= strong_bar)

    # Fixture 2: target-blindness — an unrelated-lemma proof and an
    # intended-target proof are indistinguishable under the literal criterion
    # ("a formal proof was submitted"), so both pass; no proof fails.
    def literal_criterion(proof_submitted):
        return proof_submitted is not None
    check("SYNTHETIC intended-target proof passes literal criterion", literal_criterion("proof_of_intended_target"))
    check("SYNTHETIC unrelated-lemma proof also passes (target-blind)", literal_criterion("proof_of_unrelated_lemma"))
    check("SYNTHETIC no-proof control fails literal criterion", not literal_criterion(None))

    # Fixture 3: rank flip across unstated metric weightings (exact integers).
    X, Y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    s = lambda p, w: p[0] * w[0] + p[1] * w[1]
    check("SYNTHETIC X>Y under weighting (9,1): 82>50", s(X, w1) == 82 and s(Y, w1) == 50 and s(X, w1) > s(Y, w1))
    check("SYNTHETIC X<Y under weighting (1,9): 18<50 (rank flip)", s(X, w2) == 18 and s(Y, w2) == 50 and s(X, w2) < s(Y, w2))


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    ok = all(results) and len(results) > 0
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
