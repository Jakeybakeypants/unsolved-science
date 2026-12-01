from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21837",
    "title": "On an Open Question of Ricceri Concerning a Kirchhoff-Type Problem",
    "statement": "Peer-reviewed open frontier (2019, 4 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21837",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
}


def check_spec_completeness() -> list[str]:
    defects = []
    if "pending/" in SPEC["verifier_repo"]:
        defects.append(f"missing_verifier: {SPEC['verifier_repo']}")
    math_tokens = ("\\int", "\\Delta", "H_0^1", "exists", "forall", "Omega", "lambda")
    if not any(tok in SPEC["statement"] for tok in math_tokens):
        defects.append("empty_problem_statement: no PDE, domain, function space, or quantifier structure")
    if SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier":
        defects.append("tier_adapter_mismatch: infinite-dimensional PDE existence conjecture paired with exact_numeric_verifier")
    return defects


def exact_manufactured_kirchhoff_residual() -> dict[str, Fraction]:
    """
    Demonstrates that without quantifiers, boundary/non-triviality constraints,
    and a formal verifier, exact_numeric_verifier ('zero approximation') is
    trivially satisfied by both u == 0 and a cherry-picked polynomial instance
    of the 1D Kirchhoff PDE: -(a + b * int_0^1 (u')^2 dx) * u'' = lam * f(x, u).
    """
    a = Fraction(1, 1)
    b = Fraction(1, 1)
    lam = Fraction(1, 1)

    # Trivial zero solution u(x) = 0 with f(x, 0) = 0
    trivial_residual = -(a + b * Fraction(0, 1)) * Fraction(0, 1) - lam * Fraction(0, 1)

    # Cherry-picked polynomial u(x) = x*(1 - x) on (0, 1)
    # u'(x) = 1 - 2x => int_0^1 (1 - 2x)^2 dx = 1/3, u''(x) = -2
    grad_l2_sq = Fraction(1, 3)
    u_second = Fraction(-2, 1)
    nonlocal_factor = a + b * grad_l2_sq
    manufactured_rhs = Fraction(8, 3)  # f(x, u) chosen as 8/3

    residuals = []
    for x_num in (1, 2, 3):
        x = Fraction(x_num, 4)
        u_val = x * (1 - x)
        if u_val <= 0:
            raise AssertionError("Expected positive interior value")
        res = -nonlocal_factor * u_second - lam * manufactured_rhs
        residuals.append(res)

    return {
        "trivial_zero_residual": trivial_residual,
        "manufactured_max_abs_residual": max(abs(r) for r in residuals),
    }


def continuous_pde_discretization_gap() -> list[tuple[int, float, float]]:
    """
    Demonstrates the converse failure: for a genuine continuous Kirchhoff
    eigenvalue problem -(a + b * int_0^1 (u')^2 dx) u'' = lam * u on (0, 1)
    with a=1, b=1 and true eigenfunction u(x) = sin(pi * x),
    exact lam = pi^2 * (1 + pi^2 / 2) is transcendental and any finite
    numerical grid yields strictly nonzero residual, violating 'zero approximation'.
    """
    a = 1.0
    b = 1.0
    exact_grad_sq = (math.pi ** 2) / 2.0
    exact_lam = (math.pi ** 2) * (a + b * exact_grad_sq)

    rows = []
    for n_interior in (10, 50, 200):
        h = 1.0 / (n_interior + 1)
        u = [math.sin(math.pi * i * h) for i in range(n_interior + 2)]
        # Discrete Dirichlet energy int_0^1 (u')^2 dx
        disc_grad_sq = sum(((u[i + 1] - u[i]) / h) ** 2 * h for i in range(n_interior + 1))
        disc_factor = a + b * disc_grad_sq
        max_res = 0.0
        for i in range(1, n_interior + 1):
            neg_u_xx = -(u[i + 1] - 2.0 * u[i] + u[i - 1]) / (h * h)
            res = abs(disc_factor * neg_u_xx - exact_lam * u[i])
            if res > max_res:
                max_res = res
        disc_lam = (4.0 / (h * h)) * (math.sin(math.pi * h / 2.0) ** 2) * disc_factor
        lam_err = abs(disc_lam - exact_lam)
        rows.append((n_interior, lam_err, max_res))
    return rows


def main() -> None:
    defects = check_spec_completeness()
    exact_exploit = exact_manufactured_kirchhoff_residual()
    grid_gaps = continuous_pde_discretization_gap()

    print("=== FORM-21837 Spec Audit Quantitative Repro ===")
    print(f"Defects detected ({len(defects)}):")
    for d in defects:
        print(f"  - {d}")

    print("\n[Exploit A] Exact rational verification ('zero approximation') on trivial/manufactured instances:")
    print(f"  trivial_zero_residual         = {exact_exploit['trivial_zero_residual']}")
    print(f"  manufactured_max_abs_residual = {exact_exploit['manufactured_max_abs_residual']}")

    print("\n[Exploit B] Transcendental continuous Kirchhoff solution vs discrete numeric verification:")
    for n_pts, lam_err, max_res in grid_gaps:
        print(f"  N={n_pts:3d}: |lam_disc - lam_exact| = {lam_err:.6e}, max_pde_residual = {max_res:.6e}")

    assert len(defects) == 3
    assert exact_exploit["trivial_zero_residual"] == Fraction(0, 1)
    assert exact_exploit["manufactured_max_abs_residual"] == Fraction(0, 1)
    assert all(max_res > 1e-4 for _, _, max_res in grid_gaps)
    print("\nAUDIT_CONFIRMED: FORM-21837 combines an unstated infinite-dimensional PDE conjecture with an incompatible exact_numeric_verifier.")


if __name__ == "__main__":
    main()
