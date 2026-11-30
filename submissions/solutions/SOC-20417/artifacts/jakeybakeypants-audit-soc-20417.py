#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20417.

SOC-20417 is the catalog entry for "Taking the Path Less Traveled: How
Responsible Leadership Addresses a Grand Challenge in Public Health, a Case
Study from China" (2023, DOI 10.1017/mor.2022.54). The catalog grades this
case-study paper as tier3_hybrid_lab / protocol_peer_review, requiring
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review", with verifier
verifiers/pending/soc-20417. The boilerplate statement names no hypothesis,
metric, dataset, threshold, pass bar, or protocol, so the literal criteria
admit opposite verdicts under unstated bars. This artifact demonstrates that
concrete failure.

Live mode (default): verifies the source identity (title + year) against
Crossref and OpenAlex. HTTP 429/404 from a provider is treated as SKIP; at
least one provider must CONFIRM, and no provider may contradict.

Offline mode (--offline): reads the catalog record from
web/data/shards/social-sciences.json, checks the audit angle against the
record itself, and runs labeled SYNTHETIC exact-fraction fixtures proving
that the same submission receives opposite verdicts under different unstated
bars, disjunction readings, and stage weightings. The fixtures are synthetic
illustrations of the criteria's ambiguity; they make no claim about the
paper's subject matter.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20417"
EXPECTED_TITLE = (
    "Taking the Path Less Traveled: How Responsible Leadership Addresses "
    "a Grand Challenge in Public Health, a Case Study from China"
)
EXPECTED_YEAR = 2023
DOI = "10.1017/mor.2022.54"

CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join("".join(ch.lower() if ch.isalnum() else " " for ch in t).split())


def title_matches(got):
    exp, act = norm_title(EXPECTED_TITLE), norm_title(got or "")
    return bool(act) and (exp == act or exp in act or act in exp)


def live_check():
    confirmed = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json(CROSSREF_URL)["message"]
        titles = data.get("title") or [""]
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((data.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        ok_title = title_matches(titles[0])
        ok_year = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if ok_title and ok_year:
            confirmed += 1
            print(f"[CONFIRMED] Crossref title+year match (years={years})")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch title={titles[0]!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:  # network errors etc.
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(OPENALEX_URL)
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok_title = title_matches(title)
        ok_year = year is not None and abs(year - EXPECTED_YEAR) <= 1
        if ok_title and ok_year:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex title+year match (year={year}, "
                  f"id={data.get('id')}, cited_by={data.get('cited_by_count')})")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")

    check("live: >=1 provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed}")
    check("live: no provider contradicts source identity", failed == 0,
          f"failed={failed}")
    return confirmed >= 1 and failed == 0


def catalog_record():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web/data/shards/social-sciences.json",
        Path.cwd() / "web/data/shards/social-sciences.json",
    ]
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "weighting", "baseline", "seed",
]

PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "assay", "control_group", "effect_size", "tolerance",
    "stage_weighting", "weighting", "baseline", "seed", "scoring_rule",
}


def offline_checks():
    rec = catalog_record()
    if rec is None:
        check("catalog: SOC-20417 record found", False, "record not found")
        return False
    check("catalog: SOC-20417 record found", True)

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("catalog: tier is tier3_hybrid_lab",
          ver.get("tier") == "tier3_hybrid_lab", f"tier={ver.get('tier')}")
    check("catalog: adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review",
          f"adapter={ver.get('adapter')}")
    check("catalog: verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20417",
          f"verifier_repo={ver.get('verifier_repo')}")
    check("catalog: criteria demand two-stage validation with lab-or-expert disjunction",
          "Two-stage validation" in criteria and "or expert review" in criteria,
          criteria)
    check("catalog: verification object has zero pinning keys",
          not (set(ver.keys()) & PINNING_KEYS),
          f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    check("catalog: statement+criteria name no pinning term",
          not found, f"found={found}")
    check("catalog: statement is boilerplate 'Peer-reviewed open frontier'",
          statement.startswith("Peer-reviewed open frontier"),
          statement[:80])
    check("catalog: entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          f"spec_audit={rec.get('spec_audit')}")
    check("catalog: status is open", rec.get("status") == "open",
          f"status={rec.get('status')}")
    check("catalog: source DOI matches audit target",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []),
          f"sources={rec.get('sources')}")

    # ---- SYNTHETIC fixtures (exact fractions; labeled synthetic) ----
    print("SYNTHETIC fixtures (exact fractions; illustrate criteria ambiguity only):")

    def two_stage(screening, lab, bar1, bar2):
        return screening >= bar1 and lab >= bar2

    # Same submission, opposite verdicts under unstated bars.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s, l, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          lenient is True)
    check("SYNTHETIC: stage scores (7/10, 3/5) fail strict bars (4/5, 3/4) -- opposite verdict",
          strict is False)

    # Controls: extreme scores agree under both bar sets.
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC: control (0, 0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Disjunction flip: expert-only submission.
    scr, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = scr >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = scr >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission passes OR-reading of 'lab confirmation or expert review'",
          or_reading is True)
    check("SYNTHETIC: expert-only submission fails lab-required reading -- opposite verdict",
          lab_required is False)

    # Stage-weighting rank flip.
    def weighted(scores, weights):
        return sum(w * x for w, x in zip(weights, scores))

    x_scores = (Fraction(9), Fraction(1))
    y_scores = (Fraction(5), Fraction(5))
    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    check("SYNTHETIC: X(9,1) outranks Y(5,5) under weighting (9,1): 82 > 50",
          weighted(x_scores, w_a) == 82 and weighted(y_scores, w_a) == 50
          and weighted(x_scores, w_a) > weighted(y_scores, w_a))
    check("SYNTHETIC: X(9,1) underranks Y(5,5) under weighting (1,9): 18 < 50 -- rank flip",
          weighted(x_scores, w_b) == 18 and weighted(y_scores, w_b) == 50
          and weighted(x_scores, w_b) < weighted(y_scores, w_b))

    return all(ok for _, ok in RESULTS)


def main(argv):
    offline = "--offline" in argv
    if offline:
        ok = offline_checks()
    else:
        ok = live_check()
    total = len(RESULTS)
    passed = sum(1 for _, o in RESULTS if o)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
