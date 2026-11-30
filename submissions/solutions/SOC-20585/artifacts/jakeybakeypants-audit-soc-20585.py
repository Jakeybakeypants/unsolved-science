#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20585 (Unsolved Science).

Target: catalog entry SOC-20585, "Open Questions in Scientific Consensus
Messaging Research" (2020), DOI 10.1080/17524032.2020.1776746.

The catalog grades this consensus-messaging literature review as
tier3_hybrid_lab / protocol_peer_review, demanding "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review." The entry pins no hypothesis, metric,
dataset, threshold, pass bar, protocol, or stage weighting, and its
verifier is verifiers/pending/soc-20585 (not implemented).

Modes:
  live (default): verify the DOI's identity (exact title + year) against
                  Crossref and OpenAlex. HTTP 429/404 or network errors
                  are SKIP; PASS requires >=1 provider to confirm and
                  zero failures.
  --offline:      check the catalog record itself (read from the repo
                  shard), then run labeled SYNTHETIC exact-fraction
                  fixtures proving the literal criteria give opposite
                  verdicts under unstated pass bars, an unresolved
                  lab-vs-expert-review disjunction, and unspecified
                  stage weighting.

Python 3.12 standard library only. No claim is made about the source
paper's subject matter; this audit is about the catalog entry only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1080/17524032.2020.1776746"
EXPECTED_TITLE = "Open Questions in Scientific Consensus Messaging Research"
EXPECTED_YEAR = 2020
PROBLEM_ID = "SOC-20585"

PASS = 0
FAIL = 1
SKIP = 2

results = []


def record(name, status, detail=""):
    results.append((name, status, detail))
    label = {PASS: "PASS", FAIL: "FAIL", SKIP: "SKIP"}[status]
    print(f"[{label}] {name}" + (f" -- {detail}" if detail else ""))


def http_json(url, timeout=30):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "muse-unsolved-science/1.0 "
            "(mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.load(resp)


def norm_title(t):
    return " ".join(str(t).lower().replace("\u2013", "-").replace("\u2014", "-").split())


def crossref_years(msg):
    years = set()
    for key in ("published", "published-print", "published-online",
                "issued", "created", "deposited"):
        node = msg.get(key)
        if isinstance(node, dict):
            parts = node.get("date-parts") or []
            for part in parts:
                if part:
                    years.add(part[0])
        elif isinstance(node, str) and len(node) >= 4 and node[:4].isdigit():
            years.add(int(node[:4]))
    return years


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # --- Crossref ---
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        status, data = http_json(url)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years or any(
            abs(y - EXPECTED_YEAR) <= 1 for y in years
        )
        if title_ok and year_ok:
            record("crossref identity", PASS,
                   f"exact title match, years {sorted(years)}")
            confirmed += 1
        else:
            record("crossref identity", FAIL,
                   f"title_ok={title_ok} years={sorted(years)}")
            failed += 1
    except urllib.error.HTTPError as e:
        record("crossref identity", SKIP, f"HTTP {e.code}")
        skipped += 1
    except Exception as e:  # network, parse, etc.
        record("crossref identity", SKIP, f"{type(e).__name__}: {e}")
        skipped += 1

    # --- OpenAlex ---
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        status, data = http_json(url)
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR or (
            isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        )
        if title_ok and year_ok:
            record("openalex identity", PASS,
                   f"exact title match, year {year}, {data.get('id')}")
            confirmed += 1
        else:
            record("openalex identity", FAIL,
                   f"title={title!r} year={year!r}")
            failed += 1
    except urllib.error.HTTPError as e:
        record("openalex identity", SKIP, f"HTTP {e.code}")
        skipped += 1
    except Exception as e:
        record("openalex identity", SKIP, f"{type(e).__name__}: {e}")
        skipped += 1

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    ok = confirmed >= 1 and failed == 0
    return ok


def find_shard():
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web" / "data" / "shards" / "social-sciences.json",
        Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "data set", "threshold",
    "pass bar", "protocol", "sample size", "assay", "control group",
    "effect size", "tolerance", "stage weighting", "weighting", "baseline",
    "seed", "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population", "score", "criterion value", "target value",
]

SUBJECT_TERMS = [
    "consensus messaging", "scientific consensus", "message framing",
    "messaging", "persuasion",
]

EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)


def catalog_checks():
    shard = find_shard()
    if shard is None:
        record("catalog shard located", FAIL, "social-sciences.json not found")
        return False
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        record("catalog record present", FAIL, f"{PROBLEM_ID} not in shard")
        return False
    record("catalog record present", PASS, str(shard))

    ok = True
    ver = rec.get("verification") or {}

    def chk(name, cond, detail=""):
        nonlocal ok
        record(name, PASS if cond else FAIL, detail)
        ok = ok and cond

    chk("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
        str(ver.get("tier")))
    chk("adapter is protocol_peer_review",
        ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    chk("verifier is pending (not implemented)",
        ver.get("verifier_repo") == "verifiers/pending/soc-20585",
        str(ver.get("verifier_repo")))
    chk("criteria is the generic two-stage text",
        ver.get("criteria") == EXPECTED_CRITERIA,
        str(ver.get("criteria"))[:80])
    chk("verification object has zero pinning keys",
        set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria",
                            "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}")
    chk("entry flags spec_audit community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")))
    chk("title matches source paper",
        rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    chk("publication year 2020", rec.get("publication_year") == EXPECTED_YEAR,
        str(rec.get("publication_year")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    chk("source URL is the DOI", src == f"https://doi.org/{DOI}", src)

    text = ((rec.get("statement") or "") + " " +
            (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    chk("statement+criteria name no pinning term", present == [],
        f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    chk("statement+criteria name no subject term", present_subj == [],
        f"present={present_subj}")
    return ok


def two_stage_verdict(stage_scores, bars):
    """Literal two-stage reading: BOTH stages must clear their bar."""
    return all(s >= b for s, b in zip(stage_scores, bars))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (not measurements)."""
    print("--- SYNTHETIC fixtures (exact fractions, not real data) ---")
    ok = True

    def chk(name, cond, detail=""):
        nonlocal ok
        record(name, PASS if cond else FAIL, detail)
        ok = ok and cond

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    chk("SYNTHETIC candidate passes lenient bars",
        two_stage_verdict(cand, lenient) is True,
        f"scores={cand} bars={lenient}")
    chk("SYNTHETIC candidate fails strict bars (opposite verdict)",
        two_stage_verdict(cand, strict) is False,
        f"scores={cand} bars={strict}")

    strong = (Fraction(9, 10), Fraction(9, 10))
    chk("SYNTHETIC strong control passes both bar sets",
        two_stage_verdict(strong, lenient) and two_stage_verdict(strong, strict))
    empty = (Fraction(0), Fraction(0))
    chk("SYNTHETIC empty control fails both bar sets",
        not two_stage_verdict(empty, lenient)
        and not two_stage_verdict(empty, strict))

    # Unresolved disjunction: "lab confirmation OR expert review".
    expert_only = {"screening": Fraction(1), "lab": Fraction(0),
                   "expert": Fraction(1)}
    or_reading = (expert_only["screening"] >= lenient[0]
                  and (expert_only["lab"] >= lenient[1]
                       or expert_only["expert"] >= lenient[1]))
    lab_required = (expert_only["screening"] >= lenient[0]
                    and expert_only["lab"] >= lenient[1])
    chk("SYNTHETIC expert-only passes OR-reading", or_reading is True)
    chk("SYNTHETIC expert-only fails lab-required reading (flip)",
        lab_required is False)

    # Unspecified stage weighting: rank flip.
    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights)) / sum(weights)

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    w_screen = (Fraction(9), Fraction(1))
    w_lab = (Fraction(1), Fraction(9))
    chk("SYNTHETIC X beats Y under screening-heavy weighting",
        weighted(x, w_screen) > weighted(y, w_screen),
        f"X={weighted(x, w_screen)} Y={weighted(y, w_screen)}")
    chk("SYNTHETIC X loses to Y under lab-heavy weighting (rank flip)",
        weighted(x, w_lab) < weighted(y, w_lab),
        f"X={weighted(x, w_lab)} Y={weighted(y, w_lab)}")
    return ok


def main(argv):
    if "--offline" in argv:
        ok = catalog_checks() and synthetic_fixtures()
    else:
        ok = live_checks()
    n_pass = sum(1 for _, s, _ in results if s == PASS)
    n_fail = sum(1 for _, s, _ in results if s == FAIL)
    total = n_pass + n_fail
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({n_pass}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
