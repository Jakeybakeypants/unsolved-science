#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20344.

SOC-20344 catalogs "GRAND CHALLENGE No. 1: TRUTH AND RECONCILIATION
Archaeological Pedagogy, Indigenous Histories, and Reconciliation in
Canada" (2020, OpenAlex W3084410820) as tier3_hybrid_lab /
protocol_peer_review, demanding "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab
confirmation or expert review." The catalog statement is boilerplate,
the verifier is pending (verifiers/pending/soc-20344), and neither the
statement nor the criteria name a hypothesis, metric, dataset,
threshold, pass bar, or protocol.

Live mode: confirm the source identity via OpenAlex (title + year).
The work has no DOI, so Crossref is queried only if a DOI is present;
429/404 responses are treated as SKIP. At least one provider must
confirm.

Offline mode (--offline): re-check the catalog record itself and run
exact-arithmetic SYNTHETIC fixtures (fractions.Fraction) proving that
the unstated acceptance criteria admit opposite verdicts:
  1. The same two-stage scores pass lenient stage bars and fail
     strict stage bars (controls pass/fail both).
  2. An expert-review-only submission passes the "lab confirmation
     OR expert review" reading and fails a lab-required reading.
  3. Two candidate submissions swap rank under different unstated
     stage weightings.

The synthetic fixtures are labeled synthetic and demonstrate only
that the specification is ambiguous; they make no claim about
reconciliation pedagogy, Indigenous histories, or the source paper's
subject matter.

Python 3.12 standard library only. Exit 0 and prints OVERALL: PASS
on success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20344"
OPENALEX_ID = "W3084410820"
EXPECTED_TITLE = (
    "GRAND CHALLENGE No. 1: TRUTH AND RECONCILIATION Archaeological "
    "Pedagogy, Indigenous Histories, and Reconciliation in Canada"
)
EXPECTED_YEAR = 2020
SHARD_REL = Path("web/data/shards/social-sciences.json")

PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "protocol",
    "sample size",
    "control group",
    "effect size",
    "assay",
    "tolerance",
]
BASE_VERIFICATION_KEYS = {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}


def norm(text):
    return " ".join((text or "").lower().split())


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents, Path.cwd()]:
        candidate = parent / SHARD_REL
        if candidate.is_file():
            return candidate
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, "catalog shard not found"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item, None
    return None, f"{PROBLEM_ID} not in shard"


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    results = []
    confirmed = 0

    # OpenAlex (primary source for this entry).
    try:
        work = http_json(f"https://api.openalex.org/works/{OPENALEX_ID}")
        title_ok = norm(work.get("title")) == norm(EXPECTED_TITLE)
        year_ok = work.get("publication_year") == EXPECTED_YEAR
        doi = work.get("doi")
        if title_ok and year_ok:
            confirmed += 1
            results.append(("OpenAlex title+year", True, f"{OPENALEX_ID} year={EXPECTED_YEAR}"))
        else:
            results.append(("OpenAlex title+year", False,
                            f"title_ok={title_ok} year_ok={year_ok} year={work.get('publication_year')}"))
    except urllib.error.HTTPError as exc:
        doi = None
        if exc.code in (404, 429):
            results.append(("OpenAlex title+year", None, f"SKIP HTTP {exc.code}"))
        else:
            results.append(("OpenAlex title+year", False, f"HTTP {exc.code}"))
    except Exception as exc:  # network failure -> SKIP, other provider may confirm
        doi = None
        results.append(("OpenAlex title+year", None, f"SKIP {exc}"))

    # Crossref only if the work carries a DOI (this one does not).
    if doi:
        bare = doi.replace("https://doi.org/", "")
        try:
            msg = http_json(f"https://api.crossref.org/works/{bare}").get("message", {})
            titles = msg.get("title") or []
            title_ok = bool(titles) and norm(titles[0]) == norm(EXPECTED_TITLE)
            year = ((msg.get("issued") or {}).get("date-parts") or [[None]])[0][0]
            year_ok = year == EXPECTED_YEAR
            if title_ok and year_ok:
                confirmed += 1
                results.append(("Crossref title+year", True, bare))
            else:
                results.append(("Crossref title+year", False, f"title_ok={title_ok} year={year}"))
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 429):
                results.append(("Crossref title+year", None, f"SKIP HTTP {exc.code}"))
            else:
                results.append(("Crossref title+year", False, f"HTTP {exc.code}"))
        except Exception as exc:
            results.append(("Crossref title+year", None, f"SKIP {exc}"))
    else:
        results.append(("Crossref title+year", None, "SKIP no DOI on OpenAlex record"))

    ok = confirmed >= 1 and all(r[1] is not False for r in results)
    return ok, results


def two_stage_verdict(scores, bars):
    return scores[0] >= bars[0] and scores[1] >= bars[1]


def offline_check():
    results = []
    record, err = load_record()
    if record is None:
        return False, [("catalog record present", False, err)]

    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = norm(statement + " " + criteria)

    results.append(("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier"))))
    results.append(("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter"))))
    results.append(("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20344", str(ver.get("verifier_repo"))))
    results.append(("statement is boilerplate frontier text",
                    statement.startswith("Peer-reviewed open frontier"), statement[:60]))
    extra_keys = set(ver) - BASE_VERIFICATION_KEYS
    results.append(("verification has zero pinning keys", not extra_keys, f"extra={sorted(extra_keys)}"))
    named = [t for t in PINNING_TERMS if t in text]
    results.append(("statement+criteria name no pinning term", not named, f"found={named}"))
    results.append(("criteria contain lab-or-expert disjunction",
                    "lab confirmation or expert review" in norm(criteria), criteria[:60]))

    # --- SYNTHETIC fixtures (exact fractions; labeled synthetic) ---
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    results.append(("SYNTHETIC candidate passes lenient bars", two_stage_verdict(cand, lenient), str(cand)))
    results.append(("SYNTHETIC candidate fails strict bars (opposite verdict)",
                    not two_stage_verdict(cand, strict), str(cand)))

    strong = (Fraction(9, 10), Fraction(9, 10))
    results.append(("SYNTHETIC control (9/10,9/10) passes both bar sets",
                    two_stage_verdict(strong, lenient) and two_stage_verdict(strong, strict), str(strong)))
    zero = (Fraction(0), Fraction(0))
    results.append(("SYNTHETIC control (0,0) fails both bar sets",
                    not two_stage_verdict(zero, lenient) and not two_stage_verdict(zero, strict), str(zero)))

    # Expert-review-only submission: lab score 0, expert score 1.
    lab_score, expert_score = Fraction(0), Fraction(1)
    or_reading = (lab_score >= Fraction(1, 2)) or (expert_score >= Fraction(1, 2))
    lab_required = lab_score >= Fraction(1, 2)
    results.append(("SYNTHETIC expert-only passes OR-reading", or_reading, "lab=0 expert=1"))
    results.append(("SYNTHETIC expert-only fails lab-required reading (flip)", not lab_required, "lab=0 expert=1"))

    # Stage-weighting rank flip: X=(9,1), Y=(5,5).
    x, y = (9, 1), (5, 5)
    w_a = (9, 1)
    w_b = (1, 9)
    score = lambda s, w: s[0] * w[0] + s[1] * w[1]
    results.append(("SYNTHETIC weighting (9,1): X=82 > Y=50",
                    score(x, w_a) == 82 and score(y, w_a) == 50 and score(x, w_a) > score(y, w_a),
                    f"X={score(x, w_a)} Y={score(y, w_a)}"))
    results.append(("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)",
                    score(x, w_b) == 18 and score(y, w_b) == 50 and score(x, w_b) < score(y, w_b),
                    f"X={score(x, w_b)} Y={score(y, w_b)}"))

    ok = all(r[1] for r in results)
    return ok, results


def main(argv):
    offline = "--offline" in argv
    if offline:
        ok, results = offline_check()
        mode = "offline"
    else:
        ok, results = live_check()
        mode = "live"
    print(f"[{mode}] SOC-20344 spec-audit artifact")
    for name, passed, detail in results:
        mark = "PASS" if passed else ("SKIP" if passed is None else "FAIL")
        print(f"  {mark}: {name} ({detail})")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
