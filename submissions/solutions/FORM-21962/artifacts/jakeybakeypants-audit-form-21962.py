#!/usr/bin/env python3
"""Spec-audit artifact for FORM-21962 (Unsolved Science).

Catalog entry FORM-21962 grades the 2017 survey-methodology paper
"Some Methodological Uses of Responses to Open Questions and Other
Verbatim Comments in Quantitative Surveys" (DOI 10.12758/mda.2017.01)
as tier2_simulation / docker_benchmark with criteria "Reproducible
simulation or fixed-seed benchmark container objectively beating the
public baseline", verifier verifiers/pending/form-21962.

This artifact:
  * LIVE mode (default): verifies the source identity against Crossref
    and OpenAlex for DOI 10.12758/mda.2017.01 (title + year). A provider
    returning HTTP 429 is treated as SKIP; at least one provider must
    confirm.
  * OFFLINE mode (--offline): exact tests showing the catalog entry
    names no baseline, metric, dataset, seed, or task, and that the
    literal criterion gives opposite verdicts on labeled SYNTHETIC
    fixtures depending on the (unnamed) baseline / metric weighting.

All fixtures are SYNTHETIC and labeled as such. No survey-methodology
claim is made. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.12758/mda.2017.01"
EXPECTED_TITLE = (
    "Some Methodological Uses of Responses to Open Questions and Other "
    "Verbatim Comments in Quantitative Surveys"
)
EXPECTED_YEAR = 2017


def norm_title(t):
    t = re.sub(r"[^a-z0-9 ]", " ", (t or "").lower())
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_check():
    ok = True
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = int(parts[0])
                break
        t_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        y_ok = year == EXPECTED_YEAR
        print(f"Crossref: title_match={t_ok} year={year} year_ok={y_ok}")
        if t_ok and y_ok:
            confirmed += 1
        else:
            ok = False
    except Exception as e:  # noqa: BLE001
        if "429" in str(e):
            print("Crossref: SKIP (HTTP 429)")
        elif "404" in str(e):
            print("Crossref: SKIP (HTTP 404; DOI not registered in Crossref)")
        else:
            print(f"Crossref: ERROR {e}")
            ok = False
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        t_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        y_ok = year == EXPECTED_YEAR
        print(f"OpenAlex: title_match={t_ok} year={year} year_ok={y_ok}")
        if t_ok and y_ok:
            confirmed += 1
        else:
            ok = False
    except Exception as e:  # noqa: BLE001
        if "429" in str(e):
            print("OpenAlex: SKIP (HTTP 429)")
        else:
            print(f"OpenAlex: ERROR {e}")
            ok = False
    if confirmed == 0:
        ok = False
        print("Live check: no provider confirmed identity")
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def offline_check():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(f"{'PASS' if cond else 'FAIL'}: {name}")
        ok = ok and bool(cond)

    root = Path(__file__).resolve().parents[4]
    shard = json.loads((root / "web/data/shards/formal-sciences.json").read_text())
    items = shard if isinstance(shard, list) else shard.get("problems", shard.get("items", []))
    entry = next((it for it in items if it.get("id") == "FORM-21962"), None)
    check("catalog entry FORM-21962 present", entry is not None)
    if entry is None:
        print("OVERALL: FAIL")
        return 1
    ver = entry.get("verification") or {}
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21962")
    check("criteria mention public baseline", "public baseline" in (ver.get("criteria") or ""))

    blob = " ".join(
        [
            entry.get("title", ""),
            entry.get("statement", ""),
            ver.get("criteria", ""),
            json.dumps(ver),
        ]
    ).lower()
    pinning_terms = ["baseline score", "metric", "dataset", "seed value", "tolerance", "task:"]
    found = [t for t in pinning_terms if t in blob]
    check(f"no pinning terms named (found={found})", found == [])
    pinning_keys = [k for k in ver if k not in ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")]
    check(f"no pinning keys in verification object (extra={pinning_keys})", pinning_keys == [])

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    print("SYNTHETIC fixture 1: verdict flips with the unnamed baseline")
    method = Fraction(3, 5)
    weak_baseline = Fraction(1, 2)
    strong_baseline = Fraction(7, 10)
    control = Fraction(4, 5)
    check("synthetic method 3/5 beats weak baseline 1/2", method > weak_baseline)
    check("synthetic method 3/5 loses to strong baseline 7/10", method < strong_baseline)
    check("synthetic control 4/5 beats both baselines", control > weak_baseline and control > strong_baseline)

    print("SYNTHETIC fixture 2: rank flip across metric weightings")
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def score(v, w):
        return v[0] * w[0] + v[1] * w[1]

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    check("synthetic X(9,1) beats Y(5,5) under weighting (9,1): 82>50", score(x, w_a) > score(y, w_a))
    check("synthetic X(9,1) loses to Y(5,5) under weighting (1,9): 18<50", score(x, w_b) < score(y, w_b))

    print("SYNTHETIC fixture 3: zero score beats no baseline")
    zero = Fraction(0)
    check("synthetic zero beats neither baseline", zero < weak_baseline and zero < strong_baseline)

    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline_check())
    sys.exit(live_check())
