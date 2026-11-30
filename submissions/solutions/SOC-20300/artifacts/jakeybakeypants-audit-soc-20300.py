#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20300.

SOC-20300 grades "Governance mechanisms enabling inter-organizational
adaptation: Lessons from grand challenge R&D programs" (2020,
DOI 10.1093/scipol/scaa003) as tier3_hybrid_lab / protocol_peer_review:
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review."

Live mode (default): verify the source identity (title + year) via the
Crossref and OpenAlex APIs. HTTP 429/404 from a provider is a SKIP;
at least one provider must confirm, and no provider may contradict.

Offline mode (--offline): check the catalog record itself (tier,
adapter, pending verifier, zero pinning keys, no pinning terms in
statement+criteria), then prove with labeled SYNTHETIC exact-fraction
fixtures that the criteria admit opposite verdicts for identical
submissions:
  1. unstated pass bars: stage scores (7/10, 3/5) pass lenient bars
     (1/2, 1/2) and fail strict bars (4/5, 3/4);
  2. unresolved disjunction: an expert-only submission (lab 0,
     expert 1) passes the "lab confirmation or expert review"
     OR-reading and fails a lab-required reading;
  3. unspecified stage weighting: X(9,1) vs Y(5,5) rank-flip
     (82 > 50 vs 18 < 50) across two equally literal weightings.

The fixtures are SYNTHETIC: they test the acceptance criteria as
written, not the paper's subject matter. No claim is made about
governance mechanisms or R&D programs.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0
on success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1093/scipol/scaa003"
EXPECTED_YEAR = 2020
TITLE_NEEDLE = "governance mechanisms"

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    if not ok:
        FAILURES.append(name)
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref — HTTP {e.code}")
            return None
        print(f"[FAIL] Crossref — HTTP {e.code}")
        FAILURES.append("crossref")
        return False
    except Exception as e:  # network errors etc.
        print(f"[SKIP] Crossref — {e}")
        return None
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    year = None
    for key in ("issued", "published", "published-print", "published-online", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    ok = TITLE_NEEDLE in title.lower() and year == EXPECTED_YEAR
    return check("Crossref title+year", ok, f"title={title!r} year={year}")


def live_openalex():
    url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex — HTTP {e.code}")
            return None
        print(f"[FAIL] OpenAlex — HTTP {e.code}")
        FAILURES.append("openalex")
        return False
    except Exception as e:
        print(f"[SKIP] OpenAlex — {e}")
        return None
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    ok = TITLE_NEEDLE in title.lower() and year == EXPECTED_YEAR
    return check("OpenAlex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")


def live():
    results = [live_crossref(), live_openalex()]
    confirmed = sum(1 for r in results if r is True)
    check("at least one provider confirms source identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


PINNING_KEYS = [
    "hypothesis", "metric", "dataset", "threshold", "pass_bar",
    "protocol", "sample_size", "effect_size", "tolerance",
    "control_group", "assay", "baseline", "weighting",
]

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group",
    "effect size", "tolerance", "baseline", "weighting",
]


def catalog_checks():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == "SOC-20300"), None)
    if not check("catalog record SOC-20300 found", rec is not None):
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          f"tier={ver.get('tier')}")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
          f"adapter={ver.get('adapter')}")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20300",
          f"verifier_repo={ver.get('verifier_repo')}")
    criteria = ver.get("criteria") or ""
    check("criteria demand two-stage validation",
          "Two-stage validation" in criteria, criteria)
    present = [k for k in PINNING_KEYS if k in ver]
    check("verification object has zero pinning keys", present == [],
          f"pinning keys present: {present}")
    text = ((rec.get("statement") or "") + " " + criteria).lower()
    named = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", named == [],
          f"pinning terms named: {named}")
    check("statement is boilerplate",
          "Peer-reviewed open frontier" in (rec.get("statement") or ""))
    check("status is open", rec.get("status") == "open", f"status={rec.get('status')}")
    src = ((rec.get("sources") or [{}])[0]).get("url", "")
    check("source is the audited DOI", src == f"https://doi.org/{DOI}", src)


def passes_bars(scores, bars):
    return all(s >= b for s, b in zip(scores, bars))


def synthetic_fixtures():
    print("SYNTHETIC fixtures (exact fractions; test the criteria as written, "
          "not the paper's subject matter):")

    # Fixture 1: unstated pass bars -> opposite verdicts.
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    candidate = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC candidate (7/10, 3/5) passes lenient bars (1/2, 1/2)",
          passes_bars(candidate, lenient))
    check("SYNTHETIC candidate (7/10, 3/5) fails strict bars (4/5, 3/4)",
          not passes_bars(candidate, strict))
    strong = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          passes_bars(strong, lenient) and passes_bars(strong, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not passes_bars(zero, lenient) and not passes_bars(zero, strict))

    # Fixture 2: unresolved "lab confirmation or expert review".
    def or_reading(lab, expert):
        return lab >= 1 or expert >= 1

    def lab_required_reading(lab, expert):
        return lab >= 1

    expert_only = (Fraction(0), Fraction(1))
    check("SYNTHETIC expert-only (lab 0, expert 1) passes OR-reading",
          or_reading(*expert_only))
    check("SYNTHETIC expert-only (lab 0, expert 1) fails lab-required reading",
          not lab_required_reading(*expert_only))
    lab_only = (Fraction(1), Fraction(0))
    check("SYNTHETIC control (lab 1, expert 0) passes both readings",
          or_reading(*lab_only) and lab_required_reading(*lab_only))
    check("SYNTHETIC control (lab 0, expert 0) fails both readings",
          not or_reading(*zero) and not lab_required_reading(*zero))

    # Fixture 3: unspecified stage weighting -> rank flip.
    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights))

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_screen = (Fraction(9, 10), Fraction(1, 10))
    w_confirm = (Fraction(1, 10), Fraction(9, 10))
    xs, ys = weighted(x, w_screen), weighted(y, w_screen)
    xc, yc = weighted(x, w_confirm), weighted(y, w_confirm)
    check("SYNTHETIC screening-heavy weights rank X above Y (82 > 50)",
          xs == Fraction(82, 10) and ys == Fraction(50, 10) and xs > ys,
          f"X={xs} Y={ys}")
    check("SYNTHETIC confirmation-heavy weights rank Y above X (18 < 50)",
          xc == Fraction(18, 10) and yc == Fraction(50, 10) and xc < yc,
          f"X={xc} Y={yc}")


def main():
    if "--offline" in sys.argv[1:]:
        catalog_checks()
        synthetic_fixtures()
    else:
        live()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} check(s) failed)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
