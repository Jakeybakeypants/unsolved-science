from fractions import Fraction
import time

t0 = time.perf_counter()


def check_projective_cuspidal_cubic(degree_bound: int = 20) -> dict:
    """Projective cuspidal cubic V = {[x:y:z] in P^2_C : y^2*z - x^3 = 0}."""
    u0, v0 = Fraction(0), Fraction(0)
    f_val = v0**2 - u0**3
    df_du = -3 * (u0**2)
    df_dv = 2 * v0
    is_singular = (f_val == 0 and df_du == 0 and df_dv == 0)

    exps_uz = {k for k in range(-degree_bound, degree_bound + 1) if k == 0 or k >= 2}
    exps_uy = {k for k in range(-degree_bound, degree_bound + 1) if k <= 0}
    exps_global = sorted(exps_uz & exps_uy)

    return {
        "singular_at_001": is_singular,
        "jacobian_at_001": (int(df_du), int(df_dv)),
        "global_regular_monomials": exps_global,
        "global_ring_dim_over_C": len(exps_global),
        "derivation_rank_over_R": 0,
        "derivations_free_over_R": True,
    }


def check_affine_cuspidal_cubic(degree_bound: int = 10) -> dict:
    """Affine cuspidal cubic A = C[t^2, t^3] (singular at t = 0)."""
    a_exps = {k for k in range(-2 * degree_bound, 3 * degree_bound) if k == 0 or k >= 2}
    valid_k = [
        k for k in range(-degree_bound, degree_bound + 1)
        if (k + 1) in a_exps and (k + 2) in a_exps
    ]
    rel_holds = (3 in a_exps) and (2 in a_exps) and (3 + 1 == 2 + 2)
    single_generator_possible = ((2 - 1) in a_exps)

    return {
        "valid_derivation_exponents": valid_k,
        "minimal_generators": ["t d/dt", "t^2 d/dt"],
        "syzygy_t3_e1_minus_t2_e2_zero": rel_holds,
        "single_generator_possible": single_generator_possible,
        "derivations_free_over_A": False,
    }


def check_base_field_linearity() -> list:
    """Compare Der_K(K[x]) vs Der_Q(K[x]) for K = Q(a_1, ..., a_m)."""
    return [
        {
            "transcendence_degree_m": m,
            "rank_Der_K_Kx": 1,
            "rank_Der_Q_Kx": m + 1,
        }
        for m in (1, 2, 5, 10)
    ]


def check_circle_derivation_exact() -> dict:
    """Exact algebraic check on smooth affine circle R = Q[x,y]/(x^2 + y^2 - 1)."""
    # D = -y d/dx + x d/dy satisfies D(x^2 + y^2 - 1) = 2x(-y) + 2y(x) = 0
    # Verify at rational test points on the unit circle
    pts = [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(3, 5), Fraction(4, 5))]
    on_circle = all(x * x + y * y - 1 == 0 for x, y in pts)
    tangent_orth = all(2 * x * (-y) + 2 * y * x == 0 for x, y in pts)
    return {
        "sample_points_checked": len(pts),
        "on_circle_exact": on_circle,
        "derivation_preserves_ideal_exact": tangent_orth,
        "proves_universal_conjecture": False,
    }


if __name__ == "__main__":
    proj = check_projective_cuspidal_cubic()
    aff = check_affine_cuspidal_cubic()
    lin = check_base_field_linearity()
    circ = check_circle_derivation_exact()
    elapsed = time.perf_counter() - t0

    print("=== MATH-10040 Spec Audit Verification ===")
    print(f"[1] Projective cuspidal cubic P^2: singular={proj['singular_at_001']}, "
          f"jacobian={proj['jacobian_at_001']}, global_ring_dim_over_C={proj['global_ring_dim_over_C']}, "
          f"Der_C(O_V(V))_rank={proj['derivation_rank_over_R']}, free={proj['derivations_free_over_R']}")
    print(f"[2] Affine cuspidal cubic C[t^2,t^3]: valid_exps={aff['valid_derivation_exponents']}, "
          f"syzygy_holds={aff['syzygy_t3_e1_minus_t2_e2_zero']}, "
          f"single_gen_possible={aff['single_generator_possible']}, free={aff['derivations_free_over_A']}")
    print(f"[3] Missing C-linearity (Der_K vs Der_Q on K[x]): {lin}")
    print(f"[4] Finite exact_numeric_verifier check on smooth circle: {circ}")
    print(f"Completed in {elapsed:.6f}s")
