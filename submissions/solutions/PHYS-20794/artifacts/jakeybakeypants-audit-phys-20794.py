#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-20794 (Unsolved Science).

Problem: PHYS-20794 - "The Mechanism of the Ketene-Imine (Staudinger)
Reaction in Its Centennial: Still an Unsolved Problem?" (2008,
DOI 10.1021/ar800033j).

Audit claim (about the catalog entry, NOT about the source paper):
the entry is graded tier3_hybrid_lab / protocol_peer_review, requiring
two-stage validation ending in experimental lab confirmation or expert
review, but the entry pins no claim, metric, materials system, pass bar,
or protocol, and its verifier is still pending. Under the literal
criteria, the same synthetic submission receives opposite verdicts
depending on unstated bars, on the unresolved lab-vs-expert-review
disjunction, and on unspecified stage weighting.

Modes:
  (default)  Live mode: verifies the source identity (exact title +
             year 2008) via Crossref and OpenAlex; requires >=1
             provider to confirm; HTTP 429/404 counts as SKIP.
  --offline  Offline mode: catalog-record checks plus labeled
             SYNTHETIC exact-fraction fixtures proving the opposite
             verdicts. No network access.

All fixtures are SYNTHETIC: they are invented numbers used only to show
that the written criteria admit opposite verdicts. They make no claim
about the chemistry in the source review.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1021/ar800033j"
EXPECTED_TITLE = (
    "The Mechanism of the Ketene-Imine (Staudinger) Reaction "
    "in Its Centennial: Still an Unsolved Problem?"
)
EXPECTED_YEAR = 2008
PROBLEM_ID = "PHYS-20794"

checks_run = 0
checks_failed = 0


def check(name, ok, detail=""):
    global checks_run, checks_failed
    checks_run += 1
    status = "PASS" if ok else "FAIL"
    if not ok:
        checks_failed += 1
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(text):
    text = text.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    return " ".join(text.casefold().split())


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / "web" / "data" / "shards" / "physical-sciences.json"
        if cand.exists():
            return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


# ---------------------------------------------------------------- live mode

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0
    enc = urllib.parse.quote(DOI, safe="")
    expected = normalize_title(EXPECTED_TITLE)

    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{enc}")
        m = d.get("message", {})
        titles = m.get("title") or []
        subs = m.get("subtitle") or []
        full = " ".join(titles + subs)
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            try:
                y = m.get(key, {}).get("date-parts", [[None]])[0][0]
                if y:
                    years.append(y)
            except Exception:
                pass
        ok_title = normalize_title(full) == expected
        ok_year = EXPECTED_YEAR in years
        if ok_title and ok_year:
            confirmed += 1
            check("live Crossref title+year", True, f"years={years}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"title={full!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] live Crossref -- HTTP {e.code}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:
        failed += 1
        check("live Crossref title+year", False, str(e))

    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{enc}")
        ok_title = normalize_title(d.get("title") or "") == expected
        ok_year = d.get("publication_year") == EXPECTED_YEAR
        if ok_title and ok_year:
            confirmed += 1
            check("live OpenAlex title+year", True, f"id={d.get('id')}")
        else:
            failed += 1
            check(
                "live OpenAlex title+year",
                False,
                f"title={d.get('title')!r} year={d.get('publication_year')}",
            )
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] live OpenAlex -- HTTP {e.code}")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        failed += 1
        check("live OpenAlex title+year", False, str(e))

    check("live >=1 provider confirms", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return confirmed >= 1 and failed == 0


# ------------------------------------------------------------- offline mode

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "materials system",
    "sample size", "measurement", "threshold", "pass bar", "protocol",
    "baseline", "seed", "endpoint", "stage weighting", "effect size",
    "control group", "assay", "tolerance", "significance",
    "intervention", "outcome measure", "reagent", "solvent",
    "temperature", "yield", "stereochemistry", "rate constant",
]


def catalog_checks(rec):
    ok = True
    ok &= check("catalog record found", rec is not None)
    if rec is None:
        return False
    ok &= check("catalog title matches", normalize_title(rec.get("title", "")) == normalize_title(EXPECTED_TITLE))
    ok &= check("catalog year 2008", rec.get("publication_year") == EXPECTED_YEAR)
    ok &= check("catalog status open", rec.get("status") == "open")
    ok &= check("catalog self-flags spec_audit", rec.get("spec_audit") == "community_audit_needed",
                f"spec_audit={rec.get('spec_audit')!r}")
    v = rec.get("verification") or {}
    ok &= check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab")
    ok &= check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review")
    ok &= check("verifier still pending", v.get("verifier_repo") == "verifiers/pending/phys-20794",
                f"verifier_repo={v.get('verifier_repo')!r}")
    ok &= check("criteria is the two-stage text",
                v.get("criteria") == "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.")
    pinning_keys = {"hypothesis", "claim", "metric", "dataset", "materials_system",
                    "threshold", "pass_bar", "protocol", "baseline", "seed",
                    "endpoint", "stage_weighting", "sample_size"}
    present_keys = sorted(pinning_keys & set(v.keys()))
    ok &= check("verification object has zero pinning keys", present_keys == [],
                f"present={present_keys}")
    statement = rec.get("statement") or ""
    ok &= check("statement is boilerplate (no pinned claim)",
                statement.startswith("Peer-reviewed open frontier (2008,"),
                statement[:60] + "...")
    text = (statement + " " + (v.get("criteria") or "")).casefold()
    present_terms = [t for t in PINNING_TERMS if t in text]
    ok &= check("statement+criteria name no pinning term", present_terms == [],
                f"present={present_terms}")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    ok &= check("source is the DOI", src == f"https://doi.org/{DOI}", src)
    return ok


def stage_verdict(screen, lab, bar_screen, bar_lab):
    """Literal two-stage reading: both stages must clear their bar."""
    return screen >= bar_screen and lab >= bar_lab


def fixture_checks():
    print("--- SYNTHETIC fixtures (invented numbers; no chemistry claim) ---")
    ok = True

    # Fixture 1: same stage scores, opposite verdicts under unstated bars.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = stage_verdict(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = stage_verdict(s, l, Fraction(4, 5), Fraction(3, 4))
    ok &= check("SYNTHETIC (7/10,3/5) passes lenient bars (1/2,1/2)", lenient is True)
    ok &= check("SYNTHETIC (7/10,3/5) fails strict bars (4/5,3/4)", strict is False)
    ok &= check("SYNTHETIC opposite verdicts for identical submission", lenient != strict)

    # Controls: unambiguous submissions agree under both bar sets.
    hi = Fraction(9, 10)
    ok &= check("SYNTHETIC control (9/10,9/10) passes both bar sets",
                stage_verdict(hi, hi, Fraction(1, 2), Fraction(1, 2))
                and stage_verdict(hi, hi, Fraction(4, 5), Fraction(3, 4)))
    z = Fraction(0)
    ok &= check("SYNTHETIC control (0,0) fails both bar sets",
                not stage_verdict(z, z, Fraction(1, 2), Fraction(1, 2))
                and not stage_verdict(z, z, Fraction(4, 5), Fraction(3, 4)))

    # Fixture 2: unresolved "lab confirmation OR expert review" disjunction.
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    ok &= check("SYNTHETIC expert-only passes OR-reading", or_reading is True)
    ok &= check("SYNTHETIC expert-only fails lab-required reading", lab_required is False)
    ok &= check("SYNTHETIC disjunction flips the verdict", or_reading != lab_required)

    # Fixture 3: unspecified stage weighting flips the ranking of two submissions.
    def weighted(x_screen, x_lab, w_screen, w_lab):
        return w_screen * x_screen + w_lab * x_lab

    # Scores on a 0..10 scale, exact integers.
    X = (9, 1)
    Y = (5, 5)
    x_a = weighted(*X, 9, 1)   # screening-heavy weighting
    y_a = weighted(*Y, 9, 1)
    x_b = weighted(*X, 1, 9)   # lab-heavy weighting
    y_b = weighted(*Y, 1, 9)
    ok &= check("SYNTHETIC weighting (9,1): X=82 > Y=50", x_a == 82 and y_a == 50 and x_a > y_a)
    ok &= check("SYNTHETIC weighting (1,9): X=18 < Y=50", x_b == 18 and y_b == 50 and x_b < y_b)
    ok &= check("SYNTHETIC rank flip across unstated weightings", (x_a > y_a) != (x_b > y_b))
    return ok


def main(argv):
    offline = "--offline" in argv
    rec = load_record()
    ok = catalog_checks(rec)
    if offline:
        ok &= fixture_checks()
    else:
        ok &= live_checks()
        ok &= fixture_checks()
    overall = ok and checks_failed == 0
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} ({checks_run - checks_failed}/{checks_run} checks)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
