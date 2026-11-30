#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20361 (Unsolved Science).

SOC-20361 catalogs "Managing the grand challenge of biological threats to
food production: The importance of institutional logics for managing
Australian biosecurity" (2019, DOI 10.1177/0312896219867997) as
tier3_hybrid_lab / protocol_peer_review, requiring "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review", with verifier verifiers/pending/soc-20361.

This artifact demonstrates, from the catalog record itself, that the entry
pins no hypothesis, metric, dataset, pass bar, protocol, or stage weighting,
so identical submissions receive opposite verdicts under different unstated
readings.

Modes:
  live (default)  Verify the source identity (title + year) against Crossref
                  and OpenAlex. Requires >=1 provider to confirm; HTTP
                  429/404 and network errors are SKIP, not FAIL.
  --offline       Catalog checks against the checked-in shard plus labeled
                  SYNTHETIC exact-fraction fixtures proving the verdict flips.

All fixtures are SYNTHETIC and make no claim about the paper's subject
matter. Python 3.12 standard library only.
"""

import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1177/0312896219867997"
EXPECTED_TITLE = (
    "Managing the grand challenge of biological threats to food production: "
    "The importance of institutional logics for managing Australian biosecurity"
)
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20361"
SHARD_REL = pathlib.Path("web/data/shards/social-sciences.json")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "jakeybakeypants-audit-soc-20361/1.0 "
            "(Unsolved Science spec audit; Python 3.12 stdlib)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        msg = fetch_json(url)["message"]
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"{type(e).__name__}: {e}"
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {title!r}"
    if EXPECTED_YEAR in years:
        return "CONFIRMED", f"title exact, year {EXPECTED_YEAR}"
    if any(abs(y - EXPECTED_YEAR) == 1 for y in years):
        return "CONFIRMED", f"title exact, years {years} (print-vs-online off-by-one vs catalog {EXPECTED_YEAR})"
    return "FAIL", f"year mismatch: {years} vs catalog {EXPECTED_YEAR}"


def live_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        work = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"{type(e).__name__}: {e}"
    title = work.get("display_name") or work.get("title") or ""
    year = work.get("publication_year")
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {title!r}"
    if year == EXPECTED_YEAR:
        return "CONFIRMED", f"title exact, year {year}, {work.get('id')}"
    if isinstance(year, int) and abs(year - EXPECTED_YEAR) == 1:
        return "CONFIRMED", f"title exact, year {year} (off-by-one vs catalog {EXPECTED_YEAR}), {work.get('id')}"
    return "FAIL", f"year mismatch: {year} vs catalog {EXPECTED_YEAR}"


def run_live():
    print(f"Live source check for DOI {DOI}")
    outcomes = {}
    for name, fn in (("Crossref", live_crossref), ("OpenAlex", live_openalex)):
        status, detail = fn()
        outcomes[name] = status
        print(f"[{status}] {name}: {detail}")
    confirmed = sum(1 for s in outcomes.values() if s == "CONFIRMED")
    failed = sum(1 for s in outcomes.values() if s == "FAIL")
    skipped = sum(1 for s in outcomes.values() if s == "SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


def load_record():
    root = pathlib.Path(__file__).resolve().parents[4]
    data = json.loads((root / SHARD_REL).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD_REL}")


def run_offline():
    print("Offline catalog checks (from the checked-in shard record itself)")
    rec = load_record()
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""

    check("catalog title matches source title", norm_title(rec.get("title")) == norm_title(EXPECTED_TITLE))
    check("catalog year is 2019", rec.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("verifier is pending (unimplemented)", v.get("verifier_repo") == "verifiers/pending/soc-20361", str(v.get("verifier_repo")))
    check("criteria demand lab confirmation or expert review",
          "experimental lab confirmation or expert review" in criteria, criteria)
    check("statement is boilerplate (no testable claim)",
          statement.startswith("Peer-reviewed open frontier"), statement[:80] + "...")

    pinning_keys = {"hypothesis", "metric", "dataset", "threshold", "pass_bar",
                    "protocol", "baseline", "scoring_rule", "sample_size",
                    "seed", "tolerance", "stage_weighting", "statement_text",
                    "encoding", "effect_size", "control_group"}
    present_keys = sorted(set(v.keys()) & pinning_keys)
    check("verification object has zero pinning keys", not present_keys,
          f"keys={sorted(v.keys())}")

    text = (statement + " " + criteria).lower()
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar",
                     "protocol", "sample size", "assay", "control group",
                     "effect size", "tolerance", "weighting", "baseline",
                     "seed", "score", "biosecurity", "institutional", "australia"]
    found = [t for t in pinning_terms
             if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning term (not even the paper's subject)",
          not found, f"found={found}")

    src_url = ((rec.get("sources") or [{}])[0]).get("url", "")
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}", src_url)

    print("\nSYNTHETIC exact-fraction fixtures (labeled synthetic; no claim about the paper)")
    # Two-stage verdict: pass iff both stage scores meet their bars.
    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    mid = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10, 3/5) PASS lenient bars (1/2, 1/2)",
          two_stage(mid, lenient) is True)
    check("SYNTHETIC same scores FAIL strict bars (4/5, 3/4) -- opposite verdict",
          two_stage(mid, strict) is False)

    strong = (Fraction(9, 10), Fraction(9, 10))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(strong, lenient) and two_stage(strong, strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    # Disjunction flip: "lab confirmation OR expert review" vs lab-required.
    lab, expert = Fraction(0), Fraction(1)
    or_reading = lab >= Fraction(1, 2) or expert >= Fraction(1, 2)
    lab_required = lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission (lab 0, expert 1) passes OR-reading",
          or_reading is True)
    check("SYNTHETIC expert-only submission fails lab-required reading -- opposite verdict",
          lab_required is False)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    x, y = (9, 1), (5, 5)
    w_screen = (9, 1)   # screening-heavy integer weights (9:1)
    w_confirm = (1, 9)  # confirmation-heavy integer weights (1:9)
    check("SYNTHETIC X beats Y under screening-heavy weights (82 > 50)",
          weighted(x, w_screen) == 82 and weighted(y, w_screen) == 50
          and weighted(x, w_screen) > weighted(y, w_screen))
    check("SYNTHETIC X loses to Y under confirmation-heavy weights (18 < 50) -- rank flip",
          weighted(x, w_confirm) == 18 and weighted(y, w_confirm) == 50
          and weighted(x, w_confirm) < weighted(y, w_confirm))

    ok = all(r[1] for r in results)
    print(f"\nOVERALL: {'PASS' if ok else 'FAIL'} ({sum(1 for r in results if r[1])}/{len(results)} checks)")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return run_offline()
    return run_live()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
