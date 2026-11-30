#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21083 (Unsolved Science).

Problem: PHYS-21083 — "Biodiversity effects on ecosystem functioning in a
15-year grassland experiment: Patterns, mechanisms, and open questions"
(2017, DOI 10.1016/j.baae.2017.06.002), a review/synthesis paper.

Catalog grading under audit: tier2_simulation / docker_benchmark with
criteria "Reproducible simulation or fixed-seed benchmark container
objectively beating the public baseline." and verifier
verifiers/pending/phys-21083. The entry names no public baseline (name or
version), no metric, no dataset or split, no scoring rule, no pass bar or
margin, and no seed value — so the acceptance criterion is undecidable:
the same submission passes under one unstated choice and fails under
another.

Modes:
  live (default): verify the DOI's title + year via Crossref and OpenAlex.
      Requires >= 1 provider to confirm; HTTP 429/404 count as SKIP.
  --offline: catalog checks against the local shard + labeled SYNTHETIC
      exact-fraction fixtures proving opposite verdicts under unstated
      baselines, margins, and metric weightings.

Python 3.12 standard library only. No ecology claim is made; every
fixture is synthetic and labeled as such.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.baae.2017.06.002"
EXPECTED_YEAR = 2017
EXPECTED_TITLE = (
    "Biodiversity effects on ecosystem functioning in a 15-year grassland "
    "experiment: Patterns, mechanisms, and open questions"
)
PROBLEM_ID = "PHYS-21083"

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def normalize_title(t):
    return " ".join(t.lower().split())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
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
    except Exception as e:  # network etc.
        print(f"[SKIP] Crossref — {e}")
        return None
    msg = data.get("message", {})
    titles = msg.get("title") or [""]
    title_ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
    year = None
    for key in ("published-print", "published-online", "published", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    year_ok = year == EXPECTED_YEAR
    print(f"Crossref: title={titles[0]!r} year={year}")
    return check("Crossref title+year", title_ok and year_ok)


def live_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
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
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    year_ok = year == EXPECTED_YEAR
    print(f"OpenAlex: id={wid} title={title!r} year={year}")
    return check("OpenAlex title+year", title_ok and year_ok)


def run_live():
    results = [live_crossref(), live_openalex()]
    confirmed = sum(1 for r in results if r is True)
    check(">=1 provider confirms DOI identity", confirmed >= 1,
          f"{confirmed} confirmed")
    return not FAILURES


def repo_root():
    # .../submissions/solutions/PHYS-21083/artifacts/<this file>
    return Path(__file__).resolve().parents[4]


def offline_catalog_checks():
    shard = repo_root() / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if rec is None:
        check("catalog record present", False, "PHYS-21083 not in shard")
        return
    check("catalog record present", True)
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("title matches", normalize_title(rec.get("title", "")) == normalize_title(EXPECTED_TITLE))
    check("year 2017", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source is the DOI", src == f"https://doi.org/{DOI}", src)

    v = rec.get("verification") or {}
    check("tier is tier2_simulation", v.get("tier") == "tier2_simulation", str(v.get("tier")))
    check("adapter is docker_benchmark", v.get("adapter") == "docker_benchmark", str(v.get("adapter")))
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/phys-21083",
          str(v.get("verifier_repo")))
    criteria = v.get("criteria") or ""
    check("criteria demand beating 'the public baseline'",
          "public baseline" in criteria.lower(), criteria)
    pinning_keys = {"baseline", "baseline_name", "baseline_version", "metric",
                    "dataset", "split", "scoring", "scoring_rule", "pass_bar",
                    "threshold", "margin", "seed"}
    present = pinning_keys & set(v.keys())
    check("verification object has zero pinning keys", not present,
          f"keys={sorted(v.keys())}")
    text = ((rec.get("statement") or "") + " " + criteria).lower()
    pinning_terms = ["metric", "dataset", "split", "scoring", "rmse", "mae",
                     "accuracy", "f1", "threshold", "pass bar", "margin",
                     "version", "r^2", "r2"]
    found = [t for t in pinning_terms if t in text]
    check("statement+criteria name no metric/dataset/split/scoring/threshold",
          not found, f"found={found}")
    check("criteria give no seed value (no digits)",
          not any(ch.isdigit() for ch in criteria), criteria)
    check("statement is boilerplate (no hypothesis/claim pinned)",
          "peer-reviewed open frontier" in (rec.get("statement") or "").lower())


def offline_synthetic_fixtures():
    print("SYNTHETIC fixtures (exact fractions; no ecology claim):")

    # Fixture 1 — unstated baseline flips the verdict.
    score = Fraction(3, 5)
    base_low, base_high = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 beats baseline 1/2", score > base_low,
          f"{score} > {base_low}")
    check("SYNTHETIC score 3/5 fails baseline 7/10", not (score > base_high),
          f"{score} !> {base_high}")
    ctrl_hi, ctrl_lo = Fraction(4, 5), Fraction(2, 5)
    check("SYNTHETIC control 4/5 beats both baselines",
          ctrl_hi > base_low and ctrl_hi > base_high)
    check("SYNTHETIC control 2/5 beats neither baseline",
          not (ctrl_lo > base_low) and not (ctrl_lo > base_high))

    # Fixture 2 — unstated required margin flips "objectively beating".
    base = Fraction(1, 2)
    margin0, margin1 = Fraction(0), Fraction(1, 10)
    check("SYNTHETIC margin 0: 3/5 beats 1/2", score > base + margin0)
    check("SYNTHETIC margin 1/10: 3/5 does not beat 1/2+1/10",
          not (score > base + margin1),
          f"{score} !> {base + margin1}")

    # Fixture 3 — unstated metric weighting flips the ranking.
    # X=(9,1), Y=(5,5) on two unnamed sub-scores.
    X, Y = (9, 1), (5, 5)
    m1 = lambda p: 9 * p[0] + 1 * p[1]   # weighting A
    m2 = lambda p: 1 * p[0] + 9 * p[1]   # weighting B
    check("SYNTHETIC weighting A: X beats Y", m1(X) > m1(Y),
          f"{m1(X)} > {m1(Y)}")
    check("SYNTHETIC weighting B: X loses to Y", m2(X) < m2(Y),
          f"{m2(X)} < {m2(Y)}")
    # Control: a submission dominating on both sub-scores wins under both.
    Z = (9, 9)
    check("SYNTHETIC control Z(9,9) beats Y under both weightings",
          m1(Z) > m1(Y) and m2(Z) > m2(Y))


def run_offline():
    offline_catalog_checks()
    offline_synthetic_fixtures()
    return not FAILURES


def main(argv):
    offline = "--offline" in argv
    ok = run_offline() if offline else run_live()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
