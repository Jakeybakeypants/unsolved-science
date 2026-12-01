from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21176",
    "title": "Some open problems in Banach Space Theory",
    "field": "Mathematics",
    "subfield": "Analysis & PDEs",
    "statement": "Peer-reviewed open frontier (2014, 0 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21176",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}


def audit_structural_gaps() -> None:
    has_quantifier = any(tok in SPEC["statement"] for tok in ["Banach", "norm", "space", "operator", "forall", "exists", "prove", "conjecture"])
    has_disjunction = " or " in SPEC["criteria"].lower()
    is_pending = "pending/" in SPEC["verifier_repo"]
    is_plural_title = "problems" in SPEC["title"].lower()
    print("=== 1. STRUCTURAL SPECIFICATION AUDIT ===")
    print(f"Problem ID: {SPEC['id']}")
    print(f"Plural / unspecified target in title: {is_plural_title} ('{SPEC['title']}')")
    print(f"Mathematical terms in catalog statement: {has_quantifier} (word_count={len(SPEC['statement'].split())})")
    print(f"Verifier unimplemented (pending): {is_pending} ('{SPEC['verifier_repo']}')")
    print(f"Criteria disjunctive bypass ('Formal proof ... or exact numeric'): {has_disjunction}")
    assert is_plural_title and (not has_quantifier) and is_pending and has_disjunction


def demo_finite_dimensional_isometry_false_positive() -> None:
    """Exact integer check proves l1^2 is isometric to l_inf^2 (false in infinite dimensions)."""
    grid = [Fraction(i, 4) for i in range(-12, 13)]
    checked = 0
    max_err = Fraction(0)
    for a in grid:
        for b in grid:
            l1_norm = abs(a) + abs(b)
            linf_image = max(abs(a + b), abs(a - b))
            err = abs(l1_norm - linf_image)
            if err > max_err:
                max_err = err
            checked += 1
    print("\n=== 2. EXACT NUMERIC BYPASS: l1^2 ISOMETRIC TO l_inf^2 ===")
    print(f"Grid pairs tested with exact Fraction arithmetic: {checked}")
    print(f"Max norm discrepancy ||x||_1 - ||T(x)||_inf: {max_err} (exact zero)")
    print("Implication: exact_numeric_verifier confirms l1 == l_inf isometry in n=2,")
    print("whereas infinite-dimensional l1 (separable) and l_inf (non-separable) are non-isomorphic.")
    assert max_err == 0


def demo_unbounded_norm_divergence() -> None:
    """Finite-n exact norms are equivalent, masking infinite-dimensional divergence."""
    print("\n=== 3. FINITE-N EQUIVALENCE VS INFINITE-DIMENSIONAL DIVERGENCE ===")
    dims = [2, 8, 32, 128, 512]
    for n in dims:
        vec = [Fraction(1, 1) for _ in range(n)]
        l1 = sum(abs(v) for v in vec)
        linf = max(abs(v) for v in vec)
        l2_sq = sum(v * v for v in vec)
        ratio_1_inf = l1 / linf
        ratio_1_2_sq = (l1 * l1) / l2_sq
        print(f"dim n={n:3d}: ||x||_1 / ||x||_inf = {ratio_1_inf} (exact), (||x||_1 / ||x||_2)^2 = {ratio_1_2_sq} (exact)")
        assert ratio_1_inf == n and ratio_1_2_sq == n


def demo_incomplete_subspace_c00() -> None:
    """Exact rational truncation stays in c_00 while true l2 limit exits c_00 with irrational ||x||_2^2."""
    print("\n=== 4. EXACT RATIONAL TRUNCATION CANNOT CERTIFY COMPLETENESS ===")
    limit_sq = (math.pi ** 2) / 6.0
    for n in [5, 10, 20, 40]:
        norm_sq = sum(Fraction(1, k * k) for k in range(1, n + 1))
        gap = limit_sq - float(norm_sq)
        print(f"N={n:2d}: ||x^(N)||_2^2 = {float(norm_sq):.10f} (exact rational, bits={norm_sq.denominator.bit_length()}), gap_to_pi2_over_6 = {gap:.8f}")
        assert norm_sq < Fraction(2, 1)
    print(f"True infinite-dimensional limit ||x||_2^2 = pi^2/6 = {limit_sq:.10f} (transcendental; x not in c_00).")


if __name__ == "__main__":
    audit_structural_gaps()
    demo_finite_dimensional_isometry_false_positive()
    demo_unbounded_norm_divergence()
    demo_incomplete_subspace_c00()
    print("\nAUDIT RESULT: Verified 4 concrete specification and verifier loopholes in FORM-21176.")
