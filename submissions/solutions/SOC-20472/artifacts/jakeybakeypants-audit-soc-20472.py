#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20472 (Unsolved Science).

SOC-20472 - "GRAND CHALLENGE No. 4: CURRICULUM DESIGN - Curriculum Matters:
Case Studies from Canada and the UK" (2020). The catalog source is the
OpenAlex work W3084271305; there is no DOI on record for this source.

The catalog grades the entry tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review.", but the entry
names no hypothesis, metric, dataset, threshold, pass bar, or protocol, and
its verifier is unimplemented (verifiers/pending/soc-20472). This artifact
demonstrates that the acceptance criteria as written admit opposite verdicts.

Modes:
  live (default): catalog checks + live source-identity check against the
    OpenAlex work endpoint (required confirmation, since there is no DOI),
    with a Crossref title-search fallback. A 429 / transient error from a
    provider is treated as SKIP; overall PASS requires >= 1 provider to
    confirm the exact title + year and no provider to contradict them.
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
    proving opposite verdicts under unstated bars (no network).

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20472"
EXPECTED_TITLE = (
    "GRAND CHALLENGE No. 4: CURRICULUM DESIGN \u2013 "
    "Curriculum Matters: Case Studies from Canada and the UK"
)
EXPECTED_YEAR = 2020
OPENALEX_WORK = "W3084271305"
OPENALEX_API = f"https://api.openalex.org/works/{OPENALEX_WORK}"
OPENALEX_URL = f"https://openalex.org/{OPENALEX_WORK}"
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20472"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
# Terms whose presence in statement+criteria would pin the acceptance bar.
PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "data set", "threshold",
    "pass bar", "pass mark", "protocol", "sample size", "measurement",
    "control group", "control condition", "effect size", "tolerance",
    "baseline", "endpoint", "significance", "intervention",
    "outcome measure", "stage weighting", "weighting", "assay", "seed",
]

CHECKS = []  # (name, ok, detail)


def record(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return ok


def normalize_title(text):
    text = (text or "").casefold()
    for dash in ("\u2013", "\u2014", "\u2212", "\u2010", "\u2011"):
        text = text.replace(dash, "-")
    return " ".join(text.split())


def find_shard():
    here = Path(__file__).resolve()
    candidates = []
    try:
        candidates.append(
            here.parents[4] / "web/data/shards/social-sciences.json"
        )
    except IndexError:
        pass
    candidates.append(Path.cwd() / "web/data/shards/social-sciences.json")
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        record("catalog shard located", False, "social-sciences.json not found")
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", [])
    )
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    record(f"catalog record {PROBLEM_ID} present", False, "not found in shard")
    return None


def catalog_checks(rec):
    ok = True
    ok &= record(
        "catalog id", rec.get("id") == PROBLEM_ID, f"id={rec.get('id')!r}"
    )
    ok &= record(
        "catalog title",
        normalize_title(rec.get("title")) == normalize_title(EXPECTED_TITLE),
        f"title={rec.get('title')!r}",
    )
    ok &= record(
        "catalog publication_year",
        rec.get("publication_year") == EXPECTED_YEAR,
        f"publication_year={rec.get('publication_year')!r}",
    )
    ok &= record(
        "catalog status open", rec.get("status") == "open",
        f"status={rec.get('status')!r}",
    )
    ok &= record(
        "catalog flags spec_audit needed",
        rec.get("spec_audit") == "community_audit_needed",
        f"spec_audit={rec.get('spec_audit')!r}",
    )
    ver = rec.get("verification") or {}
    ok &= record(
        "verification tier", ver.get("tier") == EXPECTED_TIER,
        f"tier={ver.get('tier')!r}",
    )
    ok &= record(
        "verification adapter", ver.get("adapter") == EXPECTED_ADAPTER,
        f"adapter={ver.get('adapter')!r}",
    )
    ok &= record(
        "verifier pending (unimplemented)",
        ver.get("verifier_repo") == EXPECTED_VERIFIER,
        f"verifier_repo={ver.get('verifier_repo')!r}",
    )
    ok &= record(
        "criteria text (two-stage, lab-or-expert disjunction)",
        ver.get("criteria") == EXPECTED_CRITERIA,
        f"criteria={ver.get('criteria')!r}",
    )
    pinning_keys = set(ver) - {
        "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
    }
    ok &= record(
        "verification object has zero pinning keys",
        pinning_keys == set(),
        f"extra keys={sorted(pinning_keys)}",
    )
    text = normalize_title(
        (rec.get("statement") or "") + " " + (ver.get("criteria") or "")
    )
    present = [t for t in PINNING_TERMS if t in text]
    ok &= record(
        "statement+criteria name no pinning terms",
        present == [],
        f"present={present}",
    )
    sources = rec.get("sources") or []
    urls = [s.get("url", "") for s in sources]
    ok &= record(
        "source is OpenAlex work (no DOI)",
        urls == [OPENALEX_URL],
        f"sources={urls}",
    )
    return ok


def http_get_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 (Python 3.12)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_openalex():
    """Return 'confirmed' | 'skipped' | 'failed'."""
    try:
        data = http_get_json(OPENALEX_API)
    except urllib.error.HTTPError as exc:
        print(f"[SKIP] OpenAlex {OPENALEX_API} -> HTTP {exc.code}")
        return "skipped"
    except Exception as exc:  # network error, timeout, bad JSON
        print(f"[SKIP] OpenAlex {OPENALEX_API} -> {exc!r}")
        return "skipped"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    doi = data.get("doi")
    print(
        f"OpenAlex: title={title!r} year={year!r} doi={doi!r} "
        f"id={data.get('id')!r}"
    )
    if normalize_title(title) == normalize_title(EXPECTED_TITLE) \
            and year == EXPECTED_YEAR:
        print("[PASS] OpenAlex exact title + year CONFIRMED")
        return "confirmed"
    print("[FAIL] OpenAlex title/year mismatch")
    return "failed"


def check_crossref_title_search():
    """Fallback: exact-title match in a Crossref title search.

    Return 'confirmed' | 'skipped'. A non-match is only a SKIP here (the
    source has no DOI, so Crossref is not expected to hold it); it never
    counts as a failure.
    """
    query = urllib.parse.urlencode({
        "query.title": EXPECTED_TITLE.replace("\u2013", "-"),
        "rows": "5",
    })
    url = f"https://api.crossref.org/works?{query}"
    try:
        data = http_get_json(url)
    except urllib.error.HTTPError as exc:
        print(f"[SKIP] Crossref title search -> HTTP {exc.code}")
        return "skipped"
    except Exception as exc:
        print(f"[SKIP] Crossref title search -> {exc!r}")
        return "skipped"
    items = data.get("message", {}).get("items", [])
    for item in items:
        titles = item.get("title") or []
        for title in titles:
            if normalize_title(title) == normalize_title(EXPECTED_TITLE):
                print(
                    f"[PASS] Crossref title search CONFIRMED "
                    f"(DOI {item.get('DOI')!r})"
                )
                return "confirmed"
    print(
        f"[SKIP] Crossref title search: no exact-title match among "
        f"{len(items)} result(s) (expected: source has no DOI)"
    )
    return "skipped"


def live_checks():
    results = [check_openalex(), check_crossref_title_search()]
    confirmed = results.count("confirmed")
    skipped = results.count("skipped")
    failed = results.count("failed")
    print(
        f"Live source check: confirmed={confirmed} skipped={skipped} "
        f"failed={failed}"
    )
    return record(
        "live source identity (>=1 provider confirms, none contradict)",
        confirmed >= 1 and failed == 0,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


def offline_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (not real data).

    They model only the decision structure of the written criteria:
    a submission has stage-1 (screening) and stage-2 (lab/expert) scores;
    the entry states no pass bars, no route for stage 2, and no weighting.
    """
    ok = True
    print("--- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---")

    def passes(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # One submission, opposite verdicts under two unstated bar pairs.
    sub = (Fraction(7, 10), Fraction(3, 5))
    ok &= record(
        "SYNTHETIC (7/10, 3/5) passes lenient bars (1/2, 1/2)",
        passes(sub, lenient),
    )
    ok &= record(
        "SYNTHETIC (7/10, 3/5) fails strict bars (4/5, 3/4) -- opposite verdict",
        not passes(sub, strict),
    )

    # Controls: extreme submissions agree under both bar pairs.
    high = (Fraction(9, 10), Fraction(9, 10))
    ok &= record(
        "SYNTHETIC control (9/10, 9/10) passes both bar pairs",
        passes(high, lenient) and passes(high, strict),
    )
    zero = (Fraction(0), Fraction(0))
    ok &= record(
        "SYNTHETIC control (0, 0) fails both bar pairs",
        not passes(zero, lenient) and not passes(zero, strict),
    )

    # Unresolved disjunction: expert-only submission.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2)
                                                 or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    ok &= record(
        "SYNTHETIC expert-only (screening 1, lab 0, expert 1) passes "
        "'or expert review' reading",
        or_reading,
    )
    ok &= record(
        "SYNTHETIC expert-only fails lab-required reading -- opposite verdict",
        not lab_required,
    )

    # Unstated stage weighting flips the ranking of two submissions.
    x = (Fraction(9), Fraction(1))   # strong screening, weak stage 2
    y = (Fraction(5), Fraction(5))   # balanced
    w_screen = (Fraction(9), Fraction(1))
    w_stage2 = (Fraction(1), Fraction(9))

    def total(scores, weights):
        return sum(s * w for s, w in zip(scores, weights))

    x_screen, y_screen = total(x, w_screen), total(y, w_screen)
    x_stage2, y_stage2 = total(x, w_stage2), total(y, w_stage2)
    ok &= record(
        "SYNTHETIC rank flip: X>Y under screening-heavy weights "
        f"({x_screen}>{y_screen})",
        x_screen > y_screen,
    )
    ok &= record(
        "SYNTHETIC rank flip: X<Y under stage-2-heavy weights "
        f"({x_stage2}<{y_stage2}) -- opposite ranking",
        x_stage2 < y_stage2,
    )
    return ok


def main(argv):
    offline = "--offline" in argv
    rec = load_record()
    if rec is None:
        print("OVERALL: FAIL")
        return 1
    ok = catalog_checks(rec)
    if offline:
        ok = offline_fixtures() and ok
    else:
        ok = live_checks() and ok
        ok = offline_fixtures() and ok
    passed = sum(1 for _, good, _ in CHECKS if good)
    total = len(CHECKS)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks passed)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
