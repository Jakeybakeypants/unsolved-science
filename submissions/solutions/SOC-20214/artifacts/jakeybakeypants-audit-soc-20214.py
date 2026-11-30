#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20214 (Unsolved Science).

SOC-20214 — "Prescriptive Theorizing in Management Research: A New Impetus
for Addressing Grand Challenges" (2024, DOI 10.1111/joms.13035).

The catalog entry grades this management-theory paper as tier3_hybrid_lab /
protocol_peer_review, requiring "Two-stage validation: reproducible in-silico /
analytical screening followed by experimental lab confirmation or expert
review." This artifact demonstrates, from the catalog record itself, that the
entry pins no hypothesis, metric, dataset, threshold, pass bar, protocol, or
stage weighting, and that the literal criteria therefore admit opposite
verdicts on identical inputs.

Modes:
  (default)  Live source check: verify the DOI's title and year via Crossref
             and OpenAlex (>=1 provider must confirm; HTTP 429/404 = SKIP),
             then run the offline checks.
  --offline  Catalog checks + labeled SYNTHETIC exact-fraction fixtures only.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20214"
DOI = "10.1111/joms.13035"
EXPECTED_YEAR = 2024
EXPECTED_TITLE = (
    "Prescriptive Theorizing in Management Research: "
    "A New Impetus for Addressing Grand Challenges"
)
SHARD_REL = Path("web/data/shards/social-sciences.json")

# Terms that would pin the acceptance test if they appeared in the entry's
# statement or criteria. None of them do (checked below).
PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def find_shard():
    """Walk up from this file to locate the catalog shard."""
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / SHARD_REL
        if candidate.is_file():
            return candidate
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item, shard
    return None, shard


def term_present(text, term):
    # Word-boundary match so e.g. "seed" does not fire inside other words.
    return re.search(r"\b" + re.escape(term) + r"\b", text, re.IGNORECASE) is not None


def offline_checks():
    record, shard = load_record()
    if not check("catalog shard located", record is not None,
                 str(shard) if shard else "shard not found"):
        return
    check("record id", record.get("id") == PROBLEM_ID)
    check("record status open", record.get("status") == "open")
    check("record title", record.get("title") == EXPECTED_TITLE)
    check("record year", record.get("publication_year") == EXPECTED_YEAR)

    verification = record.get("verification") or {}
    check("tier is tier3_hybrid_lab", verification.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review",
          verification.get("adapter") == "protocol_peer_review")
    check("verifier still pending",
          verification.get("verifier_repo") == "verifiers/pending/soc-20214")

    criteria = verification.get("criteria", "")
    check("criteria demand two-stage validation",
          "Two-stage validation" in criteria)
    check("criteria contain lab-vs-expert-review disjunction",
          "experimental lab confirmation or expert review" in criteria)

    pinning_keys = {"hypothesis", "claim", "metric", "dataset", "threshold",
                    "pass_bar", "protocol", "sample_size", "stage_weighting",
                    "baseline", "seed", "endpoint"}
    present_keys = sorted(pinning_keys & set(verification.keys()))
    check("verification object has zero pinning keys", not present_keys,
          f"verification keys={sorted(verification.keys())}")

    statement = record.get("statement", "")
    text = statement + "\n" + criteria
    present = [t for t in PINNING_TERMS if term_present(text, t)]
    check("statement+criteria name no pinning term", not present,
          f"present={present}")

    # --- Labeled SYNTHETIC fixtures (exact fractions) ---------------------
    # These fixtures are synthetic: they demonstrate that the entry's literal
    # criteria yield opposite verdicts under different unstated choices. They
    # make no claim about the source paper's subject matter.
    print("SYNTHETIC fixtures (exact fractions, labeled synthetic):")

    def two_stage_pass(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage_pass(scores, lenient))
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4) — opposite verdict",
          not two_stage_pass(scores, strict))

    high = (Fraction(9, 10), Fraction(9, 10))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage_pass(high, lenient) and two_stage_pass(high, strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage_pass(zero, lenient) and not two_stage_pass(zero, strict))

    # Expert-only submission: screening 1, lab 0, expert 1.
    def passes_or_reading(screening, lab, expert):
        return screening >= 1 and (lab >= 1 or expert >= 1)

    def passes_lab_required(screening, lab, expert):
        return screening >= 1 and lab >= 1

    check("SYNTHETIC expert-only submission passes OR-reading",
          passes_or_reading(1, 0, 1))
    check("SYNTHETIC expert-only submission fails lab-required reading — flip",
          not passes_lab_required(1, 0, 1))

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(pair, weights):
        return weights[0] * pair[0] + weights[1] * pair[1]

    x, y = (9, 1), (5, 5)
    w_screen = (9, 1)
    w_lab = (1, 9)
    check("SYNTHETIC X(9,1) outranks Y(5,5) under screening-heavy weights (9,1)",
          weighted(x, w_screen) > weighted(y, w_screen),
          f"{weighted(x, w_screen)} > {weighted(y, w_screen)}")
    check("SYNTHETIC X(9,1) underranks Y(5,5) under lab-heavy weights (1,9) — flip",
          weighted(x, w_lab) < weighted(y, w_lab),
          f"{weighted(x, w_lab)} < {weighted(y, w_lab)}")


def normalize_title(title):
    title = re.sub(r"<[^>]+>", "", title or "")  # strip HTML markup
    title = re.sub(r"\s+", " ", title).strip().casefold()
    return title


def titles_match(a, b):
    na, nb = normalize_title(a), normalize_title(b)
    return na == nb or na.startswith(nb) or nb.startswith(na)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        payload = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "issued", "created", "published-print",
                    "published-online"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        ok = bool(titles) and titles_match(titles[0], EXPECTED_TITLE) \
            and EXPECTED_YEAR in years
        if ok:
            confirmed += 1
            print(f"[PASS] Crossref confirms DOI {DOI}: "
                  f"title={titles[0]!r} years={years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch: titles={titles} years={years}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {exc.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {exc.code} for DOI {DOI}")
    except Exception as exc:  # network error etc. -> SKIP, not a hard fail
        skipped += 1
        print(f"[SKIP] Crossref error for DOI {DOI}: {exc}")

    # OpenAlex
    try:
        payload = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = payload.get("title") or payload.get("display_name") or ""
        year = payload.get("publication_year")
        ok = titles_match(title, EXPECTED_TITLE) and year == EXPECTED_YEAR
        if ok:
            confirmed += 1
            print(f"[PASS] OpenAlex confirms DOI {DOI}: "
                  f"title={title!r} year={year} id={payload.get('id')}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch: title={title!r} year={year}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {exc.code} for DOI {DOI}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {exc.code} for DOI {DOI}")
    except Exception as exc:
        skipped += 1
        print(f"[SKIP] OpenAlex error for DOI {DOI}: {exc}")

    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no provider contradicts source identity", failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main(argv):
    offline = "--offline" in argv
    if offline:
        print(f"{PROBLEM_ID} audit artifact — OFFLINE mode")
        offline_checks()
    else:
        print(f"{PROBLEM_ID} audit artifact — LIVE mode")
        live_checks()
        offline_checks()
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
