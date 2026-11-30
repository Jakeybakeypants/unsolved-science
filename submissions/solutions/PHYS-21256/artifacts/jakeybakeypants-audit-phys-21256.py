#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21256 (Unsolved Science).

Demonstrates that the catalog acceptance criteria for PHYS-21256
("Open Questions on the Origin of Life (OQOL)", DOI 10.1007/s11084-012-9298-x)
are graded tier2_simulation / docker_benchmark requiring "objectively
beating the public baseline", yet name no baseline, metric, dataset, seed,
tolerance, or simulation task, with verifier pending -- so the same
submission receives opposite verdicts depending only on unstated choices.

Live mode (default): verifies bibliographic identity of the DOI against
Crossref and OpenAlex.
Offline mode (--offline): exact, deterministic catalog-text checks plus
SYNTHETIC fixtures (labeled synthetic; exact Fraction/integer arithmetic)
proving opposite verdicts. No origin-of-life claim is made or tested.

Python 3.12 standard library only.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11084-012-9298-x"
EXPECTED_TITLE = "Open Questions on the Origin of Life (OQOL)"
EXPECTED_YEAR = 2012
PROBLEM_ID = "PHYS-21256"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm(s):
    return " ".join(s.lower().replace("-", " ").split())


def live_checks():
    crossref_ok = openalex_ok = False
    titles = []
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = cr["message"]
        title = (msg.get("title") or [""])[0]
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        titles.append(title)
        crossref_ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("Crossref title/year match", crossref_ok, f"{title!r} ({year})")
    except Exception as exc:  # network/rate-limit: treat as skip, require other provider
        print(f"SKIP: Crossref lookup unavailable -- {exc}")
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = oa.get("display_name") or ""
        year = oa.get("publication_year")
        titles.append(title)
        openalex_ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        check("OpenAlex title/year match", openalex_ok, f"{title!r} ({year}), id {oa.get('id')}")
    except Exception as exc:
        print(f"SKIP: OpenAlex lookup unavailable -- {exc}")
    check("at least one provider confirms identity", crossref_ok or openalex_ok)
    if len(titles) == 2:
        check("Crossref and OpenAlex titles agree", norm(titles[0]) == norm(titles[1]))


def load_entry():
    here = Path(__file__).resolve()
    root = here.parents[4]  # artifacts -> PHYS-21256 -> solutions -> submissions -> worktree root
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in catalog shard")


def offline_checks():
    entry = load_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement", "")
    criteria = ver.get("criteria", "")
    text = norm(statement + " " + criteria)

    check("catalog title matches", norm(entry.get("title", "")) == norm(EXPECTED_TITLE),
          entry.get("title", ""))
    check("status open", entry.get("status") == "open", entry.get("status", ""))
    check("tier is tier2_simulation", ver.get("tier") == "tier2_simulation", ver.get("tier", ""))
    check("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark",
          ver.get("adapter", ""))
    check("criteria require beating the public baseline", "public baseline" in text, criteria)
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-21256",
          ver.get("verifier_repo", ""))
    check("statement is generic boilerplate",
          "peer reviewed open frontier" in text and "ready for anti loophole formalization" in text,
          statement)

    # Nothing that would pin a reproducible benchmark is named. Note: the
    # criteria say "fixed-seed" generically, so check value-pinning spellings
    # rather than the bare word "seed".
    pinning_terms = ["baseline name", "named baseline", "accuracy", "rmse", "mean squared",
                     "dataset", "tolerance", "seed =", "seed=", "random seed value",
                     "simulation task", "objective function", "test set", "holdout"]
    present = [t for t in pinning_terms if t in text]
    check("no pinning terms in statement+criteria", not present, f"found: {present}")

    # SYNTHETIC Fixture 1 (exact fractions): one fixed method score beats a
    # weak unnamed baseline but loses to a strong one -> opposite verdicts
    # under two compliant readings of "beating the public baseline".
    score = Fraction(3, 5)
    weak, strong = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC fixture 1: same score beats weak baseline, loses to strong",
          score > weak and score < strong, f"score={score} weak={weak} strong={strong}")

    # SYNTHETIC Fixture 2 (integers): two candidate methods X/Y rank-flip
    # under two plausible metric weightings -> no objective winner.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda a, w: a[0] * w[0] + a[1] * w[1]
    check("SYNTHETIC fixture 2: method ranking flips with metric weighting",
          dot(x, w1) > dot(y, w1) and dot(x, w2) < dot(y, w2),
          f"W1 X={dot(x, w1)}>Y={dot(y, w1)}; W2 X={dot(x, w2)}<Y={dot(y, w2)}")

    # Zero control: an empty submission must fail under both readings,
    # proving the fixtures are not vacuously permissive.
    check("SYNTHETIC control: zero score fails both baselines",
          Fraction(0) < weak and Fraction(0) < strong)


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_checks()
    ok = all(r[1] for r in RESULTS)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({'offline' if offline else 'live'})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
