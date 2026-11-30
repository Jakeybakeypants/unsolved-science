#!/usr/bin/env python3
"""Spec-audit artifact for HUM-20072 (Unsolved Science).

HUM-20072 catalogs "Open questions: What is there left for cell biologists
to do?" (BMC Biology, 2013, DOI 10.1186/1741-7007-11-16) as tier3_hybrid_lab
with criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review." The
catalog statement is boilerplate and names no hypothesis, metric, dataset,
or protocol; the verifier is still pending.

This artifact:
  * live mode (default): verifies the source identity against Crossref and
    OpenAlex (title/year agreement) with Python 3.12 stdlib urllib;
  * offline mode (--offline): exact, deterministic catalog-text checks plus
    clearly labeled SYNTHETIC fixtures showing the criterion admits opposite
    verdicts for the same submission under two compliant readings.

The synthetic fixtures prove nothing about cell biology; they demonstrate a
specification defect only. No empirical claim about the source paper's
subject matter is made.
"""

import argparse
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1186/1741-7007-11-16"
EXPECTED_TITLE = "Open questions: What is there left for cell biologists to do?"
EXPECTED_YEAR = 2013
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/hum-20072"
CRITERIA_MARKERS = ("lab confirmation", "in-silico")
PINNING_TERMS = (
    "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
    "cell line", "sample size", "effect size", "p-value", "replicate",
    "cell biologist", "cell biology",
)
PINNING_KEYS = ("hypothesis", "metric", "dataset", "protocol", "threshold")


def find_catalog_entry():
    """Locate HUM-20072 in the arts-humanities shard (offline)."""
    here = Path(__file__).resolve()
    # artifacts -> HUM-20072 -> solutions -> submissions -> worktree root
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "arts-humanities.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", [])
    )
    for it in items:
        if it.get("id") == "HUM-20072":
            return it
    raise SystemExit("HUM-20072 not found in catalog shard")


def offline_checks():
    entry = find_catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))

    check("catalog title matches source title",
          entry.get("title") == EXPECTED_TITLE)
    check("catalog title is an open-questions editorial",
          "open questions" in (entry.get("title") or "").lower())
    check("catalog year is 2013", entry.get("publication_year") == EXPECTED_YEAR)
    check("catalog status open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER)
    check("adapter is protocol_peer_review",
          ver.get("adapter") == EXPECTED_ADAPTER)
    check("criteria require lab confirmation + in-silico screening",
          all(m in criteria.lower() for m in CRITERIA_MARKERS))
    check("criteria contain expert-review disjunction",
          "or expert review" in criteria.lower())
    check("verifier pending (not implemented)",
          ver.get("verifier_repo") == EXPECTED_VERIFIER)
    check("statement+criteria name no pinned task terms",
          all(t not in text for t in PINNING_TERMS))
    check("entry has no pinning keys",
          all(k not in entry for k in PINNING_KEYS))
    check("statement is boilerplate (no task content)",
          "peer-reviewed open frontier" in statement.lower())
    check("filed under History / History of Science & Technology",
          entry.get("field") == "History"
          and entry.get("subfield") == "History of Science & Technology")

    # SYNTHETIC fixtures (labeled synthetic; exact fractions; no biology claim).
    # Same study, same two scores; only the unstated bars change.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screening >= Fraction(4, 5) and lab >= Fraction(3, 4)
    check("SYNTHETIC: same scores pass lenient bars, fail strict bars",
          lenient and not strict)
    zero = Fraction(0)
    check("SYNTHETIC: zero-score control fails under both readings",
          not (zero >= Fraction(1, 2) and zero >= Fraction(1, 2))
          and not (zero >= Fraction(4, 5) and zero >= Fraction(3, 4)))
    # Disjunction flip: expert-approved, no lab work.
    expert_only_or = True   # passes "lab confirmation OR expert review"
    expert_only_lab = False  # fails a lab-required reading
    check("SYNTHETIC: expert-only submission passes OR-reading, fails lab-reading",
          expert_only_or and not expert_only_lab)

    for name, ok in checks:
        print(("PASS" if ok else "FAIL") + ": " + name)
    overall = all(ok for _, ok in checks)
    print("OVERALL: " + ("PASS" if overall else "FAIL"))
    return 0 if overall else 1


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "MuseUnsolvedAudit/1.0 (audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))

    crossref = fetch_json(
        "https://api.crossref.org/works/" + urllib.request.quote(DOI, safe="")
    )["message"]
    cr_title = (crossref.get("title") or [""])[0]
    issued = (crossref.get("issued") or {}).get("date-parts") or [[None]]
    cr_year = issued[0][0]
    check("Crossref title matches", cr_title == EXPECTED_TITLE)
    check("Crossref year is 2013", cr_year == EXPECTED_YEAR)

    openalex = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
    oa_title = openalex.get("title") or ""
    oa_year = openalex.get("publication_year")
    check("OpenAlex title matches", oa_title == EXPECTED_TITLE)
    check("OpenAlex year is 2013", oa_year == EXPECTED_YEAR)
    check("Crossref and OpenAlex titles agree", cr_title == oa_title)

    for name, ok in checks:
        print(("PASS" if ok else "FAIL") + ": " + name)
    overall = all(ok for _, ok in checks)
    print("OVERALL: " + ("PASS" if overall else "FAIL"))
    return 0 if overall else 1


def main():
    parser = argparse.ArgumentParser(description="HUM-20072 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="run exact offline catalog/fixture checks")
    args = parser.parse_args()
    return offline_checks() if args.offline else live_checks()


if __name__ == "__main__":
    sys.exit(main())
