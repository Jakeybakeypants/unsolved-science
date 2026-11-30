#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20162 (Unsolved Science).

Checks that the catalog entry for "Engaging with Grand Challenges: An
Institutional Logics Perspective" (2020, DOI 10.1177/2631787720960487)
is graded as a tier3_hybrid_lab / protocol_peer_review benchmark whose
acceptance criteria name no hypothesis, population, intervention, metric,
dataset, protocol, or threshold, and whose verifier is still pending.

Live mode verifies bibliographic identity via Crossref and OpenAlex.
Offline mode (--offline) runs exact catalog-text checks plus labeled
SYNTHETIC fixtures showing the criterion admits opposite verdicts.

Python 3.12 standard library only. Synthetic fixtures prove nothing about
institutional logics; they only demonstrate that the stated criterion is
underdetermined.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/2631787720960487"
EXPECTED_TITLE = "Engaging with Grand Challenges: An Institutional Logics Perspective"
EXPECTED_YEAR = 2020
PROBLEM_ID = "SOC-20162"
SHARD = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "social-sciences.json"

failures = []


def check(label, ok):
    print(f"{'PASS' if ok else 'FAIL'}: {label}")
    if not ok:
        failures.append(label)
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        if check(f"Crossref title matches catalog ({title!r})", title.strip().lower() == EXPECTED_TITLE.lower()):
            confirmed += 1
        check(f"Crossref year is {EXPECTED_YEAR} ({year})", year == EXPECTED_YEAR)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: Crossref rate-limited (429)")
        else:
            check(f"Crossref fetch ({e})", False)
    except Exception as e:  # noqa: BLE001
        check(f"Crossref fetch ({e})", False)

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        if check(f"OpenAlex title matches catalog ({title!r})", title.strip().lower() == EXPECTED_TITLE.lower()):
            confirmed += 1
        check(f"OpenAlex year is {EXPECTED_YEAR} ({year})", year == EXPECTED_YEAR)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: OpenAlex rate-limited (429)")
        else:
            check(f"OpenAlex fetch ({e})", False)
    except Exception as e:  # noqa: BLE001
        check(f"OpenAlex fetch ({e})", False)

    check("at least one live provider confirms identity", confirmed >= 1)


def load_entry():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD}")


def offline_checks():
    entry = load_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = f"{statement} {criteria}".lower()

    check("catalog title matches", entry.get("title") == EXPECTED_TITLE)
    check("catalog year matches", entry.get("publication_year") == EXPECTED_YEAR)
    check("status is open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20162")
    check("criteria require lab confirmation", "lab confirmation" in criteria.lower())
    check("criteria allow expert-review alternative (disjunction)", "or expert review" in criteria.lower())
    check("statement is boilerplate (no paper-specific content)",
          "ready for anti-loophole formalization" in statement.lower())

    # No task-pinning content: use word boundaries to avoid substring traps
    # (e.g. "firm" inside "confirmation").
    pinning_terms = [
        "hypothesis", "population", "intervention", "metric", "dataset",
        "protocol", "threshold", "assay", "sample size", "effect size",
        "p-value", "institutional logics", "grand challenge",
    ]
    present = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(f"no pinning terms in statement+criteria (found: {present})", not present)

    pinning_keys = {"hypothesis", "population", "intervention", "metric",
                    "dataset", "protocol", "threshold", "assay"}
    check("verification object has no pinning keys", not (pinning_keys & set(ver.keys())))

    # --- Labeled SYNTHETIC fixtures (exact arithmetic) ---
    # The criterion states two stages but no pass bars. Same synthetic
    # submission, opposite verdicts under two compliant readings.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    passes_lenient = screening > lenient[0] and lab > lenient[1]
    passes_strict = screening > strict[0] and lab > strict[1]
    check("SYNTHETIC fixture: same submission passes lenient bars, fails strict bars",
          passes_lenient and not passes_strict)

    zero = Fraction(0)
    check("SYNTHETIC control: zero scores fail both readings",
          not (zero > lenient[0] and zero > lenient[1]))

    # Disjunction: an expert-approved, no-lab submission passes the
    # "or expert review" reading and fails a lab-required reading.
    expert_approved, lab_done = True, False
    or_reading = expert_approved or lab_done
    lab_required_reading = lab_done
    check("SYNTHETIC disjunction: expert-only submission passes OR-reading, fails lab-required reading",
          or_reading and not lab_required_reading)


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
