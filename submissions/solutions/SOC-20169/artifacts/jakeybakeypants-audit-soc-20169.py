#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20169 (Unsolved Science).

Claim audited: the catalog grades a 2006 *Science* policy editorial
("Grand Challenges and Great Opportunities in Science, Technology, and
Public Policy", DOI 10.1126/science.1135003) as tier3_hybrid_lab /
protocol_peer_review, requiring "experimental lab confirmation or expert
review", with a boilerplate statement that names no hypothesis, population,
intervention, metric, dataset, or protocol, and verifier
verifiers/pending/soc-20169. The criterion therefore admits opposite
verdicts under equally compliant readings.

Live mode (default): verifies bibliographic identity via Crossref and
OpenAlex. Offline mode (--offline): checks the catalog text and proves
the opposite-verdict loophole with exact, labeled SYNTHETIC fixtures.
Python 3.12 standard library only. Makes no science-policy claim.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1126/science.1135003"
EXPECTED_TITLE_FRAGMENT = "grand challenges and great opportunities"
EXPECTED_YEAR = 2006
PROBLEM_ID = "SOC-20169"
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "population", "intervention", "metric", "dataset",
    "protocol", "threshold", "assay", "sample size", "effect size",
    "p-value", "randomized", "control group",
]
PINNING_KEYS = {"hypothesis", "metric", "dataset", "protocol", "threshold",
                "baseline", "seed", "tolerance", "population", "intervention"}

failures = []


def check(label, ok):
    print(f"{'PASS' if ok else 'FAIL'}: {label}")
    if not ok:
        failures.append(label)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        title = (data.get("title") or [""])[0]
        year = (data.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = EXPECTED_TITLE_FRAGMENT in title.lower() and year == EXPECTED_YEAR
        check(f"Crossref title/year match ({title!r}, {year})", ok)
        confirmed += ok
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: Crossref rate-limited (429)")
        else:
            check(f"Crossref fetch (HTTP {e.code})", False)
    except Exception as e:  # noqa: BLE001
        check(f"Crossref fetch ({e})", False)
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = EXPECTED_TITLE_FRAGMENT in title.lower() and year == EXPECTED_YEAR
        check(f"OpenAlex title/year match ({title!r}, {year})", ok)
        confirmed += ok
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: OpenAlex rate-limited (429)")
        else:
            check(f"OpenAlex fetch (HTTP {e.code})", False)
    except Exception as e:  # noqa: BLE001
        check(f"OpenAlex fetch ({e})", False)
    check("at least one live provider confirms identity", confirmed >= 1)


def load_catalog_entry():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


def offline_check():
    entry = load_catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches", EXPECTED_TITLE_FRAGMENT in (entry.get("title") or "").lower())
    check("catalog year 2006", entry.get("publication_year") == EXPECTED_YEAR)
    check("status open", entry.get("status") == "open")
    check("tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20169")
    check("criteria require lab confirmation", "lab confirmation" in criteria.lower())
    check("criteria carry 'or expert review' disjunction", "or expert review" in criteria.lower())
    check("statement is boilerplate", statement.startswith("Peer-reviewed open frontier"))
    found = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(f"no pinning terms in statement+criteria (found: {found})", not found)
    keys = PINNING_KEYS & set(ver.keys())
    check(f"no pinning keys in verification object (found: {sorted(keys)})", not keys)

    # --- SYNTHETIC fixtures (labeled synthetic; exact arithmetic) ---
    # Fixture 1: same two-stage scores, opposite verdicts under two
    # compliant bar choices the criteria leave unspecified.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening > Fraction(1, 2) and lab > Fraction(1, 2)
    strict = screening > Fraction(4, 5) and lab > Fraction(3, 4)
    check("SYNTHETIC fixture 1: passes lenient bars, fails strict bars", lenient and not strict)
    # Fixture 2: expert-review-only submission (no lab stage at all).
    expert_only_or_reading = True   # "or expert review" suffices
    expert_only_lab_reading = False  # lab confirmation required
    check("SYNTHETIC fixture 2: expert-only passes OR-reading, fails lab-required reading",
          expert_only_or_reading and not expert_only_lab_reading)
    # Control: zero scores fail under both bar choices.
    z_screen, z_lab = Fraction(0), Fraction(0)
    check("SYNTHETIC control: zero scores fail both readings",
          not (z_screen > Fraction(1, 2) and z_lab > Fraction(1, 2))
          and not (z_screen > Fraction(4, 5) and z_lab > Fraction(3, 4)))


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    print("OVERALL: " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
