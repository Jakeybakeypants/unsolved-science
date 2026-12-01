from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21269",
    "title": "RECENT ADVANCES AND OPEN PROBLEMS IN FIRST-RETURN ANALYSIS",
    "subfield": "Dynamical Systems",
    "statement": "Peer-reviewed open frontier (2005, 0 citations) in Mathematics > Dynamical Systems. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21269",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
}


def sign_q_sqrt2(u: Fraction, v: Fraction) -> int:
    """Exact sign of u + v*sqrt(2) for rational u, v."""
    if u == 0 and v == 0:
        return 0
    if u >= 0 and v >= 0:
        return 1
    if u <= 0 and v <= 0:
        return -1
    diff = u * u - 2 * v * v
    if u > 0:
        return 1 if diff > 0 else -1
    return -1 if diff > 0 else 1


def step_circle_q_sqrt2(
    xa: Fraction, xb: Fraction, aa: Fraction, ab: Fraction
) -> tuple[Fraction, Fraction]:
    """Exact T_alpha(x) = (x + alpha) mod 1 in Q(sqrt(2))."""
    na = xa + aa
    nb = xb + ab
    if sign_q_sqrt2(na - 1, nb) >= 0:
        na -= 1
    return na, nb


def in_interval_q_sqrt2(xa: Fraction, xb: Fraction, length: Fraction) -> bool:
    """Exact check for x in [0, length) in Q(sqrt(2))."""
    return sign_q_sqrt2(xa, xb) >= 0 and sign_q_sqrt2(xa - length, xb) < 0


def first_return_time_q_sqrt2(
    x0: Fraction, aa: Fraction, ab: Fraction, length: Fraction, max_steps: int
) -> int | None:
    """Exact first-return time tau_A(x0) = inf{n >= 1 : T^n(x0) in [0, length)}."""
    xa, xb = x0, Fraction(0)
    for n in range(1, max_steps + 1):
        xa, xb = step_circle_q_sqrt2(xa, xb, aa, ab)
        if in_interval_q_sqrt2(xa, xb, length):
            return n
    return None


def audit_spec_metadata() -> None:
    print("=== FORM-21269 SPECIFICATION AUDIT ===")
    is_pending = "pending" in SPEC["verifier_repo"]
    has_or_bypass = " or " in SPEC["criteria"].lower()
    has_no_quantifiers = all(
        tok not in SPEC["statement"].lower()
        for tok in ("for all", "forall", "exists", "prove", "theorem", "conjecture", "bound")
    )
    print(f"verifier_repo pending/unimplemented : {is_pending} ({SPEC['verifier_repo']})")
    print(f"tier1_formal OR-bypass to numeric   : {has_or_bypass} (adapter={SPEC['adapter']})")
    print(f"local-only verification             : {SPEC['compute_runs_on']}")
    print(f"generic statement lacks math claims : {has_no_quantifiers} (len={len(SPEC['statement'])})")


def demo_dynamical_first_return_exploit() -> None:
    print("\n=== EXPLOIT 1: EXACT-ARITHMETIC FINITE-GRID & HORIZON BLINDNESS ===")
    target_length = Fraction(3, 10)

    # Exact rational rotation alpha_0 = 1/3
    aa_rat = Fraction(1, 3)
    ab_rat = Fraction(0)
    sample_a = [Fraction(i, 1000) for i in range(300)]
    rat_returns = [
        first_return_time_q_sqrt2(x, aa_rat, ab_rat, target_length, max_steps=100)
        for x in sample_a
    ]
    assert all(tau == 3 for tau in rat_returns)
    rat_mean = Fraction(sum(rat_returns), len(rat_returns))
    rat_integral_estimate = target_length * rat_mean

    # Measure of points on [0, 1) that NEVER return to A under alpha_0 = 1/3
    full_grid = [Fraction(i, 1000) for i in range(1000)]
    never_hit = sum(
        1
        for x in full_grid
        if first_return_time_q_sqrt2(x, aa_rat, ab_rat, target_length, max_steps=100) is None
    )
    print(
        f"Rational grid alpha=1/3 on A=[0, 0.3): {len(sample_a)}/{len(sample_a)} exact "
        f"tau_A(x)={rat_mean} (0 error vs false claim tau_A==3)"
    )
    print(
        f"False Kac integral on alpha=1/3: int_A tau_A dmu = {float(rat_integral_estimate):.4f} "
        f"(non-ergodic: {never_hit}/1000 grid points never enter A)"
    )

    # Arbitrarily close exact algebraic irrational: alpha_eps = 1/3 + 1e-6 * sqrt(2)
    aa_irr = Fraction(1, 3)
    ab_irr = Fraction(1, 10**6)
    eps_dist = float(ab_irr) * math.sqrt(2)
    boundary_x = Fraction(2999, 10000)
    tau_irr = first_return_time_q_sqrt2(
        boundary_x, aa_irr, ab_irr, target_length, max_steps=50000
    )
    assert tau_irr is not None
    ratio = tau_irr / float(rat_mean)
    print(
        f"Irrational perturbation alpha=1/3 + 1e-6*sqrt(2) (|delta|={eps_dist:.6e}): "
        f"exact tau_A(0.2999) = {tau_irr} ({ratio:.1f}x rational value!)"
    )
    print(
        f"Any exact_numeric_verifier capped at N_max <= {tau_irr - 1} steps fails to detect "
        f"return and cannot refute bounded-return claims on rational grids."
    )


def demo_real_analysis_grid_exploit() -> None:
    print("\n=== EXPLOIT 2: DENSE-SET PATHOLOGY IN FIRST-RETURN REAL ANALYSIS ===")
    n_pts = 1000
    rational_grid = [Fraction(i, n_pts) for i in range(n_pts)]
    irrational_grid = [(Fraction(i, n_pts), Fraction(1, 10000)) for i in range(n_pts)]

    # Target smooth function f(x) = 0 vs Dirichlet indicator g(x) = 1_{R \ Q}(x)
    def f_smooth(_x: object) -> Fraction:
        return Fraction(0)

    def g_dirichlet(x: object) -> Fraction:
        return Fraction(0) if isinstance(x, Fraction) else Fraction(1)

    rat_errors = [abs(g_dirichlet(x) - f_smooth(x)) for x in rational_grid]
    irr_errors = [abs(g_dirichlet(x) - f_smooth(x)) for x in irrational_grid]
    print(
        f"Exact Fraction verifier ({n_pts} rational points): "
        f"max |g - f| = {max(rat_errors)}, L1_grid = {Fraction(sum(rat_errors), n_pts)}"
    )
    print(
        f"Actual irrational / Lebesgue discrepancy ({n_pts} Q(sqrt(2))\Q points): "
        f"max |g - f| = {max(irr_errors)}, L1_true = {Fraction(sum(irr_errors), n_pts)}"
    )


if __name__ == "__main__":
    audit_spec_metadata()
    demo_dynamical_first_return_exploit()
    demo_real_analysis_grid_exploit()
