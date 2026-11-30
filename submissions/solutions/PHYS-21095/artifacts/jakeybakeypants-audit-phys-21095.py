#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21095 (Unsolved Science).

PHYS-21095 - "The seismo-hydromechanical behavior during deep geothermal
reservoir stimulations: open questions tackled in a decameter-scale in situ
stimulation experiment" (2018, DOI 10.5194/se-9-115-2018).

The catalog entry is graded tier2_simulation / docker_benchmark with criteria
"Reproducible simulation or fixed-seed benchmark container objectively
beating the public baseline", but the entry pins no baseline, metric,
dataset/split, scoring rule, pass bar, seed value, or container spec, and
its verifier is verifiers/pending/phys-21095. This artifact demonstrates
that concrete failure. It makes no claim about the source paper's science:
the paper is a genuine experimental study; the audit targets the catalog
entry only.

Modes:
  live (default): catalog checks + live bibliographic identity checks of
      the DOI via Crossref and OpenAlex (title + year). HTTP 429/404/5xx
      for a provider is a SKIP; at least one provider must CONFIRM and
      none may FAIL.
  --offline: catalog checks + labeled SYNTHETIC exact-fraction fixtures
      proving opposite verdicts under unstated baselines/bars, metric
      choices, and metric weightings. No network access.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21095"
DOI = "10.5194/se-9-115-2018"
EXPECTED_YEAR = 2018
EXPECTED_TITLE = (
    "The seismo-hydromechanical behavior during deep geothermal reservoir "
    "stimulations: open questions tackled in a decameter-scale in situ "
    "stimulation experiment"
)
SHARD_REL = Path("web/data/shards/physical-sciences.json")

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return ok


def normalize_title(text):
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / SHARD_REL
        if candidate.is_file():
            return candidate
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, "shard file not found"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", [])
    )
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item, str(shard)
    return None, f"{PROBLEM_ID} not in shard"


# ---------------------------------------------------------------- catalog --

PINNING_TERMS = [
    "dataset", "split", "metric", "threshold", "margin", "pass bar",
    "scoring", "weight", "image", "digest", "rmse", "mae", "accuracy",
    "f1", "version", "reference score", "tie", "aggregation",
]


def catalog_checks():
    rec, info = load_record()
    record("catalog: record exists", rec is not None, info)
    if rec is None:
        return None

    record("catalog: id", rec.get("id") == PROBLEM_ID, rec.get("id", ""))
    record(
        "catalog: title matches source",
        normalize_title(rec.get("title")) == normalize_title(EXPECTED_TITLE),
        rec.get("title", "")[:80],
    )
    record(
        "catalog: publication_year",
        rec.get("publication_year") == EXPECTED_YEAR,
        str(rec.get("publication_year")),
    )

    ver = rec.get("verification") or {}
    record("catalog: tier is tier2_simulation",
           ver.get("tier") == "tier2_simulation", str(ver.get("tier")))
    record("catalog: adapter is docker_benchmark",
           ver.get("adapter") == "docker_benchmark", str(ver.get("adapter")))
    record("catalog: verifier still pending",
           ver.get("verifier_repo") == "verifiers/pending/phys-21095",
           str(ver.get("verifier_repo")))

    allowed_keys = {"tier", "adapter", "verifier_repo", "criteria",
                    "compute_runs_on"}
    extra = sorted(set(ver.keys()) - allowed_keys)
    record("catalog: verification has zero pinning keys",
           not extra, f"keys={sorted(ver.keys())}")

    criteria = ver.get("criteria", "")
    record(
        "catalog: criteria demand beating 'the public baseline'",
        "beating the public baseline" in criteria.lower(),
        criteria,
    )
    record(
        "catalog: criteria give no seed value (no digits at all)",
        not any(ch.isdigit() for ch in criteria),
        "criteria contain no number: no seed value, no bar, no margin",
    )

    statement = rec.get("statement", "")
    record(
        "catalog: statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:80],
    )

    haystack = (statement + " " + criteria).lower()
    present = [
        t for t in PINNING_TERMS
        if re.search(r"\b" + re.escape(t) + r"\b", haystack)
    ]
    record(
        "catalog: statement+criteria name no pinning content",
        not present,
        f"present={present} (no baseline name/version/score, metric, "
        "dataset, split, scoring rule, pass bar, or container spec)",
    )

    record(
        "catalog: entry self-flags community audit",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )

    sources = rec.get("sources") or [{}]
    record(
        "catalog: source is the DOI",
        sources[0].get("url") == f"https://doi.org/{DOI}",
        str(sources[0].get("url")),
    )
    return rec


# ------------------------------------------------------------------- live --

def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 "
                          "(mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_ok(candidate):
    norm = normalize_title(candidate)
    if norm == normalize_title(EXPECTED_TITLE):
        return True
    keys = ["seismo", "hydromechanical", "geothermal", "stimulation"]
    return all(k in norm for k in keys)


def year_ok(years):
    years = [y for y in years if isinstance(y, int)]
    if not years:
        return False, "no years"
    if EXPECTED_YEAR in years:
        return True, f"years={years}"
    if all(abs(y - EXPECTED_YEAR) <= 1 for y in years):
        return True, f"years={years} (print/online off-by-one tolerated)"
    return False, f"years={years}"


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}").get(
            "message", {}
        )
        titles = msg.get("title") or [""]
        years = []
        for key in ("published-print", "published-online", "issued",
                    "created"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                years.append(parts[0][0])
        t_ok = title_ok(titles[0])
        y_ok, y_detail = year_ok(years)
        if t_ok and y_ok:
            confirmed += 1
            record("live: Crossref confirms DOI identity", True,
                   f"title match; {y_detail}")
        else:
            failed += 1
            record("live: Crossref confirms DOI identity", False,
                   f"title_ok={t_ok} title={titles[0][:80]!r}; {y_detail}")
    except urllib.error.HTTPError as exc:
        skipped += 1
        record("live: Crossref confirms DOI identity", True,
               f"SKIP (HTTP {exc.code})")
    except Exception as exc:  # network errors etc. -> SKIP
        skipped += 1
        record("live: Crossref confirms DOI identity", True,
               f"SKIP ({type(exc).__name__}: {exc})")

    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        t_ok = title_ok(work.get("display_name", ""))
        y_ok, y_detail = year_ok([work.get("publication_year")])
        if t_ok and y_ok:
            confirmed += 1
            record("live: OpenAlex confirms DOI identity", True,
                   f"{work.get('id')}; title match; {y_detail}")
        else:
            failed += 1
            record("live: OpenAlex confirms DOI identity", False,
                   f"title_ok={t_ok} title={work.get('display_name','')[:80]!r}; "
                   f"{y_detail}")
    except urllib.error.HTTPError as exc:
        skipped += 1
        record("live: OpenAlex confirms DOI identity", True,
               f"SKIP (HTTP {exc.code})")
    except Exception as exc:
        skipped += 1
        record("live: OpenAlex confirms DOI identity", True,
               f"SKIP ({type(exc).__name__}: {exc})")

    record(
        "live: at least one provider confirmed, none failed",
        confirmed >= 1 and failed == 0,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )


# ---------------------------------------------------------------- offline --

def beats(score, baseline):
    """SYNTHETIC verdict rule: submission passes iff score > baseline."""
    return score > baseline


def offline_checks():
    print("--- SYNTHETIC fixtures (exact fractions; not real measurements) ---")

    # 1. Same score, opposite verdicts under two unstated baselines.
    s = Fraction(3, 5)
    record("synthetic: score 3/5 beats unstated baseline 1/2",
           beats(s, Fraction(1, 2)), "3/5 > 1/2")
    record("synthetic: score 3/5 loses to unstated baseline 7/10",
           not beats(s, Fraction(7, 10)), "3/5 < 7/10")
    record("synthetic: control 9/10 beats both baselines",
           beats(Fraction(9, 10), Fraction(1, 2))
           and beats(Fraction(9, 10), Fraction(7, 10)), "")
    record("synthetic: control 0 beats neither baseline",
           not beats(Fraction(0), Fraction(1, 2))
           and not beats(Fraction(0), Fraction(7, 10)), "")

    # 2. Metric-choice flip: winner depends on the unstated metric.
    x = {"metric_a": Fraction(4, 5), "metric_b": Fraction(1, 5)}
    y = {"metric_a": Fraction(1, 5), "metric_b": Fraction(4, 5)}
    record("synthetic: under metric_a, X beats Y",
           x["metric_a"] > y["metric_a"], "4/5 > 1/5")
    record("synthetic: under metric_b, Y beats X",
           y["metric_b"] > x["metric_b"], "4/5 > 1/5")

    # 3. Rank flip under unstated sub-metric weighting.
    xs = (Fraction(9, 10), Fraction(1, 10))
    ys = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    w1, w2 = (9, 1), (1, 9)
    record("synthetic: weighting (9,1) ranks X above Y",
           weighted(xs, w1) > weighted(ys, w1),
           f"{weighted(xs, w1)} > {weighted(ys, w1)}")
    record("synthetic: weighting (1,9) ranks X below Y",
           weighted(xs, w2) < weighted(ys, w2),
           f"{weighted(xs, w2)} < {weighted(ys, w2)}")

    # 4. 'Fixed-seed' with no seed value: synthetic seed outcomes straddle
    #    a bar, so the phrase alone decides nothing.
    bar = Fraction(1, 2)
    seed1, seed2 = Fraction(3, 5), Fraction(2, 5)
    record("synthetic: seed outcome 3/5 clears bar 1/2, 2/5 does not",
           beats(seed1, bar) and not beats(seed2, bar),
           "entry pins no seed value, so either outcome is 'compliant'")


# ------------------------------------------------------------------- main --

def main():
    offline = "--offline" in sys.argv[1:]
    print(f"PHYS-21095 spec-audit artifact ({'offline' if offline else 'live'})")
    catalog_checks()
    if offline:
        offline_checks()
    else:
        live_checks()
    total = len(RESULTS)
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    ok_all = passed == total
    print(f"OVERALL: {'PASS' if ok_all else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
