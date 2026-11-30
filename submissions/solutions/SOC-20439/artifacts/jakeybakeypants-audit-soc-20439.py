#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20439.

Problem: "Policy Recommendations for Meeting the Grand Challenge to Harness
Technology for Social Good" (2017, DOI 10.7936/k7930spj), cataloged in
web/data/shards/social-sciences.json as tier3_hybrid_lab /
protocol_peer_review with a boilerplate statement and a pending verifier.

Modes:
  live (default): verify the catalog source identity against Crossref and
    OpenAlex by DOI (title + year). At least one provider must CONFIRM;
    HTTP 429/404 and network errors count as SKIP, not FAIL.
  --offline: catalog-record checks plus labeled SYNTHETIC exact-fraction
    fixtures proving that the stated two-stage criteria give opposite
    verdicts under different unstated bars/readings/weightings.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20439"
DOI = "10.7936/k7930spj"
EXPECTED_TITLE = (
    "Policy Recommendations for Meeting the Grand Challenge to Harness "
    "Technology for Social Good"
)
EXPECTED_YEAR = 2017
SHARD_REL = "web/data/shards/social-sciences.json"

USER_AGENT = "muse-unsolved-science-spec-audit/1.0 (mailto:jakemba7@gmail.com)"


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", (t or "").lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    """Return (status, detail) where status is CONFIRMED / SKIP / FAIL."""
    url = "https://api.crossref.org/works/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", "Crossref HTTP %s" % e.code
        return "SKIP", "Crossref HTTP %s" % e.code
    except Exception as e:  # network etc. -> SKIP, never FAIL
        return "SKIP", "Crossref error: %s" % e
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online", "issued",
                "created", "deposited", "indexed"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
        if parts:
            years.append(parts[0])
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL", "Crossref title mismatch: %r" % title
    if years and not any(abs(y - EXPECTED_YEAR) <= 1 for y in years):
        return "FAIL", "Crossref years %r far from catalog %d" % (years, EXPECTED_YEAR)
    note = ""
    if years and EXPECTED_YEAR not in years:
        note = " (year off-by-one tolerated: print vs online)"
    return "CONFIRMED", "Crossref exact title match, years %r%s" % (years, note)


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        return "SKIP", "OpenAlex HTTP %s" % e.code
    except Exception as e:
        return "SKIP", "OpenAlex error: %s" % e
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL", "OpenAlex title mismatch: %r" % title
    if year is not None and abs(year - EXPECTED_YEAR) > 1:
        return "FAIL", "OpenAlex year %r far from catalog %d" % (year, EXPECTED_YEAR)
    return "CONFIRMED", "OpenAlex (%s) exact title match, year %r" % (wid, year)


def run_live():
    results = []
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        print("[%s] %s: %s" % (status, name, detail))
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print("confirmed=%d skipped=%d failed=%d" % (confirmed, skipped, failed))
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------- offline

def load_record():
    here = Path(__file__).resolve()
    root = here.parents[4]  # artifacts/ -> SOC-20439/ -> solutions/ -> submissions/ -> root
    data = json.loads((root / SHARD_REL).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "baseline", "seed", "outcome measure", "endpoint",
]

SUBJECT_TERMS = ["technology", "social good", "grand challenge", "policy"]


def run_offline():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print("[%s] %s" % ("PASS" if cond else "FAIL", name))

    rec = load_record()
    check("catalog record SOC-20439 found in shard", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1

    check("catalog title matches expected source title",
          rec.get("title") == EXPECTED_TITLE)
    check("catalog publication_year == 2017", rec.get("publication_year") == EXPECTED_YEAR)
    check("catalog status is open", rec.get("status") == "open")
    check("catalog flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog source URL is the DOI under audit", src_url.endswith(DOI))

    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is still pending (verifiers/pending/soc-20439)",
          ver.get("verifier_repo") == "verifiers/pending/soc-20439")
    check("criteria demand two-stage validation with lab confirmation OR expert review",
          "Two-stage validation" in (ver.get("criteria") or "")
          and "lab confirmation" in (ver.get("criteria") or "")
          and "expert review" in (ver.get("criteria") or ""))
    check("verification object has zero pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria",
                              "tier", "verifier_repo"})

    statement = rec.get("statement") or ""
    check("statement is boilerplate ('Peer-reviewed open frontier')",
          "Peer-reviewed open frontier" in statement)
    text = (statement + " " + (ver.get("criteria") or "")).lower()
    missing = [t for t in PINNING_TERMS if t not in text]
    check("statement+criteria name no pinning term (%d/%d absent)"
          % (len(missing), len(PINNING_TERMS)), len(missing) == len(PINNING_TERMS))
    missing_subj = [t for t in SUBJECT_TERMS if t not in text]
    check("statement+criteria do not even name the paper's subject terms (%d/%d absent)"
          % (len(missing_subj), len(SUBJECT_TERMS)), len(missing_subj) == len(SUBJECT_TERMS))

    # ---- SYNTHETIC fixtures (exact fractions; labeled synthetic) ----
    print("--- SYNTHETIC fixtures (exact fractions; not measurements) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    mid = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC: stage scores (7/10, 3/5) PASS lenient bars (1/2, 1/2)",
          two_stage(mid, lenient))
    check("SYNTHETIC: same scores FAIL strict bars (4/5, 3/4) -> opposite verdicts",
          not two_stage(mid, strict))
    check("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
          two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
          and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC control: (0, 0) fails both bar sets",
          not two_stage((Fraction(0), Fraction(0)), lenient)
          and not two_stage((Fraction(0), Fraction(0)), strict))

    # lab-vs-expert disjunction: screening=1, lab=0, expert=1
    scr, lab, exp = Fraction(1), Fraction(0), Fraction(1)
    or_reading = (scr >= Fraction(1, 2)) and ((lab >= Fraction(1, 2)) or (exp >= Fraction(1, 2)))
    lab_reading = (scr >= Fraction(1, 2)) and (lab >= Fraction(1, 2))
    check("SYNTHETIC: expert-only submission (screening 1, lab 0, expert 1) "
          "passes the OR-reading", or_reading)
    check("SYNTHETIC: same submission fails the lab-required reading -> opposite verdicts",
          not lab_reading)

    # stage-weighting rank flip: X(9,1) vs Y(5,5)
    X = (Fraction(9), Fraction(1))
    Y = (Fraction(5), Fraction(5))
    def weighted(s, w):
        return w[0] * s[0] + w[1] * s[1]
    w1, w2 = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    check("SYNTHETIC: weighting (9,1) ranks X(9,1)=82 above Y(5,5)=50",
          weighted(X, w1) == 82 and weighted(Y, w1) == 50 and weighted(X, w1) > weighted(Y, w1))
    check("SYNTHETIC: weighting (1,9) ranks X(9,1)=18 below Y(5,5)=50 -> rank flip",
          weighted(X, w2) == 18 and weighted(Y, w2) == 50 and weighted(X, w2) < weighted(Y, w2))

    n_pass = sum(1 for _, c in checks if c)
    print("OVERALL: PASS (%d/%d checks)" % (n_pass, len(checks)) if n_pass == len(checks)
          else "OVERALL: FAIL (%d/%d checks)" % (n_pass, len(checks)))
    return 0 if n_pass == len(checks) else 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(run_offline())
    sys.exit(run_live())
