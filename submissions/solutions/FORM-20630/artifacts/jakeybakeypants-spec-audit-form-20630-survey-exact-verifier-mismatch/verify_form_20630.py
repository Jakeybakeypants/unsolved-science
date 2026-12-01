import math
from decimal import Decimal, getcontext
from fractions import Fraction

getcontext().prec = 50


def audit_spec_structure() -> dict:
    spec = {
        "id": "FORM-20630",
        "title": "Some Open Problems in Asymptotic Geometric Analysis",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Probability Theory",
        "statement": (
            "Peer-reviewed open frontier (2018, 2 citations) in Mathematics > "
            "Probability Theory. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20630",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    math_tokens = ["forall", "exists", "sup", "inf", "vol(", "L_K", "<=", ">="]
    found_tokens = [tok for tok in math_tokens if tok in spec["statement"]]
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = " or " in spec["criteria"].lower()

    return {
        "statement_len": len(spec["statement"]),
        "math_tokens_in_statement": len(found_tokens),
        "is_pending_verifier": is_pending_verifier,
        "has_formal_or_numeric_bypass": has_or_bypass,
    }


def isotropic_constant_cube(n: int) -> tuple[Fraction, float]:
    exact_sq = Fraction(1, 12)
    return exact_sq, 1.0 / math.sqrt(12.0)


def isotropic_constant_cross_polytope(n: int) -> tuple[Fraction, float]:
    fact_n = math.factorial(n)
    exact_pow_2n = Fraction(fact_n * fact_n, (2 ** n) * (((n + 1) * (n + 2)) ** n))
    val = math.exp(math.lgamma(n + 1) / n) / math.sqrt(2.0 * (n + 1) * (n + 2))
    return exact_pow_2n, val


def isotropic_constant_ball(n: int) -> float:
    return math.exp(math.lgamma(0.5 * n + 1.0) / n) / math.sqrt(math.pi * (n + 2.0))


def isotropic_constant_simplex(n: int) -> float:
    num = math.exp(math.lgamma(n + 1) / n)
    den = ((n + 1.0) ** ((n + 1.0) / (2.0 * n))) * math.sqrt(n + 2.0)
    return num / den


def mahler_cube_exact(n: int) -> Fraction:
    return Fraction(4 ** n, math.factorial(n))


def mahler_ball_ratio(n: int) -> Decimal:
    log_num = n * math.log(math.pi) + math.lgamma(n + 1)
    log_den = n * math.log(4.0) + 2.0 * math.lgamma(0.5 * n + 1.0)
    return Decimal(str(math.exp(log_num - log_den)))


def main() -> None:
    print("=== FORM-20630 Spec Audit Quantitative Proof ===")
    spec_metrics = audit_spec_structure()
    print(f"[1] Spec completeness check: {spec_metrics}")

    print("\n[2] Exact vs Transcendental Observables & Symmetry Quantifier Ambiguity:")
    print(
        f"{'n':>3} | {'L(B_inf^n)':>10} | {'L(B_1^n)':>10} | {'L(B_2^n)':>10} | "
        f"{'L(Simplex)':>10} | {'M(B_inf^n) exact':>18} | {'M(B_2^n)/M(B_inf^n)':>19}"
    )
    max_sym_L = 0.0
    for n in [1, 2, 3, 5, 10, 15, 20]:
        _, l_inf = isotropic_constant_cube(n)
        _, l_1 = isotropic_constant_cross_polytope(n)
        l_2 = isotropic_constant_ball(n)
        l_simp = isotropic_constant_simplex(n)
        m_cube = mahler_cube_exact(n)
        m_ratio = mahler_ball_ratio(n)
        max_sym_L = max(max_sym_L, l_inf, l_1, l_2)
        m_cube_str = f"{m_cube.numerator}/{m_cube.denominator}"
        if len(m_cube_str) > 18:
            m_cube_str = f"{float(m_cube):.4e}"
        print(
            f"{n:>3} | {l_inf:>10.6f} | {l_1:>10.6f} | {l_2:>10.6f} | "
            f"{l_simp:>10.6f} | {m_cube_str:>18} | {float(m_ratio):>19.6e}"
        )

    ns = list(range(1, 21))
    sym_vals = [
        max(
            isotropic_constant_cube(n)[1],
            isotropic_constant_cross_polytope(n)[1],
            isotropic_constant_ball(n),
        )
        for n in ns
    ]

    bound_const = [0.30 for _ in ns]
    bound_polylog = [0.30 * math.sqrt(math.log(n + 1.0) / math.log(2.0)) for n in ns]
    bound_divergent = [0.30 * (1.0 + 1e-5 * (n ** 2)) for n in ns]

    pass_const = all(v <= b for v, b in zip(sym_vals, bound_const))
    pass_polylog = all(v <= b for v, b in zip(sym_vals, bound_polylog))
    pass_divergent = all(v <= b for v, b in zip(sym_vals, bound_divergent))

    triangulation_n15 = math.factorial(15)
    triangulation_n20 = math.factorial(20)

    print("\n[3] Finite exact_numeric_verifier Failures:")
    print(
        f"  - Symmetric L_p bodies (n=1 to 20) max L_K = {max_sym_L:.6f} <= 0.29 "
        "(passes false universal bound L_K <= 0.29)"
    )
    print(
        f"    Yet non-symmetric simplex L(S_20) = {isotropic_constant_simplex(20):.6f} > 0.29 "
        f"(limit 1/e = {1.0 / math.e:.6f})"
    )
    print("  - Incompatible asymptotic claims on n=1 to 20:")
    print(f"      O(1) bound passes: {pass_const}")
    print(
        f"      O(sqrt(log n)) bound passes: {pass_polylog} "
        f"(at n=10^6: {0.30 * math.sqrt(math.log(1e6 + 1.0) / math.log(2.0)):.3f})"
    )
    print(
        f"      Divergent O(n^2) bound passes: {pass_divergent} "
        f"(at n=10^6: {0.30 * (1.0 + 1e-5 * 1e12):.3e})"
    )
    print("  - Exact Kuhn triangulation simplex count for zero-approx cube volume:")
    print(f"      n=15 -> {triangulation_n15:,} simplices; n=20 -> {triangulation_n20:,} simplices")
    print(
        "  - Transcendence barrier: M(B_2^n) involves pi^n, L(B_2^n) involves "
        "pi^(-1/2)*Gamma(n/2+1)^(1/n),"
    )
    print("    impossible to verify as exact rationals without symbolic/formal proof.")

    assert spec_metrics["math_tokens_in_statement"] == 0
    assert spec_metrics["is_pending_verifier"] is True
    assert spec_metrics["has_formal_or_numeric_bypass"] is True
    assert pass_const and pass_polylog and pass_divergent
    assert max_sym_L < 0.29 < isotropic_constant_simplex(2)
    print("\nCONCLUSION: FORM-20630 spec is unidentifiable and its exact_numeric_verifier")
    print("criteria cannot certify universal asymptotic geometric analysis theorems.")


if __name__ == "__main__":
    main()
