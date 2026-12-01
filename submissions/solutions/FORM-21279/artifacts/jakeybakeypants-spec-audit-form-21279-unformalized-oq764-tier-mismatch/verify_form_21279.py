import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21279",
    "title": "On the open problem OQ.764",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": "Peer-reviewed open frontier (2002, 0 citations) in Mathematics \u203a Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21279",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2002, 0 citations)",
            "url": "https://doi.org/10.5555/607048.607154",
        }
    ],
    "agent_prompt_hint": "Read source paper (https://doi.org/10.5555/607048.607154) for FORM-21279 (Geometry & Topology), extract a loophole-free verifiable problem statement (exact_numeric_verifier), run attempts locally, and open a PR.",
}


def audit_spec(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]
    doi_url = spec["sources"][0]["url"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    return {
        "statement_chars": len(stmt),
        "math_token_hits": math_token_hits,
        "has_pending_verifier": "pending/" in ver["verifier_repo"],
        "is_dummy_doi_prefix": "/10.5555/" in doi_url,
        "tier": ver["tier"],
        "adapter": ver["adapter"],
        "disjunctive_or_criterion": " or " in ver["criteria"].lower(),
        "local_only_compute": ver["compute_runs_on"] == "contributor_local",
    }


def check_perturbed_hadwiger_finsler(a: int, b: int, c: int, alpha: Fraction) -> tuple[bool, Fraction]:
    fa, fb, fc = Fraction(a), Fraction(b), Fraction(c)
    q = 2 * (fa * fb + fb * fc + fc * fa) - (fa * fa + fb * fb + fc * fc)
    asym = (fa - fb) ** 2 + (fb - fc) ** 2 + (fc - fa) ** 2
    lhs = q - alpha * asym
    sixteen_delta_sq = (fa + fb + fc) * (fb + fc - fa) * (fa + fc - fb) * (fa + fb - fc)
    rhs_sq = 3 * sixteen_delta_sq
    margin = lhs * lhs - rhs_sq
    ok = (lhs >= 0) and (margin >= 0)
    return ok, margin


def main() -> None:
    audit = audit_spec(SPEC)
    print("=== FORM-21279 Spec Audit ===")
    print(json.dumps(audit, indent=2))

    alpha = Fraction(1, 100)
    passed = 0
    failed = 0
    for a in range(1, 21):
        for b in range(1, a + 1):
            for c in range(1, b + 1):
                if b + c > a:
                    ok, _ = check_perturbed_hadwiger_finsler(a, b, c, alpha)
                    if ok:
                        passed += 1
                    else:
                        failed += 1

    ce_ok, ce_margin = check_perturbed_hadwiger_finsler(27, 27, 1, alpha)

    print("\n=== Exact-Numeric Verification Spoof Repro (Zero Approximation) ===")
    print(f"Triangles tested (1 <= c <= b <= a <= 20): {passed + failed}")
    print(f"Exact Fraction passes: {passed} | fails: {failed} | max_approx_error: 0")
    print(f"Bounded exact pass rate: {100.0 * passed / (passed + failed):.2f}%")
    print(f"Counterexample (27, 27, 1) passes: {ce_ok} | exact squared margin: {ce_margin} ({float(ce_margin):.4f})")

    assert audit["math_token_hits"] == 0
    assert audit["has_pending_verifier"]
    assert audit["is_dummy_doi_prefix"]
    assert audit["disjunctive_or_criterion"]
    assert passed > 0 and failed == 0
    assert not ce_ok and ce_margin < 0


if __name__ == "__main__":
    main()
