#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20170 (Unsolved Science).

SOC-20170 catalogs "Confronting Power Asymmetries in Partnerships to Address
Grand Challenges" (Organization Theory, 2022; DOI 10.1177/26317877221098765),
a conceptual/theoretical paper, as tier3_hybrid_lab: "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review." The catalog statement is boilerplate and the
verification object pins no hypothesis, metric, dataset, protocol, threshold,
or pass bar; the verifier is still pending (verifiers/pending/soc-20170).

This artifact demonstrates the concrete criteria failure:
  * Live mode verifies the paper's identity against Crossref and OpenAlex.
  * Offline mode re-checks the catalog entry itself and proves, with exact
    rational arithmetic on SYNTHETIC fixtures (labeled as such; they are not
    measurements of any real submission), that one and the same submission
    receives opposite verdicts under different unstated pass bars, under the
    two readings of the criteria's "lab confirmation or expert review"
    disjunction, and under different unstated stage weightings.

No claim about partnerships or grand-challenge research is made here. The
fixtures only show that the acceptance criteria, as written, do not determine
a unique verdict.

Usage:
    python3.12 jakeybakeypants-audit-soc-20170.py            # live + offline
    python3.12 jakeybakeypants-audit-soc-20170.py --offline  # offline only

Exit code 0 iff every executed check passes. Providers that are unreachable
or rate-limited are reported as SKIP; at least one provider must confirm the
source identity in live mode, and no reachable provider may contradict it.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20170"
DOI = "10.1177/26317877221098765"
EXPECTED_TITLE = (
    "Confronting Power Asymmetries in Partnerships to Address Grand Challenges"
)
EXPECTED_YEAR = 2022
SHARD_REL = Path("web/data/shards/social-sciences.json")
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20170"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
# Keys that would pin down how a submission is graded. The catalog entry must
# not silently gain one without this audit being revisited.
PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "protocol", "threshold", "pass_bar",
    "baseline", "tolerance", "assay", "sample_size", "effect_size",
}
# Terms that would pin the graded claim in prose. None may appear in the
# entry's statement + criteria.
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar",
    "assay", "sample size", "effect size", "protocol",
]

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    if not ok:
        FAILURES.append(name)
    return ok


def normalize_title(text):
    text = (text or "").casefold()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


# --------------------------------------------------------------------------
# Catalog checks (offline; read the checked-out shard)
# --------------------------------------------------------------------------

def find_repo_root():
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / SHARD_REL).is_file():
            return parent
    return None


def load_entry():
    root = find_repo_root()
    if root is None:
        check("catalog shard located", False, f"{SHARD_REL} not found above artifact")
        return None
    data = json.loads((root / SHARD_REL).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    check("catalog entry present", False, f"{PROBLEM_ID} not in shard")
    return None


def catalog_checks():
    entry = load_entry()
    if entry is None:
        return
    check("catalog id", entry.get("id") == PROBLEM_ID, str(entry.get("id")))
    check("catalog title", normalize_title(entry.get("title")) == normalize_title(EXPECTED_TITLE),
          str(entry.get("title")))
    check("catalog year", entry.get("publication_year") == EXPECTED_YEAR,
          str(entry.get("publication_year")))
    check("catalog status open", entry.get("status") == "open", str(entry.get("status")))

    statement = entry.get("statement") or ""
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"),
          statement[:60] + "...")

    ver = entry.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER, str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == EXPECTED_ADAPTER,
          str(ver.get("adapter")))
    check("verifier still pending", ver.get("verifier_repo") == EXPECTED_VERIFIER,
          str(ver.get("verifier_repo")))
    check("criteria text", ver.get("criteria") == EXPECTED_CRITERIA, str(ver.get("criteria")))
    check("no pinning keys in verification object",
          not (set(ver) & PINNING_KEYS),
          f"keys={sorted(ver)}")

    prose = f"{statement} {ver.get('criteria', '')}".casefold()
    found = [t for t in PINNING_TERMS if t in prose]
    check("statement+criteria pin no claim terms", not found,
          f"found={found}" if found else "no hypothesis/metric/dataset/protocol/threshold named")

    sources = entry.get("sources") or [{}]
    check("source URL is the DOI",
          (sources[0].get("url") or "") == f"https://doi.org/{DOI}",
          str(sources[0].get("url")))


# --------------------------------------------------------------------------
# Synthetic fixtures (offline; exact rational arithmetic)
# --------------------------------------------------------------------------

def two_stage_verdict(screening, lab, screening_bar, lab_bar):
    """A submission passes iff both stage scores meet their bars."""
    return screening >= screening_bar and lab >= lab_bar


def fixture_checks():
    print("SYNTHETIC fixtures (invented scores; not measurements of any real submission):")

    # 1) Same submission, opposite verdicts under different unstated bars.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(s, l, Fraction(4, 5), Fraction(3, 4))
    check("fixture scores (7/10, 3/5) pass lenient bars (1/2, 1/2)", lenient is True)
    check("fixture scores (7/10, 3/5) fail strict bars (4/5, 3/4)", strict is False)
    check("opposite verdicts for identical submission", lenient != strict)

    # Controls: extreme scores agree under both bar sets.
    hi_lenient = two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
    hi_strict = two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4))
    lo_lenient = two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
    lo_strict = two_stage_verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4))
    check("control (9/10, 9/10) passes both bar sets", hi_lenient and hi_strict)
    check("control (0, 0) fails both bar sets", not lo_lenient and not lo_strict)

    # 2) The criteria's disjunction: "lab confirmation OR expert review".
    #    An expert-only submission (lab score 0, expert approval 1) passes the
    #    OR reading and fails a lab-required reading.
    screening_ok = Fraction(7, 10) >= Fraction(1, 2)
    lab_ok = Fraction(0) >= Fraction(1, 2)
    expert_ok = Fraction(1) >= Fraction(1, 2)
    or_reading = screening_ok and (lab_ok or expert_ok)
    lab_required = screening_ok and lab_ok
    check("expert-only submission passes OR reading", or_reading is True)
    check("expert-only submission fails lab-required reading", lab_required is False)
    check("disjunction reading flips the verdict", or_reading != lab_required)

    # 3) Unstated stage weighting flips the ranking of two submissions.
    x = (Fraction(9), Fraction(1))   # strong screening, weak lab
    y = (Fraction(5), Fraction(5))   # balanced
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]
    x_w91, y_w91 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x_w19, y_w19 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("weights (9,1): X=82 outranks Y=50", x_w91 == 82 and y_w91 == 50 and x_w91 > y_w91)
    check("weights (1,9): X=18 underranks Y=50", x_w19 == 18 and y_w19 == 50 and x_w19 < y_w19)
    check("ranking flips with unstated weighting", (x_w91 > y_w91) != (x_w19 > y_w19))


# --------------------------------------------------------------------------
# Live source identity checks (Crossref + OpenAlex)
# --------------------------------------------------------------------------

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception:
        return None, None


def crossref_check():
    status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status != 200 or not data:
        print(f"[SKIP] Crossref identity check -- HTTP {status}")
        return "SKIP"
    msg = data.get("message", {})
    titles = msg.get("title") or [""]
    title_ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
    parts = ((msg.get("issued") or {}).get("date-parts") or [[None]])[0]
    year_ok = bool(parts) and parts[0] == EXPECTED_YEAR
    ok = check("Crossref title+year match", title_ok and year_ok,
               f"title={titles[0]!r} year={parts[0] if parts else None}")
    return "PASS" if ok else "FAIL"


def openalex_check():
    status, data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
    if status != 200 or not data:
        print(f"[SKIP] OpenAlex identity check -- HTTP {status}")
        return "SKIP"
    title_ok = normalize_title(data.get("title")) == normalize_title(EXPECTED_TITLE)
    year_ok = data.get("publication_year") == EXPECTED_YEAR
    doi_ok = (data.get("doi") or "").endswith(DOI)
    ok = check("OpenAlex title+year+doi match", title_ok and year_ok and doi_ok,
               f"id={data.get('id')} year={data.get('publication_year')}")
    return "PASS" if ok else "FAIL"


def live_checks():
    results = [crossref_check(), openalex_check()]
    confirmed = results.count("PASS") >= 1
    contradicted = "FAIL" in results
    check("at least one provider confirms source identity", confirmed,
          f"providers={results}")
    check("no provider contradicts source identity", not contradicted,
          f"providers={results}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="skip live Crossref/OpenAlex checks")
    args = parser.parse_args()

    catalog_checks()
    fixture_checks()
    if args.offline:
        print("[SKIP] live source checks (--offline)")
    else:
        live_checks()

    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing: {', '.join(FAILURES)})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
