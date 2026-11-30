#!/usr/bin/env python3.12
"""Spec audit artifact for HUM-20074.

Problem: HUM-20074 -- "Open questions - in brief: Beyond -omics, missing motor
proteins, and getting from molecules to organisms" (BMC Biology, 2013,
DOI 10.1186/1741-7007-11-8).

Audit angle (verified against the catalog entry, not assumed): the catalog
grades this open-questions editorial as tier3_hybrid_lab /
protocol_peer_review, requiring "reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", while the
statement is boilerplate that names no hypothesis, metric, dataset, protocol,
threshold, or assay, and the verifier is verifiers/pending/hum-20074 (not
implemented). The acceptance criterion therefore admits opposite verdicts
for the same submission, demonstrated below with exact synthetic fixtures.

Modes:
  live (default): bibliographic identity check against Crossref + OpenAlex.
  --offline:      exact catalog-text checks + labeled SYNTHETIC fixtures.

Python 3.12 standard library only. Deterministic in --offline mode.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1186/1741-7007-11-8"
EXPECTED_TITLE = (
    "Open questions - in brief: Beyond -omics, missing motor proteins, "
    "and getting from molecules to organisms"
)
EXPECTED_YEAR = 2013
PROBLEM_ID = "HUM-20074"
SHARD_REL = Path("web/data/shards/arts-humanities.json")

RESULTS: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse/1.0 (mailto:noreply@muse.local)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks() -> None:
    confirmed = 0
    # Crossref
    try:
        cr = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe=""))
        msg = cr["message"]
        title = (msg.get("title") or [""])[0]
        year = msg.get("issued", {}).get("date-parts", [[None]])[0][0]
        check("crossref title matches catalog title", title == EXPECTED_TITLE)
        check("crossref year == 2013", year == EXPECTED_YEAR)
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] crossref HTTP {e.code} (rate limit or transient)")
    except Exception as e:  # noqa: BLE001
        print(f"[SKIP] crossref error: {e}")
    # OpenAlex
    try:
        oa = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
        title = oa.get("title") or oa.get("display_name") or ""
        year = oa.get("publication_year")
        check("openalex title matches catalog title", title == EXPECTED_TITLE)
        check("openalex year == 2013", year == EXPECTED_YEAR)
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] openalex HTTP {e.code} (rate limit or transient)")
    except Exception as e:  # noqa: BLE001
        print(f"[SKIP] openalex error: {e}")
    check("at least one live provider confirms identity", confirmed >= 1)


def find_shard() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / SHARD_REL
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"catalog shard not found above {here}")


def load_entry() -> dict:
    data = json.loads(find_shard().read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise KeyError(f"{PROBLEM_ID} not in shard")


def offline_checks() -> None:
    e = load_entry()
    ver = e.get("verification") or {}
    statement = e.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches source title", e.get("title") == EXPECTED_TITLE)
    check("catalog title carries 'Open questions' editorial marker", "open questions" in (e.get("title") or "").lower())
    check("catalog status is open", e.get("status") == "open")
    check("catalog publication_year == 2013", e.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("criteria require experimental lab confirmation", "experimental lab confirmation" in criteria.lower())
    check("criteria require in-silico screening stage", "in-silico" in criteria.lower())
    check("criteria contain 'or expert review' disjunction", "or expert review" in criteria.lower())
    check("verifier is pending (not implemented)", ver.get("verifier_repo") == "verifiers/pending/hum-20074")
    check("statement is boilerplate (open frontier template)", "peer-reviewed open frontier" in statement.lower())
    check("filed under History of Science & Technology", e.get("subfield") == "History of Science & Technology")

    pinned_terms = [
        "hypothesis", "metric", "dataset", "protocol", "threshold",
        "assay", "effect size", "sample size", "p-value", "organism",
        "species", "motor protein", "omics", "population",
    ]
    absent = [t for t in pinned_terms if t not in text]
    check("no pinned-task terms in statement+criteria", len(absent) == len(pinned_terms))
    if len(absent) != len(pinned_terms):
        print("  present terms:", [t for t in pinned_terms if t in text])

    pinning_keys = ["hypothesis", "metric", "dataset", "protocol", "threshold", "assay"]
    check("no pinning keys on verification block", all(k not in ver for k in pinning_keys))

    # ---- SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic) ----
    # Fixture 1: same two-stage submission, opposite verdicts under two
    # compliant readings of the unstated bars.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    def two_stage(scr: Fraction, lab_score: Fraction, bars) -> bool:
        return scr >= bars[0] and lab_score >= bars[1]

    check("SYNTHETIC fixture1 passes lenient bars (1/2, 1/2)", two_stage(screening, lab, lenient))
    check("SYNTHETIC fixture1 fails strict bars (4/5, 3/4)", not two_stage(screening, lab, strict))
    check(
        "SYNTHETIC fixture1 zero control fails both readings",
        not two_stage(Fraction(0), Fraction(0), lenient) and not two_stage(Fraction(0), Fraction(0), strict),
    )

    # Fixture 2: the "or expert review" disjunction -- an expert-approved
    # submission with no lab work passes the OR-reading, fails the
    # lab-required reading. The criterion does not say which reading governs.
    expert_approved = True
    lab_done = False
    or_reading = expert_approved or lab_done
    lab_required_reading = expert_approved and lab_done
    check("SYNTHETIC fixture2 expert-only passes OR-reading", or_reading)
    check("SYNTHETIC fixture2 expert-only fails lab-required reading", not lab_required_reading)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true", help="run exact offline catalog checks + synthetic fixtures")
    args = ap.parse_args()
    if args.offline:
        offline_checks()
    else:
        live_checks()
    ok = all(passed for _, passed in RESULTS)
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
