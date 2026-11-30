#!/usr/bin/env python3
"""Spec audit artifact for HUM-20030 (Unsolved Science).

Demonstrates that the catalog entry grades a 2015 review paper
("Unsolved problems in biology—The state of current thinking",
DOI 10.1016/j.pbiomolbio.2015.02.001) as a tier3_hybrid_lab
lab-confirmation benchmark while naming no hypothesis, metric,
dataset, or protocol, with the verifier still pending. The
acceptance criterion therefore admits opposite verdicts for the
same submission under two compliant readings.

Live mode (default): bibliographic identity check against
Crossref and OpenAlex. Offline mode (--offline): exact catalog
checks plus labeled SYNTHETIC fixtures. The synthetic fixtures
prove no biology claim; they only show the criterion is
underdetermined. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.pbiomolbio.2015.02.001"
EXPECTED_TITLE = "Unsolved problems in biology—The state of current thinking"
EXPECTED_YEAR = 2015
PROBLEM_ID = "HUM-20030"

FAILURES = []


def check(label, ok):
    print(("PASS" if ok else "FAIL"), "-", label)
    if not ok:
        FAILURES.append(label)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Muse/1.0 (mailto:jakemba7@gmail.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = msg.get("title") or []
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = bool(titles) and titles[0].strip() == EXPECTED_TITLE and year == EXPECTED_YEAR
        check(f"Crossref title/year ({titles[0] if titles else None!r}, {year})", ok)
        confirmed += bool(ok)
    except Exception as exc:  # 429 / network: SKIP, OpenAlex may confirm
        print("SKIP - Crossref:", exc)
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        ok = (work.get("title") or "").strip() == EXPECTED_TITLE and work.get("publication_year") == EXPECTED_YEAR
        check(f"OpenAlex title/year ({work.get('title')!r}, {work.get('publication_year')}, type={work.get('type')})", ok)
        confirmed += bool(ok)
    except Exception as exc:
        print("SKIP - OpenAlex:", exc)
    check("at least one provider confirms identity", confirmed >= 1)


def offline_check():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/arts-humanities.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry HUM-20030 exists", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("title matches source paper", entry.get("title") == EXPECTED_TITLE)
    check("status open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("criteria require lab confirmation", "lab confirmation" in criteria)
    check("criteria contain expert-review disjunction", "or expert review" in criteria)
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/hum-20030")
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement)
    check("filed under History of Science", entry.get("field") == "History")

    text = (statement + " " + criteria).lower()
    pinning = [
        "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
        "population", "sample size", "effect size", "p-value", "organism",
        "species", "cell line", "replicate",
    ]
    present = [t for t in pinning if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(f"no task-pinning terms in statement+criteria (found: {present})", not present)
    pinning_keys = {"hypothesis", "metric", "dataset", "protocol", "threshold", "baseline", "seed"}
    check("no pinning keys in verification object", not (pinning_keys & set(ver)))

    # SYNTHETIC fixture 1 (labeled synthetic; exact fractions): the same
    # two-stage submission passes lenient bars and fails strict bars.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening > Fraction(1, 2) and lab > Fraction(1, 2)
    strict = screening > Fraction(4, 5) and lab > Fraction(3, 4)
    check("SYNTHETIC: same scores pass lenient bars, fail strict bars", lenient and not strict)
    zero = Fraction(0)
    check("SYNTHETIC: zero control fails both bar sets",
          not (zero > Fraction(1, 2)) and not (zero > Fraction(4, 5)))

    # SYNTHETIC fixture 2: an expert-approved submission with no lab work
    # passes the "or expert review" reading and fails a lab-required reading.
    expert_only = {"expert_approved": True, "lab_done": False}
    passes_or_reading = expert_only["expert_approved"] or expert_only["lab_done"]
    passes_lab_reading = expert_only["lab_done"]
    check("SYNTHETIC: expert-only passes OR-reading, fails lab-required reading",
          passes_or_reading and not passes_lab_reading)


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    print("OVERALL:", "PASS" if not FAILURES else "FAIL")
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    sys.exit(main())
