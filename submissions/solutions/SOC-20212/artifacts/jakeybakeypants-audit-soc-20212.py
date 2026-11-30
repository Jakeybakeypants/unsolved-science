#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20212 (Unsolved Science).

Target: "Grand challenge for movement science and sport psychology: embracing
the social-cognitive-affective-motor nature of motor behavior" (Frontiers in
Psychology, 2010; DOI 10.3389/fpsyg.2010.00042).

The catalog grades this editorial/agenda piece as `tier3_hybrid_lab` with
criteria "Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", verifier
`verifiers/pending/soc-20212`, a boilerplate statement, and no pinned
hypothesis, metric, dataset, protocol, or pass bar. This artifact:

  * live mode (default): verifies the paper's identity (title + year) against
    Crossref and OpenAlex. At least one provider must confirm; 404/429 from
    the other is treated as SKIP.
  * --offline mode: checks the catalog entry itself and runs exact,
    deterministic fixtures (labeled SYNTHETIC) showing that one and the same
    submission receives opposite verdicts under readings the written criteria
    do not distinguish.

Python 3.12 standard library only. No claim about movement science or sport
psychology is made; the fixtures are synthetic and demonstrate only that the
acceptance criteria are under-determined as written.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20212"
DOI = "10.3389/fpsyg.2010.00042"
EXPECTED_TITLE = (
    "Grand challenge for movement science and sport psychology: embracing "
    "the social-cognitive-affective-motor nature of motor behavior"
)
EXPECTED_YEAR = 2010
SHARD = "web/data/shards/social-sciences.json"

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"


def normalize_title(text):
    text = text.lower()
    for dash in ("‐", "‑", "‒", "–", "—", "―", "-"):
        text = text.replace(dash, " ")
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return " ".join(text.split())


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    url = "https://api.crossref.org/works/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return ("SKIP", f"Crossref HTTP {exc.code}")
        return ("FAIL", f"Crossref HTTP {exc.code}")
    except Exception as exc:  # network errors etc.
        return ("SKIP", f"Crossref unreachable: {exc}")
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    year = None
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    year_ok = year == EXPECTED_YEAR
    if title_ok and year_ok:
        return ("PASS", f"Crossref title+year {year}")
    return ("FAIL", f"Crossref title={title!r} year={year}")


def check_openalex():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return ("SKIP", f"OpenAlex HTTP {exc.code}")
        return ("FAIL", f"OpenAlex HTTP {exc.code}")
    except Exception as exc:
        return ("SKIP", f"OpenAlex unreachable: {exc}")
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    work_id = (data.get("id") or "").rsplit("/", 1)[-1]
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    year_ok = year == EXPECTED_YEAR
    if title_ok and year_ok:
        return ("PASS", f"OpenAlex {work_id} title+year {year}")
    return ("FAIL", f"OpenAlex {work_id} title={title!r} year={year}")


def live_check():
    results = [check_crossref(), check_openalex()]
    for status, detail in results:
        print(f"  [{status}] {detail}")
    passes = [r for r in results if r[0] == "PASS"]
    fails = [r for r in results if r[0] == "FAIL"]
    ok = bool(passes) and not fails
    print(f"  live identity check: {'PASS' if ok else 'FAIL'} "
          f"({len(passes)} confirmed, {len(fails)} failed, "
          f"{len(results) - len(passes) - len(fails)} skipped)")
    return ok


def load_catalog_entry():
    here = Path(__file__).resolve()
    candidates = []
    for parent in [here.parent, *here.parents]:
        candidates.append(parent / SHARD)
    candidates.append(Path.cwd() / SHARD)
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
            raise SystemExit(f"{PROBLEM_ID} not found in {path}")
    raise SystemExit(f"catalog shard {SHARD} not found near artifact")


PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "protocol", "threshold", "pass_bar",
    "assay", "tolerance", "baseline", "seed", "outcome_measure",
}
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "protocol", "threshold", "pass bar",
    "assay", "tolerance", "baseline", "sample size", "effect size",
    "motor behavior", "sport psychology", "movement science",
]


def catalog_checks(entry):
    checks = []
    ver = entry.get("verification") or {}
    checks.append(("tier is tier3_hybrid_lab",
                   ver.get("tier") == "tier3_hybrid_lab"))
    checks.append(("adapter is protocol_peer_review",
                   ver.get("adapter") == "protocol_peer_review"))
    checks.append(("verifier is pending",
                   (ver.get("verifier_repo") or "").startswith("verifiers/pending/")))
    checks.append(("criteria demand two-stage lab validation",
                   "lab confirmation" in (ver.get("criteria") or "")))
    checks.append(("verification object has zero pinning keys",
                   not (set(ver) & PINNING_KEYS)))
    statement = (entry.get("statement") or "")
    checks.append(("statement is boilerplate 'Peer-reviewed open frontier'",
                   statement.startswith("Peer-reviewed open frontier")))
    text = (statement + " " + (ver.get("criteria") or "")).lower()
    checks.append(("statement+criteria name no pinning term",
                   not any(term in text for term in PINNING_TERMS)))
    checks.append(("catalog title matches expected paper title",
                   normalize_title(entry.get("title") or "")
                   == normalize_title(EXPECTED_TITLE)))
    checks.append(("catalog year is 2010",
                   entry.get("publication_year") == EXPECTED_YEAR))
    return checks


def stage_verdict(screening, lab, screen_bar, lab_bar):
    return screening >= screen_bar and lab >= lab_bar


def synthetic_fixtures():
    """Exact fixtures; every value below is SYNTHETIC and labeled as such."""
    results = []

    # Fixture 1 (SYNTHETIC): one submission, two unstated pass bars.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = stage_verdict(screening, lab, Fraction(1, 2), Fraction(1, 2))
    strict = stage_verdict(screening, lab, Fraction(4, 5), Fraction(3, 4))
    hi = stage_verdict(Fraction(9, 10), Fraction(9, 10),
                       Fraction(4, 5), Fraction(3, 4))
    zero = stage_verdict(Fraction(0), Fraction(0),
                         Fraction(1, 2), Fraction(1, 2))
    results.append((
        "SYNTHETIC fixture 1: scores (7/10, 3/5) pass lenient bars (1/2, 1/2) "
        "but fail strict bars (4/5, 3/4); controls (9/10, 9/10) pass both and "
        "(0, 0) fails both",
        lenient and not strict and hi and not zero,
    ))

    # Fixture 2 (SYNTHETIC): the 'or' in the criteria is unresolved.
    lab_score, expert_score = Fraction(0), Fraction(1)
    or_reading = lab_score >= Fraction(1, 2) or expert_score >= Fraction(1, 2)
    lab_required = lab_score >= Fraction(1, 2)
    results.append((
        "SYNTHETIC fixture 2: expert-only submission (lab 0, expert 1) passes "
        "the OR-reading of 'lab confirmation or expert review' but fails the "
        "lab-required reading",
        or_reading and not lab_required,
    ))

    # Fixture 3 (SYNTHETIC): rank flips under unspecified stage weighting.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(pair, w_screen):
        return w_screen * pair[0] + (1 - w_screen) * pair[1]

    w_a = weighted(x, Fraction(9, 10))   # 82/10 = 8.2  -> scaled below
    w_b = weighted(y, Fraction(9, 10))
    w_c = weighted(x, Fraction(1, 10))
    w_d = weighted(y, Fraction(1, 10))
    flip = (w_a > w_b) and (w_c < w_d)
    results.append((
        "SYNTHETIC fixture 3: X(9,1) beats Y(5,5) under screen-heavy weighting "
        "(82>50 scaled) but loses under lab-heavy weighting (18<50 scaled)",
        flip and w_a * 10 == 82 and w_b * 10 == 50
        and w_c * 10 == 18 and w_d * 10 == 50,
    ))
    return results


def offline_check():
    entry = load_catalog_entry()
    ok = True
    for name, passed in catalog_checks(entry):
        print(f"  [{'PASS' if passed else 'FAIL'}] catalog: {name}")
        ok = ok and passed
    for name, passed in synthetic_fixtures():
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}")
        ok = ok and passed
    print(f"  offline exact test: {'PASS' if ok else 'FAIL'}")
    return ok


def main(argv):
    offline = "--offline" in argv
    print(f"SOC-20212 spec-audit artifact ({'offline' if offline else 'live'} mode)")
    print(f"  target DOI: {DOI}")
    ok = offline_check() if offline else live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
