#!/usr/bin/env python3
"""Audit artifact for FORM-21348 (Unsolved Science spec audit).

Problem: "Seven HCI Grand Challenges"
(DOI 10.1080/10447318.2019.1619259, International Journal of
Human-Computer Interaction, 2019).

Modes:
  live (default): Crossref + OpenAlex identity checks for the DOI.
  --offline:      exact catalog checks + labeled SYNTHETIC fixtures.
                  No network. Proves the tier2_simulation /
                  docker_benchmark criterion as written ("objectively
                  beating the public baseline") admits opposite
                  verdicts for one fixed submission, because the
                  catalog names no baseline, metric, dataset, seed
                  value, task, or quantifier over the seven
                  challenges.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1080/10447318.2019.1619259"
EXPECTED_TITLE = "Seven HCI Grand Challenges"
EXPECTED_YEAR = 2019
PROBLEM_ID = "FORM-21348"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-UnsolvedScience/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    # Each provider is checked independently. A provider that is
    # unreachable or rate-limited (HTTP 429) is SKIPped; a provider
    # that answers with a mismatched title/year is a hard FAIL.
    # At least one provider must fully confirm identity.
    confirmed = 0
    hard_fail = False

    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        cr_title = (cr.get("title") or [""])[0]
        issued = (cr.get("issued") or {}).get("date-parts", [[None]])[0][0]
        container = (cr.get("container-title") or [""])[0]
        checks = [
            ("Crossref title match", cr_title == EXPECTED_TITLE),
            ("Crossref year == 2019", issued == EXPECTED_YEAR),
            ("Crossref type journal-article", cr.get("type") == "journal-article"),
            ("Crossref container IJHCI",
             "Human" in container and "Computer Interaction" in container),
        ]
        for name, passed in checks:
            print(f"{'PASS' if passed else 'FAIL'}: {name}")
            hard_fail = hard_fail or not passed
        if all(p for _, p in checks):
            confirmed += 1
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
        print(f"SKIP: Crossref unavailable ({exc})")

    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        checks = [
            ("OpenAlex title match", oa.get("title") == EXPECTED_TITLE),
            ("OpenAlex year == 2019", oa.get("publication_year") == EXPECTED_YEAR),
        ]
        for name, passed in checks:
            print(f"{'PASS' if passed else 'FAIL'}: {name}")
            hard_fail = hard_fail or not passed
        if all(p for _, p in checks):
            confirmed += 1
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
        print(f"SKIP: OpenAlex unavailable ({exc})")

    check_ok = confirmed >= 1 and not hard_fail
    print(f"{'PASS' if check_ok else 'FAIL'}: at least one provider confirms "
          f"identity, no mismatches (confirmed={confirmed})")
    print("OVERALL: PASS" if check_ok else "OVERALL: FAIL")
    return 0 if check_ok else 1


def load_entry():
    here = Path(__file__).resolve()
    # submissions/solutions/FORM-21348/artifacts/<this> -> repo root is 4 up
    root = here.parents[4]
    shard = root / "web/data/shards/formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline():
    ok = True
    e = load_entry()
    ver = e.get("verification") or {}
    statement = (e.get("statement") or "").lower()
    criteria = (ver.get("criteria") or "").lower()
    blob = statement + " " + criteria

    def check(name, passed):
        nonlocal ok
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        ok = ok and bool(passed)

    check("catalog title is Seven HCI Grand Challenges",
          e.get("title") == EXPECTED_TITLE)
    check("status open", e.get("status") == "open")
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21348")
    check("criteria demand beating the public baseline",
          "beating the public baseline" in criteria)
    # The verification object pins nothing: no baseline/metric/dataset/
    # seed/task keys at all.
    pinning_keys = {"baseline", "metric", "dataset", "seed", "task",
                    "threshold", "tolerance"}
    check(f"no pinning keys in verification object (keys: {sorted(ver)})",
          pinning_keys.isdisjoint(ver.keys()))
    # Statement+criteria name no concrete metric, dataset, seed value,
    # tolerance, threshold, or task. (Generic words "benchmark",
    # "fixed-seed", "baseline" appear but pin no value or identity.)
    pinning_terms = ["metric", "dataset", "accuracy", "tolerance",
                     "threshold", "seed =", "seed:", "baseline score",
                     "task completion", "user study", "participants"]
    present = [w for w in pinning_terms if w in blob]
    check(f"no pinning terms in statement+criteria (found: {present})",
          present == [])
    check("statement is boilerplate frontier text",
          "peer-reviewed open frontier" in statement)
    # Seven distinct challenges collapsed into one ID, and the criterion
    # never states the quantifier (any one vs all seven).
    check("title names seven challenges", "seven" in (e.get("title") or "").lower())
    check("criteria state no quantifier over the seven",
          "all seven" not in criteria and "each" not in criteria
          and "any" not in criteria)

    # SYNTHETIC Fixture 1 (labeled synthetic; not a claim about the
    # paper): one fixed method with exact score 3/5. It beats a weak
    # unnamed public baseline (1/2) and loses to a strong unnamed
    # public baseline (7/10). The catalog names no baseline, so both
    # readings comply with the criterion as written -> opposite
    # verdicts for the same submission.
    score = Fraction(3, 5)
    weak_baseline = Fraction(1, 2)
    strong_baseline = Fraction(7, 10)
    beats_weak = score > weak_baseline
    beats_strong = score > strong_baseline
    check("SYNTHETIC fixture 1: same submission beats weak baseline, "
          "loses to strong baseline", beats_weak and not beats_strong)

    # SYNTHETIC Fixture 2 (labeled synthetic): two methods scored on
    # two unnamed metrics, X=(9,1), Y=(5,5). Under metric weighting
    # W1=(9,1): X=82 > Y=50. Under W2=(1,9): X=18 < Y=50. The winner
    # flips on metric choice alone; the catalog names no metric.
    def weighted(v, w):
        return v[0] * w[0] + v[1] * w[1]
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    check("SYNTHETIC fixture 2: winner flips on unnamed metric weighting",
          weighted(x, w1) > weighted(y, w1)
          and weighted(x, w2) < weighted(y, w2))

    # SYNTHETIC Fixture 3 (labeled synthetic): a submission addressing
    # exactly 1 of the 7 challenges. It passes an "any" reading
    # (1 >= 1) and fails an "all" reading (1 != 7). The criterion
    # states neither quantifier.
    addressed, total = 1, 7
    passes_any = addressed >= 1
    passes_all = addressed == total
    check("SYNTHETIC fixture 3: 1-of-7 submission passes 'any', fails 'all'",
          passes_any and not passes_all)

    # Control: a zero-score submission beats neither baseline, so the
    # fixtures above are discriminating, not vacuous.
    zero = Fraction(0, 1)
    check("SYNTHETIC control: zero score beats neither baseline",
          not (zero > weak_baseline) and not (zero > strong_baseline))

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(offline())
    sys.exit(live())
