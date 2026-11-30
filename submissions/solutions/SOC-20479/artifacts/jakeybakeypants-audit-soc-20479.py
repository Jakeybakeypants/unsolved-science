#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20479 (Unsolved Science).

Target paper (source): "Two Wrongs Do Not Make a Right: Sacrificing the Needs
of Gifted Students Does Not Solve Society's Unsolved Problems" (2003),
DOI 10.4219/jeg-2003-307.

The catalog entry grades this education paper as tier3_hybrid_lab, demanding
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review", but the entry pins no
hypothesis, metric, dataset, pass bar, protocol, or stage weighting, and its
verifier is still pending.  This artifact:

  * live mode (default): verifies the DOI's identity (title + year) against
    Crossref and OpenAlex; requires >=1 provider to confirm; HTTP 429/404
    and network errors are treated as SKIP, not failure.
  * --offline mode: checks the catalog record itself (tier, adapter,
    verifier, criteria, statement) and demonstrates with labeled SYNTHETIC
    exact-fraction fixtures that the literal criteria give opposite verdicts
    under different unstated bars (lenient vs strict pass bars, the
    lab-vs-expert-review OR-reading, and stage weighting).

Python 3.12 standard library only.  Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.4219/jeg-2003-307"
PROBLEM_ID = "SOC-20479"
EXPECTED_TITLE = (
    "Two Wrongs Do Not Make a Right: Sacrificing the Needs of Gifted "
    "Students Does Not Solve Society's Unsolved Problems"
)
EXPECTED_YEAR = 2003
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20479"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
EXPECTED_STATEMENT = (
    "Peer-reviewed open frontier (2003, 47 citations) in Psychology "
    "› Educational Psychology. Ready for anti-loophole formalization, "
    "benchmarking, or verifiable breakthroughs."
)

# Terms that would pin the entry to a testable claim.  The audit expects
# none of them to appear in the entry's statement or criteria.
PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
# Subject-matter terms from the paper's own title.  The audit expects none
# of them in the statement/criteria either (the entry never names its
# subject beyond the field label).
SUBJECT_TERMS = [
    "gifted", "students", "sacrific", "society", "unsolved problems",
    "needs of", "two wrongs",
]

CHECKS = []  # list of (name, ok_or_None, detail); None == SKIP


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    if ok is None:
        status = "SKIP"
    elif ok:
        status = "PASS"
    else:
        status = "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(t):
    return " ".join(
        "".join(ch if (ch.isalnum() or ch.isspace()) else " " for ch in t.lower()).split()
    )


def fetch_json(url):
    """Return (status, payload). status: 'ok', 'skip' (429/404/network), 'error'."""
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "skip", f"HTTP {e.code}"
        return "error", f"HTTP {e.code}"
    except Exception as e:  # network failure etc. -> treat as SKIP
        return "skip", f"{type(e).__name__}: {e}"


def live_checks():
    confirmed = 0
    # Crossref
    status, payload = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status == "ok":
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        years = set()
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.add(parts[0])
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        check("crossref title match", title_ok, f"title={titles[0]!r}" if titles else "no title")
        check("crossref year match", year_ok, f"years={sorted(years)}")
        if title_ok and year_ok:
            confirmed += 1
    else:
        check("crossref lookup", None, str(payload))
    # OpenAlex
    status, payload = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
    if status == "ok":
        title = payload.get("title") or payload.get("display_name") or ""
        year = payload.get("publication_year")
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        check("openalex title match", title_ok, f"title={title!r} id={payload.get('id')}")
        check("openalex year match", year_ok, f"year={year}")
        if title_ok and year_ok:
            confirmed += 1
    else:
        check("openalex lookup", None, str(payload))
    check("at least one provider confirms DOI identity", confirmed >= 1,
          f"confirmed={confirmed}")


def find_record():
    here = Path(__file__).resolve()
    candidates = []
    # submissions/solutions/SOC-20479/artifacts/<this file> -> repo root
    candidates.append(here.parents[4] / "web" / "data" / "shards" / "social-sciences.json")
    candidates.append(Path.cwd() / "web" / "data" / "shards" / "social-sciences.json")
    for cand in candidates:
        if cand.is_file():
            data = json.loads(cand.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_checks():
    rec = find_record()
    if rec is None:
        check("catalog record readable", None, "shard not found next to artifact; skipped")
    else:
        ver = rec.get("verification") or {}
        check("catalog title matches", rec.get("title") == EXPECTED_TITLE,
              f"title={rec.get('title')!r}")
        check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR,
              f"year={rec.get('publication_year')}")
        check("catalog tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER,
              f"tier={ver.get('tier')!r}")
        check("catalog adapter is protocol_peer_review", ver.get("adapter") == EXPECTED_ADAPTER,
              f"adapter={ver.get('adapter')!r}")
        check("catalog verifier is pending", ver.get("verifier_repo") == EXPECTED_VERIFIER,
              f"verifier_repo={ver.get('verifier_repo')!r}")
        check("catalog criteria text matches", ver.get("criteria") == EXPECTED_CRITERIA,
              f"criteria={ver.get('criteria')!r}")
        check("catalog statement is boilerplate (no paper-specific content)",
              rec.get("statement") == EXPECTED_STATEMENT,
              f"statement={rec.get('statement')!r}")
        check("catalog flags community audit needed",
              rec.get("spec_audit") == "community_audit_needed",
              f"spec_audit={rec.get('spec_audit')!r}")
        pinning_keys = [k for k in ver if k not in
                        ("adapter", "compute_runs_on", "criteria", "tier", "verifier_repo")]
        check("verification object has zero pinning keys", pinning_keys == [],
              f"pinning_keys={pinning_keys}")
        text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
        present = [t for t in PINNING_TERMS if t in text]
        check("statement+criteria name no pinning term", present == [],
              f"present={present}")
        present_subj = [t for t in SUBJECT_TERMS if t in text]
        check("statement+criteria name no subject term", present_subj == [],
              f"present={present_subj}")

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic; these are
    # invented scores demonstrating that the literal criteria are
    # underdetermined, not measurements of anything real). ----
    print("SYNTHETIC fixtures (invented exact-fraction scores; not real data):")

    def two_stage(screening, lab, expert, bars, require_lab):
        """Literal reading: both stages must clear their bar; stage 2 is
        'lab confirmation or expert review' unless require_lab."""
        s_ok = screening >= bars[0]
        stage2 = (lab >= bars[1]) if require_lab else (lab >= bars[1] or expert >= bars[1])
        return s_ok and stage2

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    # A submission scoring (7/10, 3/5) passes lenient bars, fails strict bars.
    s, l, e = Fraction(7, 10), Fraction(3, 5), Fraction(0)
    check("SYNTHETIC (7/10,3/5) passes lenient bars (1/2,1/2)",
          two_stage(s, l, e, lenient, True) is True)
    check("SYNTHETIC (7/10,3/5) fails strict bars (4/5,3/4)",
          two_stage(s, l, e, strict, True) is False)
    # Controls: (9/10,9/10) passes both; (0,0) fails both.
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(0), lenient, True)
          and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(0), strict, True))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0), Fraction(0), lenient, True)
          and not two_stage(Fraction(0), Fraction(0), Fraction(0), strict, True))
    # Expert-only submission: passes the OR-reading, fails lab-required reading.
    s2, l2, e2 = Fraction(1), Fraction(0), Fraction(1)
    check("SYNTHETIC expert-only passes OR-reading of stage 2",
          two_stage(s2, l2, e2, lenient, False) is True)
    check("SYNTHETIC expert-only fails lab-required reading of stage 2",
          two_stage(s2, l2, e2, lenient, True) is False)
    # Stage-weighting rank flip: X(9/10,1/10) vs Y(1/2,1/2).
    def weighted(a, b, wa, wb):
        return (wa * a + wb * b) / (wa + wb)
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    x_w1 = weighted(x[0], x[1], 9, 1)
    y_w1 = weighted(y[0], y[1], 9, 1)
    x_w2 = weighted(x[0], x[1], 1, 9)
    y_w2 = weighted(y[0], y[1], 1, 9)
    check("SYNTHETIC weighting (9,1): X=41/50 > Y=1/2",
          x_w1 == Fraction(41, 50) and y_w1 == Fraction(1, 2) and x_w1 > y_w1)
    check("SYNTHETIC weighting (1,9): X=9/50 < Y=1/2 (rank flip)",
          x_w2 == Fraction(9, 50) and y_w2 == Fraction(1, 2) and x_w2 < y_w2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog + synthetic-fixture checks only")
    args = ap.parse_args()
    if args.offline:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    passed = sum(1 for _, ok, _ in CHECKS if ok is True)
    failed = sum(1 for _, ok, _ in CHECKS if ok is False)
    skipped = sum(1 for _, ok, _ in CHECKS if ok is None)
    total = len(CHECKS)
    print(f"confirmed_pass={passed} skipped={skipped} failed={failed} total={total}")
    if failed == 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({failed} failing)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
