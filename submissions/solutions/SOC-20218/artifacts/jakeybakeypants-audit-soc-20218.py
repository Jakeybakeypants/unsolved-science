#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20218 (Unsolved Science).

SOC-20218 catalogues 'Grand Challenges in US science policy attempt policy
innovation' (2016; DOI 10.1504/ijfip.2016.078379) as tier3_hybrid_lab /
protocol_peer_review, demanding 'Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab confirmation
or expert review.', while the entry pins no hypothesis, metric, dataset,
threshold, pass bar, or protocol and the verifier is still pending.

Modes:
  (default, live)  Catalog checks + live bibliographic identity check of the
                   DOI via Crossref and OpenAlex (title + year). Requires at
                   least one provider to confirm; HTTP 429/404 counts as SKIP.
  --offline        Catalog checks + labeled SYNTHETIC exact-fraction fixtures
                   proving the literal criteria give opposite verdicts under
                   unstated bars. No network access.

Prints 'OVERALL: PASS (n/n checks)' and exits 0 on success; exits 1 otherwise.
Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20218"
DOI = "10.1504/ijfip.2016.078379"
EXPECTED_TITLE = "Grand Challenges in US science policy attempt policy innovation"
EXPECTED_YEAR = 2016
SHARD_REL = Path("web/data/shards/social-sciences.json")

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population",
]
SUBJECT_TERMS = [
    "grand challenges", "science policy", "policy innovation", "us science",
]
PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "assay", "control_group", "effect_size", "tolerance",
    "stage_weighting", "baseline", "seed", "endpoint", "significance",
    "intervention", "outcome_measure", "population", "score", "weights",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" :: {detail}"
    print(line)
    return ok


def repo_root():
    # submissions/solutions/SOC-20218/artifacts/<this file> -> repo root
    return Path(__file__).resolve().parents[4]


def load_record():
    shard = repo_root() / SHARD_REL
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    ok = True
    ok &= check("catalog record found", rec is not None, PROBLEM_ID)
    if rec is None:
        return False
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    ok &= check("status open", rec.get("status") == "open", str(rec.get("status")))
    ok &= check("title matches source", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    ok &= check("publication_year 2016", rec.get("publication_year") == EXPECTED_YEAR,
                str(rec.get("publication_year")))
    ok &= check("tier tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    ok &= check("adapter protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
                str(ver.get("adapter")))
    ok &= check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20218",
                str(ver.get("verifier_repo")))
    extra_keys = set(ver.keys()) & PINNING_KEYS
    ok &= check("verification object has zero pinning keys", extra_keys == set(),
                f"keys={sorted(ver.keys())} pinning={sorted(extra_keys)}")
    ok &= check("statement is boilerplate", "Peer-reviewed open frontier" in statement,
                statement[:80])
    present = [t for t in PINNING_TERMS if t in text]
    ok &= check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    ok &= check("statement+criteria name no subject term", present_subject == [],
                f"present={present_subject}")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    ok &= check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)
    ok &= check("entry flags community_audit_needed",
                rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    return ok


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science/1.0 (mailto:jakemba7@gmail.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8", "replace"))


def year_ok(years):
    return any(abs(y - EXPECTED_YEAR) <= 1 for y in years)


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        status, body = fetch_json(url)
        msg = body.get("message") or {}
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published-print", "published-online", "published", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts and isinstance(parts[0], int):
                years.append(parts[0])
        title_match = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_match = year_ok(years)
        if title_match and year_match:
            confirmed += 1
            print(f"[PASS] Crossref confirms title+year :: title={title!r} years={years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch :: title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:  # network error: treat as skip, other provider may confirm
        skipped += 1
        print(f"[SKIP] Crossref error :: {e!r:.120}")

    # OpenAlex
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        status, body = fetch_json(url)
        title = body.get("title") or body.get("display_name") or ""
        years = []
        if isinstance(body.get("publication_year"), int):
            years.append(body["publication_year"])
        wid = body.get("id") or ""
        title_match = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_match = year_ok(years)
        if title_match and year_match:
            confirmed += 1
            print(f"[PASS] OpenAlex confirms title+year :: {wid} title={title!r} years={years}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch :: {wid} title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error :: {e!r:.120}")

    ok = check("live source check: >=1 provider confirms, 0 failures",
               confirmed >= 1 and failed == 0,
               f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def stage_verdict(scores, bars):
    return all(s >= b for s, b in zip(scores, bars))


def offline_fixtures():
    """Labeled SYNTHETIC fixtures (exact fractions). They demonstrate that the
    literal tier3 criteria, with no pinned bars/disjunction/weighting, yield
    opposite verdicts on identical evidence. They are not real submissions."""
    ok = True
    print("--- SYNTHETIC fixtures (exact fractions, labeled synthetic) ---")

    # 1. Same stage scores, unstated bars -> opposite verdicts.
    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    ok &= check("SYNTHETIC scores (7/10,3/5) pass lenient bars (1/2,1/2)",
                stage_verdict(scores, lenient) is True)
    ok &= check("SYNTHETIC scores (7/10,3/5) fail strict bars (4/5,3/4) -> opposite verdict",
                stage_verdict(scores, strict) is False)

    # 2. Controls.
    high = (Fraction(9, 10), Fraction(9, 10))
    zero = (Fraction(0), Fraction(0))
    ok &= check("SYNTHETIC control (9/10,9/10) passes both bar sets",
                stage_verdict(high, lenient) and stage_verdict(high, strict))
    ok &= check("SYNTHETIC control (0,0) fails both bar sets",
                not stage_verdict(zero, lenient) and not stage_verdict(zero, strict))

    # 3. Unresolved 'lab confirmation or expert review' disjunction.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = (screening >= Fraction(1, 2)) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = (screening >= Fraction(1, 2)) and (lab >= Fraction(1, 2))
    ok &= check("SYNTHETIC expert-only submission passes OR-reading",
                or_reading is True)
    ok &= check("SYNTHETIC expert-only submission fails lab-required reading -> opposite verdict",
                lab_required is False)

    # 4. Unspecified stage weighting flips candidate rank.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights)) / sum(weights)

    x_a, y_a = weighted(x, (9, 1)), weighted(y, (9, 1))
    x_b, y_b = weighted(x, (1, 9)), weighted(y, (1, 9))
    ok &= check("SYNTHETIC weighting (9,1): X(41/5) > Y(5)",
                x_a == Fraction(41, 5) and y_a == Fraction(5) and x_a > y_a,
                f"X={x_a} Y={y_a}")
    ok &= check("SYNTHETIC weighting (1,9): X(9/5) < Y(5) -> rank flip",
                x_b == Fraction(9, 5) and y_b == Fraction(5) and x_b < y_b,
                f"X={x_b} Y={y_b}")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip network; run catalog checks + synthetic fixtures")
    args = ap.parse_args()

    rec = load_record()
    ok = catalog_checks(rec)
    if args.offline:
        ok = offline_fixtures() and ok
    else:
        ok = live_checks() and ok

    passed = sum(1 for _, good, _ in results if good)
    total = len(results)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
