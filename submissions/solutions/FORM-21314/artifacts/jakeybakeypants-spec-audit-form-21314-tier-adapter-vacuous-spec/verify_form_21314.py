from fractions import Fraction
import math


def audit_spec_structure():
    spec = {
        "id": "FORM-21314",
        "title": "On the open problem OQ. 609",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21314",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    math_tokens = [
        "=", "<=", ">=", "forall", "exists",
        "theorem", "conjecture", "inequality", "equation",
    ]
    statement_lower = spec["statement"].lower()
    has_predicate = any(tok in statement_lower for tok in math_tokens)
    is_pending_verifier = "pending" in spec["verifier_repo"]
    allows_numeric_for_formal = (
        spec["tier"] == "tier1_formal"
        and spec["adapter"] == "exact_numeric_verifier"
        and "numeric verification" in spec["criteria"].lower()
    )
    print("=== 1. SPECIFICATION STRUCTURAL AUDIT (FORM-21314) ===")
    print(f"Title: {spec['title']}")
    print(f"Statement contains explicit mathematical predicate: {has_predicate}")
    print(f"Verifier repo pending/unimplemented: {is_pending_verifier} ({spec['verifier_repo']})")
    print(f"Tier/Adapter mismatch (tier1_formal + exact_numeric_verifier): {allows_numeric_for_formal}")
    print(f"Local self-attestation compute_runs_on: {spec['compute_runs_on']}")
    return (not has_predicate) and is_pending_verifier and allows_numeric_for_formal


def demo_quantifier_collapse_moser():
    print("\n=== 2. QUANTIFIER COLLAPSE: MOSER'S CIRCLE CHORD REGIONS ===")
    passed_small = 0
    for n in range(1, 6):
        conjectured = 2 ** (n - 1)
        exact_regions = math.comb(n, 4) + math.comb(n, 2) + 1
        if conjectured == exact_regions:
            passed_small += 1
    n_fail = 6
    conj_6 = 2 ** (n_fail - 1)
    true_6 = math.comb(n_fail, 4) + math.comb(n_fail, 2) + 1
    print(f"Exact integer verification on n in [1, 5]: {passed_small}/5 (100.0% pass)")
    print(f"Counterexample at n={n_fail}: conjectured={conj_6} vs exact_regions={true_6} (FAIL)")


def demo_bounded_rational_false_positive():
    print("\n=== 3. EXACT RATIONAL GRID FALSE POSITIVE AROUND SQRT(2) ===")
    threshold = Fraction(1, 10**9)
    total_tested = 0
    total_passed = 0
    min_val = None
    for q in range(1, 201):
        for p in range(1, 2 * q + 1):
            if math.gcd(p, q) == 1:
                x = Fraction(p, q)
                val = (x * x - 2) ** 2
                total_tested += 1
                if val >= threshold:
                    total_passed += 1
                if min_val is None or val < min_val:
                    min_val = val
    pass_rate = 100.0 * total_passed / total_tested
    pell_counter = Fraction(577, 408)
    pell_val = (pell_counter * pell_counter - 2) ** 2
    print("Claim: for all x > 0, (x^2 - 2)^2 >= 1e-9")
    print(f"Exact Fraction checks for q <= 200 in (0, 2]: {total_passed}/{total_tested} ({pass_rate:.1f}% pass)")
    print(f"Minimum observed on q <= 200: {float(min_val):.4e} >= 1.0000e-09")
    print(f"Counterexample x = {pell_counter}: (x^2 - 2)^2 = {float(pell_val):.4e} < 1.0000e-09 (FAIL)")
    print("True geometric diagonal x = sqrt(2): (x^2 - 2)^2 = 0.0 (FAIL)")


def demo_irrational_geometry_obstruction():
    print("\n=== 4. IEEE-754 APPROXIMATION VS ZERO-APPROXIMATION CRITERIA ===")
    diag = math.sqrt(2.0)
    residual = diag * diag - 2.0
    gauss_bonnet_sphere_area = 4.0 * math.pi
    print(f"IEEE-754 float64 sqrt(2)^2 - 2 = {residual:.16e} (non-zero approximation)")
    print(f"Exact rational Fraction cannot represent irrational sqrt(2) or 4*pi ({gauss_bonnet_sphere_area:.6f})")


if __name__ == "__main__":
    structural_defect = audit_spec_structure()
    demo_quantifier_collapse_moser()
    demo_bounded_rational_false_positive()
    demo_irrational_geometry_obstruction()
    print(f"\nAUDIT VERDICT: Loophole confirmed = {structural_defect}")
