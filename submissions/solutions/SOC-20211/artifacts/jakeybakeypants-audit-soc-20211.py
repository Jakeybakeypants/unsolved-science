#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20211 (Unsolved Science).

Target: "Facing the grand challenges through heuristics and mindfulness"
(2014; DOI 10.1007/s11422-014-9588-x).

The catalog entry grades this source as tier3_hybrid_lab /
protocol_peer_review ("Two-stage validation: reproducible in-silico /
analytical screening followed by experimental lab confirmation or expert
review.") with verifier verifiers/pending/soc-20211, yet the entry names
no hypothesis, metric, dataset, threshold, pass bar, or protocol. This
artifact:

  * live mode: verifies the source identity (title + year) via Crossref
    and OpenAlex (requires >= 1 provider to confirm; HTTP 429/404 are
    treated as SKIP);
  * --offline mode: re-reads the catalog record from
    web/data/shards/social-sciences.json and proves, with labeled
    SYNTHETIC exact-fraction fixtures, that the unstated pass bars,
    unresolved lab-vs-expert-review disjunction, and unspecified stage
    weighting produce opposite verdicts for identical submissions.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11422-014-9588-x"
EXPECTED_TITLE = "Facing the grand challenges through heuristics and mindfulness"
EXPECTED_YEAR = 2014
PROBLEM_ID = "SOC-20211"

PASS = []
FAIL = []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(text):
    text = re.sub(r"<[^>]+>", "", text or "")
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return " ".join(text.split())


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title = titles[0] if titles else ""
        years = set()
        for key in ("published", "published-online", "published-print", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.add(int(dp[0][0]))
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"Crossref: CONFIRMED (title exact match, years={sorted(years)})")
        else:
            failed += 1
            print(f"Crossref: MISMATCH (title={title!r}, years={sorted(years)})")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"Crossref: ERROR (HTTP {e.code})")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = year is not None and abs(int(year) - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED ({data.get('id')}, title exact match, year={year})")
        else:
            failed += 1
            print(f"OpenAlex: MISMATCH (title={title!r}, year={year})")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"OpenAlex: ERROR (HTTP {e.code})")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")

    check("live source identity confirmed by >=1 provider", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no provider contradicted the source identity", failed == 0,
          f"failed={failed}")


def find_record():
    candidates = []
    here = Path(__file__).resolve()
    for base in [Path.cwd(), here.parent, here.parent.parent, here.parent.parent.parent,
                 here.parent.parent.parent.parent]:
        candidates.append(base / "web" / "data" / "shards" / "social-sciences.json")
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_checks():
    rec = find_record()
    if not check("catalog record SOC-20211 found in social-sciences shard", rec is not None):
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("catalog adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier is still pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20211",
          str(ver.get("verifier_repo")))
    check("entry itself flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("verification object has zero pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(ver.keys())}")
    check("criteria text is the two-stage boilerplate",
          criteria == ("Two-stage validation: reproducible in-silico / analytical "
                       "screening followed by experimental lab confirmation or "
                       "expert review."), criteria[:60])
    check("statement is boilerplate (no problem-specific content)",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("source DOI matches the audited paper",
          (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
          str((rec.get("sources") or [{}])[0].get("url")))
    check("catalog year matches the audited paper",
          rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))

    haystack = f"{statement} {criteria}".lower()
    pinning_terms = [
        "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group", "effect size",
        "tolerance", "stage weighting", "baseline", "seed", "endpoint",
        "significance", "intervention", "outcome measure", "measurement",
        "population",
    ]
    present = [t for t in pinning_terms if re.search(rf"\b{re.escape(t)}\b", haystack)]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")

    subject_terms = ["heuristics", "mindfulness", "grand challenges"]
    present_subject = [t for t in subject_terms if t in haystack]
    check("statement+criteria name no subject term either", present_subject == [],
          f"present={present_subject}")

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    def verdict(screening, lab, bar_s, bar_l):
        return screening >= bar_s and lab >= bar_l

    s, l = Fraction(7, 10), Fraction(3, 5)
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          verdict(s, l, Fraction(1, 2), Fraction(1, 2)))
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4) -- opposite verdict",
          not verdict(s, l, Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
          verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control: (0, 0) fails both bar sets",
          not verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Lab-vs-expert-review disjunction flip.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_reading = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission passes the OR-reading",
          or_reading)
    check("SYNTHETIC: same submission fails the lab-required reading -- disjunction flip",
          not lab_reading)

    # Stage-weighting rank flip.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w_s, w_l):
        return (w_s * pair[0] + w_l * pair[1]) / (w_s + w_l)

    check("SYNTHETIC: X outranks Y under screening-heavy weighting (9,1)",
          weighted(x, 9, 1) > weighted(y, 9, 1),
          f"X={weighted(x, 9, 1)} Y={weighted(y, 9, 1)}")
    check("SYNTHETIC: X is outranked by Y under lab-heavy weighting (1,9) -- rank flip",
          weighted(x, 1, 9) < weighted(y, 1, 9),
          f"X={weighted(x, 1, 9)} Y={weighted(y, 1, 9)}")


def main():
    parser = argparse.ArgumentParser(description="SOC-20211 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="run catalog + synthetic-fixture checks only (no network)")
    args = parser.parse_args()

    if args.offline:
        offline_checks()
    else:
        live_checks()
        offline_checks()

    total = len(PASS) + len(FAIL)
    if FAIL:
        print(f"OVERALL: FAIL ({len(PASS)}/{total} checks; failed: {FAIL})")
        return 1
    print(f"OVERALL: PASS ({len(PASS)}/{total} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
