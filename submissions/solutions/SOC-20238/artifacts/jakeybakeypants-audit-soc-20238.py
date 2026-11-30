#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20238 (Unsolved Science).

Problem: SOC-20238 — "Preparing Our Next-Generation Scientific Workforce to
Address the Grand Challenges for Social Work" (2017, DOI 10.1086/690659).

The catalog entry grades this paper tier3_hybrid_lab / protocol_peer_review:
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review.", with verifier
verifiers/pending/soc-20238. This artifact demonstrates that the entry pins
no hypothesis, metric, dataset, pass bars, protocol, or stage weighting, so
the literal criteria admit opposite verdicts for the same submission.

Modes:
  live (default): catalog checks + live source-identity check of the DOI
    against Crossref and OpenAlex (require >= 1 provider to confirm;
    HTTP 429/404 are treated as SKIP, not failure).
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
    proving the verdict flips. No network access.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20238"
DOI = "10.1086/690659"
EXPECTED_TITLE = (
    "Preparing Our Next-Generation Scientific Workforce to Address the "
    "Grand Challenges for Social Work"
)
EXPECTED_YEAR = 2017
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20238"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
EXPECTED_VERIFICATION_KEYS = {
    "adapter",
    "compute_runs_on",
    "criteria",
    "tier",
    "verifier_repo",
}
EXPECTED_SOURCE_URL = "https://doi.org/10.1086/690659"
EXPECTED_SPEC_AUDIT_FLAG = "community_audit_needed"
SHARD_REL = Path("web/data/shards/social-sciences.json")

# Terms that would pin a testable target if present in statement+criteria.
PINNING_TERMS = [
    "hypothesis",
    "claim",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "protocol",
    "sample size",
    "assay",
    "control group",
    "effect size",
    "tolerance",
    "stage weighting",
    "baseline",
    "seed",
    "endpoint",
    "significance",
    "intervention",
    "outcome measure",
    "measurement",
    "population",
    "accuracy",
    "error rate",
    "refutation",
]

# Subject-matter terms; their absence shows the criteria are target-blind.
SUBJECT_TERMS = [
    "social work",
    "workforce",
    "grand challenge",
    "doctoral",
    "curriculum",
    "training",
    "next-generation",
    "next generation",
]

USER_AGENT = "unsolved-science-spec-audit/1.0 (Jakeybakeypants; mailto:noreply@example.invalid)"

results = []  # list of (name, ok, detail)


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    suffix = f" — {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    return bool(ok)


def find_repo_root():
    """Locate the repo root (the dir containing the social-sciences shard)."""
    candidates = []
    try:
        # artifacts/ -> SOC-20238/ -> solutions/ -> submissions/ -> root
        candidates.append(Path(__file__).resolve().parents[4])
    except Exception:
        pass
    candidates.append(Path.cwd())
    for cand in candidates:
        if (cand / SHARD_REL).is_file():
            return cand
    return None


def load_record():
    root = find_repo_root()
    if root is None:
        return None
    data = json.loads((root / SHARD_REL).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record exists", rec is not None, f"id={PROBLEM_ID}"):
        return
    check("record id", rec.get("id") == PROBLEM_ID, rec.get("id", ""))
    check("record title", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check(
        "publication year",
        rec.get("publication_year") == EXPECTED_YEAR,
        str(rec.get("publication_year")),
    )
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER, ver.get("tier", ""))
    check(
        "adapter is protocol_peer_review",
        ver.get("adapter") == EXPECTED_ADAPTER,
        ver.get("adapter", ""),
    )
    check(
        "verifier is pending",
        ver.get("verifier_repo") == EXPECTED_VERIFIER,
        ver.get("verifier_repo", ""),
    )
    check(
        "criteria exact text",
        ver.get("criteria") == EXPECTED_CRITERIA,
        ver.get("criteria", ""),
    )
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == EXPECTED_VERIFICATION_KEYS,
        f"keys={sorted(ver.keys())}",
    )
    haystack = f"{rec.get('statement', '')} {ver.get('criteria', '')}".lower()
    present_pinning = [t for t in PINNING_TERMS if t in haystack]
    check(
        "statement+criteria name no pinning term",
        present_pinning == [],
        f"present={present_pinning}",
    )
    present_subject = [t for t in SUBJECT_TERMS if t in haystack]
    check(
        "statement+criteria name no subject term",
        present_subject == [],
        f"present={present_subject}",
    )
    check(
        "entry flags community_audit_needed",
        rec.get("spec_audit") == EXPECTED_SPEC_AUDIT_FLAG,
        str(rec.get("spec_audit")),
    )
    sources = rec.get("sources") or [{}]
    check(
        "source URL is the DOI",
        (sources[0] or {}).get("url") == EXPECTED_SOURCE_URL,
        str((sources[0] or {}).get("url")),
    )


def norm_title(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def year_verdict(years):
    """Return (status, note): CONFIRMED / CONFIRMED_WITH_NOTE / FAILED."""
    if EXPECTED_YEAR in years:
        return "CONFIRMED", f"years={years}"
    if any(abs(y - EXPECTED_YEAR) == 1 for y in years):
        return "CONFIRMED_WITH_NOTE", f"years={years} (off-by-one print/online tolerated)"
    return "FAILED", f"years={years}"


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # --- Crossref ---
    crossref_url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(crossref_url).get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        ystatus, ynote = year_verdict(years)
        ok = title_ok and ystatus != "FAILED"
        if ok:
            confirmed += 1
            check("Crossref confirms DOI identity", True, f"title match; {ystatus}; {ynote}")
        else:
            failed += 1
            check("Crossref confirms DOI identity", False, f"title_ok={title_ok}; {ynote}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref (HTTP {e.code})")
        else:
            failed += 1
            check("Crossref confirms DOI identity", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref (error: {e})")

    # --- OpenAlex ---
    openalex_url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe="")
    try:
        work = fetch_json(openalex_url)
        title_ok = norm_title(work.get("title") or work.get("display_name") or "") == norm_title(EXPECTED_TITLE)
        years = [work["publication_year"]] if isinstance(work.get("publication_year"), int) else []
        ystatus, ynote = year_verdict(years)
        ok = title_ok and ystatus != "FAILED"
        if ok:
            confirmed += 1
            check(
                "OpenAlex confirms DOI identity",
                True,
                f"{work.get('id', '')} title match; {ystatus}; {ynote}",
            )
        else:
            failed += 1
            check("OpenAlex confirms DOI identity", False, f"title_ok={title_ok}; {ynote}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex (HTTP {e.code})")
        else:
            failed += 1
            check("OpenAlex confirms DOI identity", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex (error: {e})")

    check(
        "at least one provider confirms the source",
        confirmed >= 1,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")

    def two_stage_pass(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    # Flip 1: unstated pass bars. Same stage scores, opposite verdicts.
    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check(
        "SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
        two_stage_pass(scores, lenient),
    )
    check(
        "SYNTHETIC same scores fail strict bars (4/5, 3/4)",
        not two_stage_pass(scores, strict),
    )
    # Controls: extreme scores agree under both bar sets.
    check(
        "SYNTHETIC control (9/10, 9/10) passes both bar sets",
        two_stage_pass((Fraction(9, 10), Fraction(9, 10)), lenient)
        and two_stage_pass((Fraction(9, 10), Fraction(9, 10)), strict),
    )
    check(
        "SYNTHETIC control (0, 0) fails both bar sets",
        not two_stage_pass((Fraction(0), Fraction(0)), lenient)
        and not two_stage_pass((Fraction(0), Fraction(0)), strict),
    )

    # Flip 2: the "lab confirmation or expert review" disjunction.
    # Expert-only submission: screening done, no lab work, expert review done.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading", not lab_required)

    # Flip 3: unstated stage weighting swaps the ranking of two submissions.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(s, w):
        return (w[0] * s[0] + w[1] * s[1]) / (w[0] + w[1])

    w_screen = (Fraction(9), Fraction(1))
    w_lab = (Fraction(1), Fraction(9))
    check(
        "SYNTHETIC X beats Y under screening-heavy weighting (9,1): 41/50 > 1/2",
        weighted(x, w_screen) == Fraction(41, 50)
        and weighted(y, w_screen) == Fraction(1, 2)
        and weighted(x, w_screen) > weighted(y, w_screen),
    )
    check(
        "SYNTHETIC X loses to Y under lab-heavy weighting (1,9): 9/50 < 1/2",
        weighted(x, w_lab) == Fraction(9, 50)
        and weighted(y, w_lab) == Fraction(1, 2)
        and weighted(x, w_lab) < weighted(y, w_lab),
    )


def main(argv):
    offline = "--offline" in argv
    print(f"SOC-20238 spec-audit artifact ({'offline' if offline else 'live'} mode)")
    catalog_checks()
    if offline:
        synthetic_fixtures()
    else:
        live_checks()
    total = len(results)
    passed = sum(1 for _, ok, _ in results if ok)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
