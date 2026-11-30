#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20433 (Unsolved Science).

SOC-20433: "From 'Stop Family Violence' to 'Build Healthy Relationships to
End Violence': The Journey to Reenvision a Grand Challenge" (2020,
DOI 10.1093/sw/swaa038).

The catalog entry grades this social-work grand-challenge paper as
tier3_hybrid_lab / protocol_peer_review with criteria "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review", but pins no hypothesis, metric, dataset,
threshold, pass bar, or protocol, and its verifier is still pending.

Modes:
  live (default): verify the source identity (title + year) for the DOI via
    Crossref and OpenAlex. Requires >= 1 provider to CONFIRM; HTTP 429/404
    and network errors are treated as SKIP.
  --offline: check the catalog record itself (tier, criteria, pending
    verifier, zero pinning keys, no pinning terms in statement+criteria),
    then prove with labeled SYNTHETIC exact-fraction fixtures that the
    literal criteria yield opposite verdicts under different unstated pass
    bars, readings of the lab-or-expert-review disjunction, and stage
    weightings.

All fixtures are SYNTHETIC demonstrations of criteria ambiguity, not
measurements of any real submission. This audit concerns only the catalog
entry's acceptance criteria; it makes no claim about the paper's subject
matter.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20433"
DOI = "10.1093/sw/swaa038"
EXPECTED_TITLE = (
    "From \u201cStop Family Violence\u201d to \u201cBuild Healthy Relationships "
    "to End Violence\u201d: The Journey to Reenvision a Grand Challenge"
)
EXPECTED_YEAR = 2020
SHARD_REL = Path("web/data/shards/social-sciences.json")

PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "assay", "control_group", "effect_size", "tolerance",
    "stage_weighting", "baseline", "seed", "weighting",
}
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "weighting", "baseline", "seed",
]
SUBJECT_TERMS = ["violence", "family", "relationship", "grand challenge", "social work"]


def normalize(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def title_matches(provider_title):
    a, b = normalize(EXPECTED_TITLE), normalize(provider_title)
    if not a or not b:
        return False
    return a == b or a in b or b in a


def year_ok(year):
    # Accept exact year or +-1 (print vs online year), noted by caller.
    return isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "MuseSpecAudit/1.0", "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code} (treated as SKIP)"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"Crossref unreachable ({type(e).__name__}: {e})"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published-print", "published-online", "published", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    t_ok = title_matches(title)
    y_ok = any(year_ok(y) for y in years)
    detail = f"title={title!r} years={years}"
    if t_ok and y_ok:
        note = "" if EXPECTED_YEAR in years else " (print/online year within +-1 of catalog)"
        return "CONFIRMED", detail + note
    return "FAIL", detail


def check_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code} (treated as SKIP)"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex unreachable ({type(e).__name__}: {e})"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    t_ok = title_matches(title)
    y_ok = year_ok(year)
    detail = f"title={title!r} year={year} id={data.get('id')}"
    if t_ok and y_ok:
        note = "" if year == EXPECTED_YEAR else " (year within +-1 of catalog)"
        return "CONFIRMED", detail + note
    return "FAIL", detail


def run_live():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"[live] {name}: {status} -- {detail}")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"[live] confirmed={confirmed} failed={failed} skipped={skipped}")
    return ok


def load_record():
    here = Path(__file__).resolve()
    candidates = [here.parents[4] / SHARD_REL, Path.cwd() / SHARD_REL]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it, path
    return None, None


def run_offline():
    checks = []

    def check(name, cond, detail=""):
        checks.append(bool(cond))
        print(f"[offline] {'PASS' if cond else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))

    rec, shard_path = load_record()
    check("catalog record found", rec is not None, str(shard_path) if shard_path else "shard not found")
    if rec is None:
        print("OVERALL: FAIL")
        return False

    v = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("verifier still pending", v.get("verifier_repo") == "verifiers/pending/soc-20433", str(v.get("verifier_repo")))
    check(
        "criteria are the two-stage lab-confirmation text",
        "Two-stage validation" in (v.get("criteria") or "") and "experimental lab confirmation or expert review" in (v.get("criteria") or ""),
        (v.get("criteria") or "")[:80],
    )
    check("verification object has zero pinning keys", not (set(v.keys()) & PINNING_KEYS), f"keys={sorted(v.keys())}")
    check("statement is boilerplate frontier text", "Peer-reviewed open frontier" in (rec.get("statement") or ""))
    check("entry flags spec_audit community_audit_needed", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("source DOI matches", (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}")

    text = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    for term in PINNING_TERMS:
        check(f"no pinning term '{term}' in statement+criteria", not re.search(r"\b" + re.escape(term) + r"\b", text))
    for term in SUBJECT_TERMS:
        check(f"no subject term '{term}' in statement+criteria", not re.search(r"\b" + re.escape(term) + r"\b", text))

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("[offline] SYNTHETIC fixtures below use exact fractions; they demonstrate "
          "criteria ambiguity only and measure no real submission.")

    def passes_two_stage(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          passes_two_stage(s1, s2, *lenient))
    check("SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4) -- opposite verdict",
          not passes_two_stage(s1, s2, *strict))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          passes_two_stage(Fraction(9, 10), Fraction(9, 10), *lenient)
          and passes_two_stage(Fraction(9, 10), Fraction(9, 10), *strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not passes_two_stage(Fraction(0), Fraction(0), *lenient)
          and not passes_two_stage(Fraction(0), Fraction(0), *strict))

    # Disjunction flip: expert-only submission (screening 1, lab 0, expert 1).
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading of 'lab confirmation or expert review'", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading -- opposite verdict", not lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5), scores in tenths.
    def weighted(x1, x2, w1, w2):
        return w1 * x1 + w2 * x2

    x_a = weighted(9, 1, 9, 1)
    y_a = weighted(5, 5, 9, 1)
    x_b = weighted(9, 1, 1, 9)
    y_b = weighted(5, 5, 1, 9)
    check("SYNTHETIC X(9,1) beats Y(5,5) under weights (9,1): 82>50", x_a == 82 and y_a == 50 and x_a > y_a)
    check("SYNTHETIC X(9,1) loses to Y(5,5) under weights (1,9): 18<50 -- rank flip", x_b == 18 and y_b == 50 and x_b < y_b)

    ok = all(checks)
    print(f"[offline] {sum(checks)}/{len(checks)} checks passed")
    return ok


def main(argv):
    offline = "--offline" in argv
    ok = run_offline() if offline else run_live()
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
