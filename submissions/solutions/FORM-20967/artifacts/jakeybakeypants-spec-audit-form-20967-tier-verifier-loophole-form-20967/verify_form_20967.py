from decimal import Decimal, getcontext
from fractions import Fraction
import json
import math


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "\\forall", "\\exists", "\\partial", "\\nabla", "integral", "lim"]
    found_tokens = [t for t in math_tokens if t in stmt]
    criteria = spec["verification"]["criteria"]
    has_or_bypass = " or " in criteria.lower()
    is_pending_verifier = "pending/" in spec["verification"]["verifier_repo"]
    return {
        "statement_chars": len(stmt),
        "math_tokens_found": len(found_tokens),
        "tier": spec["verification"]["tier"],
        "adapter": spec["verification"]["adapter"],
        "is_pending_verifier": is_pending_verifier,
        "has_formal_bypass_disjunction": has_or_bypass,
    }


def check_quantifier_collapse() -> dict:
    # Universal claim P(x) = (x^2 - 2)^2 - 1e-9 >= 0 on [0, 2]
    # Checked on N = 10001 exact rational grid points x_k = k / 5000
    eps = Fraction(1, 10**9)
    n_grid = 10001
    grid_failures = 0
    min_grid_val = None
    for k in range(n_grid):
        x = Fraction(k, 5000)
        val = (x * x - 2) ** 2 - eps
        if min_grid_val is None or val < min_grid_val:
            min_grid_val = val
        if val < 0:
            grid_failures += 1

    x_ce = Fraction(141421, 100000)
    ce_val = (x_ce * x_ce - 2) ** 2 - eps
    return {
        "grid_points_checked": n_grid,
        "grid_failures_exact_fraction": grid_failures,
        "min_grid_value_float": float(min_grid_val),
        "counterexample_x": str(x_ce),
        "counterexample_value_float": float(ce_val),
        "counterexample_is_negative": ce_val < 0,
    }


def check_float64_zero_approx_flaws() -> dict:
    # 1. False negatives on true algebraic identity (x + 0.1)^2 - (x^2 + 0.2x + 0.01) == 0
    n_pts = 1000
    false_negatives = 0
    max_spurious_err = 0.0
    for k in range(n_pts):
        x_f = k / 100.0
        res_f = (x_f + 0.1) ** 2 - (x_f * x_f + 0.2 * x_f + 0.01)
        x_q = Fraction(k, 100)
        res_q = (x_q + Fraction(1, 10)) ** 2 - (x_q * x_q + Fraction(1, 5) * x_q + Fraction(1, 100))
        if res_q == 0 and res_f != 0.0:
            false_negatives += 1
            if abs(res_f) > max_spurious_err:
                max_spurious_err = abs(res_f)

    # 2. False positives on false identity via IEEE-754 cancellation and underflow
    false_positives_cancel = 0
    for k in range(1, 101):
        x_f = float(k) / 10.0
        if (1.0 + 1e-17 * x_f) - 1.0 == 0.0:
            false_positives_cancel += 1

    underflow_val = 1e-200 * 1e-200
    exact_underflow = Fraction(1, 10**400)
    return {
        "true_identity_grid_points": n_pts,
        "float64_false_negatives": false_negatives,
        "float64_false_negative_rate": false_negatives / n_pts,
        "max_spurious_residual": max_spurious_err,
        "false_identity_points": 100,
        "float64_false_positives_cancellation": false_positives_cancel,
        "underflow_float64_equals_zero": underflow_val == 0.0,
        "underflow_exact_nonzero": exact_underflow != 0,
    }


def check_transcendental_pde_residual() -> dict:
    # 1D Dirichlet eigenmode u(x) = sin(pi * x): boundary condition u(n) = 0 for integer n
    getcontext().prec = 50
    boundary_residuals = [abs(math.sin(math.pi * n)) for n in range(1, 11)]
    return {
        "pde_boundary_points_tested": len(boundary_residuals),
        "float64_nonzero_boundary_count": sum(1 for r in boundary_residuals if r != 0.0),
        "max_float64_boundary_residual": max(boundary_residuals),
        "decimal50_pi_sample": str(Decimal("3.14159265358979323846264338327950288419716939937510")),
    }


def main() -> None:
    spec = {
        "id": "FORM-20967",
        "title": "On an open problem of Gui, Xu and Wang",
        "subfield": "Analysis & PDEs",
        "statement": (
            "Peer-reviewed open frontier (2026, 0 citations) in Mathematics > Analysis & PDEs. "
            "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-20967",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
                "with zero approximation, submitted via reproducible PR."
            ),
        },
    }
    report = {
        "problem_id": "FORM-20967",
        "spec_completeness_audit": audit_spec_completeness(spec),
        "quantifier_collapse_exploit": check_quantifier_collapse(),
        "float64_zero_approx_flaws": check_float64_zero_approx_flaws(),
        "transcendental_pde_barrier": check_transcendental_pde_residual(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
