#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20241.

Live mode (default): verify the source identity (DOI title + year) via
Crossref and OpenAlex, and check the catalog record's verification spec.
Offline mode (--offline): catalog checks plus labeled SYNTHETIC exact
fixtures proving the tier3 acceptance criteria admit opposite verdicts
under unstated bars.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""
import json
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20241"
DOI = "10.18261/issn1891-1781-2013-03-04-08"
EXPECTED_TITLE = "Likestilling i akademia – Er eksellense for menn og Grand Challenges for kvinner?"
EXPECTED_YEAR = 2013

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "likestilling", "akademia", "eksellense", "kvinner", "menn",
    "gender equality", "grand challenge",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def find_record():
    here = Path(__file__).resolve()
    # artifact lives at submissions/solutions/SOC-20241/artifacts/<file>
    candidates = [p / "web/data/shards/social-sciences.json" for p in here.parents]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it, path
    raise FileNotFoundError("SOC-20241 record not found in social-sciences shard")


def catalog_checks():
    rec, shard = find_record()
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    combined = (statement + " " + criteria).lower()

    check("catalog id matches", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    check("catalog title matches", rec.get("title") == EXPECTED_TITLE, str(rec.get("title"))[:60])
    check("publication year 2013", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("spec_audit flag present", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("verifier is pending", v.get("verifier_repo") == "verifiers/pending/soc-20241", str(v.get("verifier_repo")))
    check(
        "criteria is two-stage boilerplate",
        criteria == "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        criteria[:60],
    )
    check(
        "statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier (2013,") and "Ready for anti-loophole formalization" in statement,
        statement[:60],
    )
    check(
        "verification object has zero pinning keys",
        set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(v.keys())}",
    )
    present = [t for t in PINNING_TERMS if t in combined]
    check("no pinning term in statement+criteria", present == [], f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in combined]
    check("no subject term in statement+criteria", subj == [], f"present={subj}")
    srcs = rec.get("sources") or []
    check("source DOI matches", bool(srcs) and srcs[0].get("url", "").endswith(DOI), str(srcs[0].get("url") if srcs else None))


def norm_title(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(s.lower().replace("–", "-").replace("—", "-").split()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (unsolved-science-audit)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe=""))
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            dp = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if dp:
                years.append(dp[0])
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref exact title, years={years}")
        else:
            failed += 1
            print(f"[FAILED] Crossref title_ok={title_ok} years={years} titles={titles}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")
    # OpenAlex
    try:
        data = fetch_json("https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe=""))
        title_ok = norm_title(data.get("title") or data.get("display_name") or "") == norm_title(EXPECTED_TITLE)
        year_ok = data.get("publication_year") == EXPECTED_YEAR
        wid = data.get("id")
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex {wid} exact title, year={data.get('publication_year')}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex title_ok={title_ok} year={data.get('publication_year')}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms identity", confirmed >= 1 and failed == 0, f"confirmed={confirmed} skipped={skipped} failed={failed}")


def offline_fixtures():
    print("SYNTHETIC fixtures (exact fractions; illustrative only, not measurements of the source paper):")
    # Stage scores vs unstated bars
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("synthetic scores pass lenient bars", s1 >= lenient[0] and s2 >= lenient[1], f"({s1},{s2}) vs {lenient}")
    check("synthetic scores fail strict bars (opposite verdict)", not (s1 >= strict[0] and s2 >= strict[1]), f"({s1},{s2}) vs {strict}")
    hi = (Fraction(9, 10), Fraction(9, 10))
    check("control high scores pass both bar sets", hi[0] >= strict[0] and hi[1] >= strict[1] and hi[0] >= lenient[0] and hi[1] >= lenient[1])
    lo = (Fraction(0), Fraction(0))
    check("control zero scores fail both bar sets", not (lo[0] >= lenient[0] and lo[1] >= lenient[1]))
    # Expert-only disjunction flip
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = (screening >= lenient[0]) and (lab >= lenient[1] or expert >= lenient[1])
    lab_reading = (screening >= lenient[0]) and (lab >= lenient[1])
    check("expert-only passes OR-reading of criteria", or_reading is True)
    check("expert-only fails lab-required reading (opposite verdict)", lab_reading is False)
    # Stage-weighting rank flip
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])
    x_a, y_a = wavg(x, (9, 1)), wavg(y, (9, 1))
    x_b, y_b = wavg(x, (1, 9)), wavg(y, (1, 9))
    check("rank flip: X>Y under weights (9,1)", x_a > y_a, f"X={x_a} Y={y_a}")
    check("rank flip: X<Y under weights (1,9) (opposite verdict)", x_b < y_b, f"X={x_b} Y={y_b}")


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    if offline:
        offline_fixtures()
    else:
        live_checks()
        offline_fixtures()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    ok_all = passed == total
    print(f"OVERALL: {'PASS' if ok_all else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
