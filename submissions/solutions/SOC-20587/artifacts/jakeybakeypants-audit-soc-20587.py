#!/usr/bin/env python3
"""Spec audit artifact for SOC-20587 (Unsolved Science).

Catalog entry under audit:
  "Human flourishing as a foundation for a new sustainability oriented
   business school curriculum: Open questions and possible answers"
   (2011; DOI 10.1017/s1833367200001334)

The entry is graded tier3_hybrid_lab / protocol_peer_review with criteria
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review." and verifier
verifiers/pending/soc-20587. The catalog statement is boilerplate and
neither the statement nor the criteria pin any hypothesis, metric,
dataset, threshold, pass bar, protocol, or stage weighting. This artifact:

  * live mode (default): verifies the source identity (exact title + year)
    for DOI 10.1017/s1833367200001334 via Crossref and OpenAlex. At least
    one provider must confirm; HTTP 429/404 from a provider is a SKIP.
  * --offline mode: checks the catalog record itself and then proves,
    with labeled SYNTHETIC exact-fraction fixtures, that the literal
    tier3 criteria give opposite verdicts under unstated bars (stage
    scores pass lenient bars but fail strict bars; an expert-review-only
    submission flips on the unresolved "lab confirmation or expert
    review" disjunction; stage weighting flips the ranking of two
    submissions).

Python 3.12 standard library only. Exit 0 on OVERALL: PASS, else 1.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20587"
DOI = "10.1017/s1833367200001334"
EXPECTED_TITLE = (
    "Human flourishing as a foundation for a new sustainability oriented "
    "business school curriculum: Open questions and possible answers"
)
EXPECTED_YEAR = 2011
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "human flourishing", "flourishing", "sustainability",
    "business school", "curriculum",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{mark}] {name}{suffix}")
    return bool(ok)


def find_shard():
    candidates = [
        Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
        Path(__file__).resolve().parents[4] / "web" / "data" / "shards"
        / "social-sciences.json",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def catalog_checks(record):
    check("catalog record found", record is not None)
    if record is None:
        return
    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("id matches", record.get("id") == PROBLEM_ID, str(record.get("id")))
    check("status open", record.get("status") == "open",
          str(record.get("status")))
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20587",
          str(ver.get("verifier_repo")))
    check("criteria is the two-stage text", criteria == EXPECTED_CRITERIA)
    check("verification object has zero pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria",
                              "tier", "verifier_repo"},
          str(sorted(ver.keys())))
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("statement is boilerplate",
          "peer-reviewed open frontier" in statement.lower())
    check("entry flags community_audit_needed",
          record.get("spec_audit") == "community_audit_needed",
          str(record.get("spec_audit")))
    urls = [s.get("url", "") for s in record.get("sources") or []]
    check("source URL carries the DOI", any(DOI in u for u in urls),
          str(urls))
    check("catalog year is 2011", record.get("publication_year") == EXPECTED_YEAR,
          str(record.get("publication_year")))


def _fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _norm(title):
    return " ".join((title or "").lower().split()).strip(" .")


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = _fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published", "published-print", "published-online",
                    "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        ok = _norm(title) == _norm(EXPECTED_TITLE) and EXPECTED_YEAR in years
        note = f"title_match={_norm(title) == _norm(EXPECTED_TITLE)} years={years}"
        if EXPECTED_YEAR in years and len(set(years)) > 1:
            note += " (print/issued year matches catalog; other registered years noted)"
        if check("Crossref confirms title+year", ok, note):
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {exc.code} -- treated as skip")
        else:
            failed += 1
            check("Crossref confirms title+year", False, f"HTTP {exc.code}")
    except Exception as exc:  # network etc.: do not hard-fail the audit
        skipped += 1
        print(f"[SKIP] Crossref unavailable ({type(exc).__name__}: {exc})")

    # OpenAlex
    try:
        data = _fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = _norm(title) == _norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        if check("OpenAlex confirms title+year", ok,
                 f"id={data.get('id')} year={year}"):
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {exc.code} -- treated as skip")
        else:
            failed += 1
            check("OpenAlex confirms title+year", False, f"HTTP {exc.code}")
    except Exception as exc:
        skipped += 1
        print(f"[SKIP] OpenAlex unavailable ({type(exc).__name__}: {exc})")

    check("at least one provider confirms, none fail",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def passes_bars(stage_scores, bars):
    return all(s >= b for s, b in zip(stage_scores, bars))


def synthetic_fixtures():
    print("SYNTHETIC exact-fraction fixtures (illustrative scores only; "
          "no claim about the source paper):")

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    scores = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC (7/10, 3/5) passes lenient bars (1/2, 1/2)",
          passes_bars(scores, lenient))
    check("SYNTHETIC (7/10, 3/5) fails strict bars (4/5, 3/4) -- opposite verdict",
          not passes_bars(scores, strict))

    high = (Fraction(9, 10), Fraction(9, 10))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          passes_bars(high, lenient) and passes_bars(high, strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not passes_bars(zero, lenient) and not passes_bars(zero, strict))

    # Unresolved disjunction: "lab confirmation OR expert review".
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening == 1 and (lab == 1 or expert == 1)
    lab_required = screening == 1 and lab == 1
    check("SYNTHETIC expert-only submission passes OR-reading",
          or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading -- flip",
          not lab_required)

    # Unstated stage weighting flips the ranking of two submissions.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights)) / sum(weights)

    w_screen = (Fraction(9), Fraction(1))
    w_lab = (Fraction(1), Fraction(9))
    check("SYNTHETIC rank flip: X>Y under screening-heavy weighting (9,1)",
          weighted(x, w_screen) == Fraction(41, 50)
          and weighted(x, w_screen) > weighted(y, w_screen),
          f"X={weighted(x, w_screen)} Y={weighted(y, w_screen)}")
    check("SYNTHETIC rank flip: X<Y under lab-heavy weighting (1,9)",
          weighted(x, w_lab) == Fraction(9, 50)
          and weighted(x, w_lab) < weighted(y, w_lab),
          f"X={weighted(x, w_lab)} Y={weighted(y, w_lab)}")


def main(argv):
    offline = "--offline" in argv
    record = load_record()
    catalog_checks(record)
    if offline:
        synthetic_fixtures()
    else:
        live_checks()
        synthetic_fixtures()
    total = len(RESULTS)
    passed = sum(1 for _, ok in RESULTS if ok)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
