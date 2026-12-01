import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21122",
    "title": "On a result of Zhang and Xu concerning their open problem",
    "subfield": "Analysis & PDEs",
    "statement": (
        "Peer-reviewed open frontier (2018, 0 citations) in Mathematics \u203a "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21122",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def poly_deriv(a: list[Fraction]) -> list[Fraction]:
    if len(a) <= 1:
        return [Fraction(0)]
    return [Fraction(i) * a[i] for i in range(1, len(a))]


def poly_eval(a: list[Fraction], x: Fraction) -> Fraction:
    acc = Fraction(0)
    for coeff in reversed(a):
        acc = acc * x + coeff
    return acc


def poly_l2_sq_01(a: list[Fraction]) -> Fraction:
    sq = poly_mul(a, a)
    return sum(c / Fraction(idx + 1) for idx, c in enumerate(sq))


def audit_spec_structure() -> None:
    v = SPEC["verification"]
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "\\forall", "PDE", "integral", "derivative"]
    math_hits = sum(1 for tok in math_tokens if tok in stmt)
    has_or_bypass = " or " in v["criteria"].lower()
    is_pending = "pending" in v["verifier_repo"].lower()
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] != "lean4_verifier"
    )
    print("=== FORM-21122 SPEC STRUCTURE AUDIT ===")
    print(f"statement_chars={len(stmt)}, math_token_hits={math_hits}")
    print(f"tier={v['tier']}, adapter={v['adapter']}, tier_adapter_mismatch={tier_adapter_mismatch}")
    print(f"criteria_or_bypass={has_or_bypass}, verifier_pending={is_pending}, runs_on={v['compute_runs_on']}")


def prove_exact_numeric_evasion() -> None:
    print("\n=== PROOF 1: EXACT_NUMERIC_VERIFIER EVASION IN ANALYSIS & PDES ===")
    print("Canonical BVP on [0, 1]: u''(x) = 2, u(0)=0, u(1)=1 (true u(x) = x^2)")
    for n_nodes in (5, 7, 9):
        nodes = [Fraction(k, n_nodes - 1) for k in range(n_nodes)]
        p = [Fraction(1)]
        for xi in nodes:
            lin = [-xi, Fraction(1)]
            p = poly_mul(p, poly_mul(lin, poly_mul(lin, lin)))
        p_d1 = poly_deriv(p)
        p_d2 = poly_deriv(p_d1)
        l2_sq_p = poly_l2_sq_01(p)
        l2_sq_p_d2 = poly_l2_sq_01(p_d2)
        scale = int(1000.0 / math.sqrt(float(l2_sq_p))) + 1
        max_node_val_err = max(abs(Fraction(scale) * poly_eval(p, xi)) for xi in nodes)
        max_node_pde_res = max(abs(Fraction(scale) * poly_eval(p_d2, xi)) for xi in nodes)
        true_l2_sol_err = float(scale) * math.sqrt(float(l2_sq_p))
        true_l2_pde_res = float(scale) * math.sqrt(float(l2_sq_p_d2))
        print(
            f"N={n_nodes} rational nodes | exact_node_err={max_node_val_err} | "
            f"exact_node_pde_res={max_node_pde_res} | "
            f"continuous_L2_err={true_l2_sol_err:.2f} | "
            f"continuous_L2_pde_res={true_l2_pde_res:.2e}"
        )
        assert max_node_val_err == Fraction(0)
        assert max_node_pde_res == Fraction(0)
        assert true_l2_sol_err >= 1000.0


def prove_transcendental_impossibility() -> None:
    print("\n=== PROOF 2: ZERO-APPROXIMATION IMPOSSIBILITY FOR TRANSCENDENTAL PDES ===")
    print("Canonical 1D Dirichlet Laplacian -u'' = lambda*u on [0, 1], lambda_1 = pi^2")
    float64_bc_err = abs(math.sin(math.pi))
    target = math.pi ** 2
    approx_1e3 = Fraction(target).limit_denominator(10**3)
    approx_1e6 = Fraction(target).limit_denominator(10**6)
    err_1e3 = abs(float(approx_1e3) - target)
    err_1e6 = abs(float(approx_1e6) - target)
    print(f"float64 boundary residual |sin(pi)| = {float64_bc_err:.3e} (> 0)")
    print(f"best rational lambda (q <= 1e3): {approx_1e3}, |p/q - pi^2| = {err_1e3:.3e} (> 0)")
    print(f"best rational lambda (q <= 1e6): {approx_1e6}, |p/q - pi^2| = {err_1e6:.3e} (> 0)")
    assert float64_bc_err > 0.0
    assert err_1e3 > 0.0 and err_1e6 > 0.0


if __name__ == "__main__":
    audit_spec_structure()
    prove_exact_numeric_evasion()
    prove_transcendental_impossibility()
