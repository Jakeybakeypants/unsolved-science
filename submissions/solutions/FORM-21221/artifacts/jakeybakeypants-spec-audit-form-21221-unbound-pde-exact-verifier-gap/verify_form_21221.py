from fractions import Fraction

SPEC = {
    "id": "FORM-21221",
    "title": "PDEs and Symmetry : an Open Problem",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Analysis & PDEs",
    "statement": (
        "Peer-reviewed open frontier (2010, 0 citations) in Mathematics > "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21221",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    res = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            res[i + j] += ca * cb
    return res


def poly_deriv(p: list[Fraction]) -> list[Fraction]:
    if len(p) <= 1:
        return [Fraction(0)]
    return [p[k] * k for k in range(1, len(p))]


def compute_poly(p: list[Fraction], x: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def build_aliased_asymmetric_perturbation(
    grid: list[Fraction], order: int, scale: Fraction
) -> list[Fraction]:
    """Construct w(x) = scale * (x - 1/3) * prod_{g in grid} (x - g)^(order + 1).
    In exact rational arithmetic, w^(m)(g) == 0 for all g in grid and 0 <= m <= order,
    yet w(-x) != w(x) and w''(x) != 0 off-grid.
    """
    base = [Fraction(1)]
    for g in grid:
        base = poly_mul(base, [-g, Fraction(1)])
    vanishing = [Fraction(1)]
    for _ in range(order + 1):
        vanishing = poly_mul(vanishing, base)
    asym = [Fraction(-1, 3), Fraction(1)]
    return [c * scale for c in poly_mul(asym, vanishing)]


def main() -> None:
    required_pde_tokens = [
        "operator",
        "boundary",
        "group",
        "symmetry",
        "space",
        "domain",
    ]
    stmt_lower = SPEC["statement"].lower()
    present_tokens = [tok for tok in required_pde_tokens if tok in stmt_lower]
    is_pending_verifier = "pending" in SPEC["verification"]["verifier_repo"]

    print("=== FORM-21221 Spec Audit Quantitative Repro ===")
    print(f"Statement length: {len(SPEC['statement'])} chars")
    print(
        f"Mathematical specification tokens in statement: {present_tokens} "
        f"(0/{len(required_pde_tokens)})"
    )
    print(
        f"Verifier repo: {SPEC['verification']['verifier_repo']} "
        f"(pending={is_pending_verifier})"
    )
    print(
        f"Tier/Adapter pairing: {SPEC['verification']['tier']} + "
        f"{SPEC['verification']['adapter']}"
    )

    assert len(present_tokens) == 0, "Expected unbound catalog stub statement"
    assert is_pending_verifier, "Expected pending verifier repo"

    # Canonical 1D stationary PDE u_xx = 0 with parity symmetry u(-x) = u(x).
    # Baseline exact solution u0(x) = 1. Adversarial candidate u(x) = 1 + w(x)
    # passes exact_numeric_verifier on symmetric rational grid G with zero
    # approximation (exact Fraction(0)) while failing off-grid.
    grid = [Fraction(k, 2) for k in range(-2, 3)]
    w = build_aliased_asymmetric_perturbation(
        grid=grid, order=2, scale=Fraction(1000000)
    )
    w_xx = poly_deriv(poly_deriv(w))

    u = w[:]
    u[0] += Fraction(1)
    u_xx = w_xx

    max_grid_pde_residual = max(abs(compute_poly(u_xx, g)) for g in grid)
    max_grid_symmetry_err = max(
        abs(compute_poly(u, -g) - compute_poly(u, g)) for g in grid
    )

    x_test = Fraction(1, 4)
    off_grid_pde_residual = abs(compute_poly(u_xx, x_test))
    off_grid_symmetry_err = abs(compute_poly(u, -x_test) - compute_poly(u, x_test))

    print("\n--- Exact-Rational Hermite Aliasing Bypass (Zero Approximation) ---")
    print(f"Symmetric collocation grid ({len(grid)} points): {[str(g) for g in grid]}")
    print(f"Exact max on-grid PDE residual |u_xx(g)|: {max_grid_pde_residual}")
    print(f"Exact max on-grid symmetry error |u(-g)-u(g)|: {max_grid_symmetry_err}")
    print(
        f"Exact off-grid PDE residual at x=1/4: "
        f"{float(off_grid_pde_residual):.6e} ({off_grid_pde_residual})"
    )
    print(
        f"Exact off-grid symmetry error at x=1/4: "
        f"{float(off_grid_symmetry_err):.6e} ({off_grid_symmetry_err})"
    )

    assert max_grid_pde_residual == Fraction(0)
    assert max_grid_symmetry_err == Fraction(0)
    assert off_grid_pde_residual > Fraction(1000)
    assert off_grid_symmetry_err > Fraction(50)

    print(
        "\nAUDIT CONFIRMED: exact_numeric_verifier passes with exact Fraction(0) "
        "error on-grid while off-grid PDE residual (>1000) and symmetry "
        "violation (>50) remain unbounded."
    )


if __name__ == "__main__":
    main()
