#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20458 (Unsolved Science).

SOC-20458 -- '"Grand Challenge" per il TEL: "Design Inspired Learning"' (2009).
The catalog grades this entry tier3_hybrid_lab / protocol_peer_review
("Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review") with verifier
verifiers/pending/soc-20458. This artifact demonstrates, from the catalog
record itself, that the entry pins no hypothesis, metric, dataset,
threshold, pass bar, protocol, or stage weighting, so the literal criteria
give opposite verdicts under different (unstated) bars.

Modes:
  (default)  Live source check. The catalog source is OpenAlex work
             W2275482304 with NO DOI on record, so the required live
             confirmation is the OpenAlex work record itself (exact title
             + year 2009). A Crossref title search is consulted only if
             OpenAlex is unreachable/rate-limited. HTTP 429/404/network
             errors are treated as SKIP; at least one provider must
             CONFIRM for OVERALL: PASS.
  --offline  Catalog checks against web/data/shards/social-sciences.json
             plus labeled SYNTHETIC exact-fraction fixtures proving the
             verdict flips. No network access.

Python 3.12 standard library only. Exit 0 on OVERALL: PASS, else 1.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

OPENALEX_WORK = "W2275482304"
OPENALEX_API = f"https://api.openalex.org/works/{OPENALEX_WORK}"
EXPECTED_TITLE = '"Grand Challenge" per il TEL: "Design Inspired Learning"'
EXPECTED_YEAR = 2009
HEADERS = {"User-Agent": "jakeybakeypants-audit/1.0 (unsolved-science spec audit)"}

results = []  # (status, label) with status in {"PASS", "FAIL", "SKIP"}


def record(status, label):
    results.append((status, label))
    print(f"[{status}] {label}")


def normalize_title(text):
    if not text:
        return ""
    for curly, straight in (("\u201c", '"'), ("\u201d", '"'),
                            ("\u2018", "'"), ("\u2019", "'")):
        text = text.replace(curly, straight)
    return " ".join(text.casefold().split())


def fetch_json(url):
    """Return parsed JSON, or None on any HTTP/network failure (SKIP)."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
            json.JSONDecodeError, OSError):
        return None


def check_openalex():
    data = fetch_json(OPENALEX_API)
    if data is None:
        record("SKIP", f"OpenAlex {OPENALEX_WORK}: unreachable/rate-limited")
        return False
    title_ok = normalize_title(data.get("title")) == normalize_title(EXPECTED_TITLE)
    year_ok = data.get("publication_year") == EXPECTED_YEAR
    if title_ok and year_ok:
        record("PASS", f"OpenAlex {OPENALEX_WORK}: exact title + year {EXPECTED_YEAR} "
                       f"CONFIRMED (doi={data.get('doi')}, cited_by={data.get('cited_by_count')})")
        return True
    record("FAIL", f"OpenAlex {OPENALEX_WORK}: title/year mismatch "
                   f"(title={data.get('title')!r}, year={data.get('publication_year')})")
    return False


def check_crossref_title_search():
    query = urllib.parse.quote(EXPECTED_TITLE)
    url = f"https://api.crossref.org/works?query.title={query}&rows=5"
    data = fetch_json(url)
    if data is None:
        record("SKIP", "Crossref title search: unreachable/rate-limited")
        return False
    items = (data.get("message") or {}).get("items") or []
    for item in items:
        titles = item.get("title") or []
        if titles and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE):
            years = []
            for key in ("published", "published-print", "published-online", "issued"):
                parts = ((item.get(key) or {}).get("date-parts") or [[None]])[0]
                if parts and parts[0]:
                    years.append(parts[0])
            if EXPECTED_YEAR in years:
                record("PASS", f"Crossref title search: exact title + year {EXPECTED_YEAR} CONFIRMED")
                return True
    record("SKIP", "Crossref title search: no exact-title record (no DOI on record)")
    return False


def live_mode():
    confirmed = check_openalex()
    if not confirmed and not any(s == "FAIL" for s, _ in results):
        # OpenAlex skipped (429/network): fall back to Crossref title search.
        confirmed = check_crossref_title_search()
    fails = sum(1 for s, _ in results if s == "FAIL")
    total = len(results)
    if confirmed and fails == 0:
        print(f"OVERALL: PASS (confirmed=1, skipped={total - 1}, failed=0)")
        return 0
    print("OVERALL: FAIL (no provider confirmed the source identity)")
    return 1


def offline_mode():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else (
        data.get("problems") or data.get("items") or [])
    entry = next((it for it in items if it.get("id") == "SOC-20458"), None)

    record("PASS" if entry is not None else "FAIL", "catalog record SOC-20458 exists")
    if entry is None:
        print("OVERALL: FAIL (record missing)")
        return 1

    ver = entry.get("verification") or {}
    record("PASS" if ver.get("tier") == "tier3_hybrid_lab" else "FAIL",
           f"tier is tier3_hybrid_lab (got {ver.get('tier')!r})")
    record("PASS" if ver.get("adapter") == "protocol_peer_review" else "FAIL",
           f"adapter is protocol_peer_review (got {ver.get('adapter')!r})")
    record("PASS" if ver.get("verifier_repo") == "verifiers/pending/soc-20458" else "FAIL",
           f"verifier still pending (got {ver.get('verifier_repo')!r})")
    record("PASS" if entry.get("spec_audit") == "community_audit_needed" else "FAIL",
           "entry itself flags spec_audit: community_audit_needed")
    record("PASS" if entry.get("publication_year") == EXPECTED_YEAR else "FAIL",
           f"catalog year is {EXPECTED_YEAR}")
    src_urls = [s.get("url", "") for s in entry.get("sources") or []]
    record("PASS" if any(OPENALEX_WORK in u for u in src_urls) else "FAIL",
           "catalog source is OpenAlex W2275482304 (no DOI on record)")

    pinning_keys = {"hypothesis", "metric", "dataset", "threshold", "pass_bar",
                    "protocol", "sample_size", "stage_weighting", "baseline",
                    "seed", "endpoint", "tolerance"}
    present_keys = pinning_keys & set(ver.keys())
    record("PASS" if not present_keys else "FAIL",
           f"verification object has zero pinning keys (present={sorted(present_keys)})")

    text = f"{entry.get('statement', '')} {ver.get('criteria', '')}".casefold()
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar",
                     "protocol", "sample size", "assay", "control group",
                     "effect size", "tolerance", "weighting", "baseline",
                     "seed", "endpoint", "significance", "measurement",
                     "replication", "intervention", "outcome measure"]
    present_terms = [t for t in pinning_terms if t in text]
    record("PASS" if not present_terms else "FAIL",
           f"statement+criteria name no pinning term (present={present_terms})")

    subject_terms = ["design inspired learning", "technology-enhanced learning",
                     "grand challenge", "tel"]
    present_subject = [t for t in subject_terms
                       if t != "tel" and t in text]
    record("PASS" if not present_subject else "FAIL",
           f"statement+criteria name no subject term (present={present_subject})")

    # ---- SYNTHETIC fixtures (exact fractions; illustrative, not data) ----
    def passes_two_stage(screen, stage2, bar_screen, bar_stage2):
        return screen >= bar_screen and stage2 >= bar_stage2

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s, t = Fraction(7, 10), Fraction(3, 5)
    record("PASS" if passes_two_stage(s, t, *lenient) else "FAIL",
           "SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)")
    record("PASS" if not passes_two_stage(s, t, *strict) else "FAIL",
           "SYNTHETIC: same scores fail strict bars (4/5, 3/4) -> opposite verdict")

    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    record("PASS" if passes_two_stage(*hi, *lenient) and passes_two_stage(*hi, *strict) else "FAIL",
           "SYNTHETIC control: (9/10, 9/10) passes both bar sets")
    record("PASS" if not passes_two_stage(*lo, *lenient) and not passes_two_stage(*lo, *strict) else "FAIL",
           "SYNTHETIC control: (0, 0) fails both bar sets")

    # Disjunction: "lab confirmation OR expert review" vs lab-required reading.
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_reading = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    record("PASS" if or_reading else "FAIL",
           "SYNTHETIC: expert-only submission (screen=1, lab=0, expert=1) passes OR-reading")
    record("PASS" if not lab_reading else "FAIL",
           "SYNTHETIC: same submission fails lab-required reading -> opposite verdict")

    # Stage-weighting rank flip.
    def weighted(x, y, wx, wy):
        return wx * x + wy * y

    x = (9, 1)
    y = (5, 5)
    w1 = (weighted(*x, 9, 1), weighted(*y, 9, 1))   # (82, 50)
    w2 = (weighted(*x, 1, 9), weighted(*y, 1, 9))   # (18, 50)
    record("PASS" if w1[0] > w1[1] else "FAIL",
           f"SYNTHETIC: weights (9,1): X={w1[0]} > Y={w1[1]}")
    record("PASS" if w2[0] < w2[1] else "FAIL",
           f"SYNTHETIC: weights (1,9): X={w2[0]} < Y={w2[1]} -> rank flip")

    fails = sum(1 for s_, _ in results if s_ == "FAIL")
    total = len(results)
    if fails == 0:
        print(f"OVERALL: PASS ({total}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({fails} of {total} checks failed)")
    return 1


def main(argv):
    if "--offline" in argv:
        return offline_mode()
    return live_mode()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
