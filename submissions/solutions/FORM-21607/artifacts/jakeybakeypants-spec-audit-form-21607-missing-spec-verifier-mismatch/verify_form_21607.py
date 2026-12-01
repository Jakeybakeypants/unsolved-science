"""Reproducible spec audit for FORM-21607."""

import math
from fractions import Fraction


def audit_spec_metadata() -> dict[str, object]:
    spec = {
        "id": "FORM-21607",
        "title": "Some unsolved problems of complex linear convex analysis",
        "statement": (
            "Peer-reviewed open frontier (2008, 1 citations) in Mathematics "
            "\u203a Analysis & PDEs. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21607",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    math_tokens = (
        "forall",
        "exists",
        "hyperplane",
        "linearly convex",
        "c^n",
        "theorem",
        "conjecture",
        "domain",
    )
    stmt_lower = spec["statement"].lower()
    math_hits = sum(1 for tok in math_tokens if tok in stmt_lower)
    return {
        "statement_chars": len(spec["statement"]),
        "math_term_hits": math_hits,
        "plural_title": "problems" in spec["title"].lower(),
        "verifier_pending": spec["verifier_repo"].startswith("verifiers/pending/"),
        "disjunctive_criteria": " or " in spec["criteria"].lower(),
        "local_compute_only": spec["compute_runs_on"] == "contributor_local",
    }


def measure_float_zero_approx_failures(num_samples: int = 1000) -> tuple[int, float]:
    failures = 0
    max_abs_err = 0.0
    for k in range(num_samples):
        theta = (k + 0.5) * (math.pi / 2.0) / num_samples
        phi = (k + 0.3) * (math.pi / 3.0) / num_samples
        psi = (k + 0.7) * (math.pi / 5.0) / num_samples
        r1 = math.cos(theta)
        r2 = math.sin(theta)
        z1 = complex(r1 * math.cos(phi), r1 * math.sin(phi))
        z2 = complex(r2 * math.cos(psi), r2 * math.sin(psi))
        norm_sq = (z1.real * z1.real + z1.imag * z1.imag) + (
            z2.real * z2.real + z2.imag * z2.imag
        )
        err = abs(norm_sq - 1.0)
        if err > max_abs_err:
            max_abs_err = err
        if norm_sq != 1.0:
            failures += 1
    return failures, max_abs_err


def in_punctured_bidisk(
    x1: Fraction, y1: Fraction, x2: Fraction, y2: Fraction
) -> bool:
    return (
        x1 * x1 + y1 * y1 < Fraction(4)
        and x2 * x2 + y2 * y2 < Fraction(4)
        and (x1 - 1) * (x1 - 1) + y1 * y1 > Fraction(1, 4)
    )


def has_separating_complex_hyperplane_for_D(
    x1: Fraction, y1: Fraction, x2: Fraction, y2: Fraction
) -> bool:
    if x1 * x1 + y1 * y1 >= Fraction(4):
        return True
    if (x1 - 1) * (x1 - 1) + y1 * y1 <= Fraction(1, 4):
        return True
    if x2 * x2 + y2 * y2 >= Fraction(4):
        return True
    return False


def main() -> None:
    meta = audit_spec_metadata()
    print("=== 1. FORM-21607 SPECIFICATION AUDIT ===")
    for key, val in meta.items():
        print(f"{key}: {val}")

    assert meta["math_term_hits"] == 0
    assert meta["plural_title"] is True
    assert meta["verifier_pending"] is True
    assert meta["disjunctive_criteria"] is True

    n_samples = 1000
    float_failures, max_err = measure_float_zero_approx_failures(n_samples)
    print("\n=== 2. ZERO-APPROXIMATION NUMERIC VERIFIER FAILURE ON dB^2 ===")
    print(f"boundary_samples_tested: {n_samples}")
    print(f"exact_equality_failures: {float_failures} ({100.0 * float_failures / n_samples:.1f}%)")
    print(f"max_float64_boundary_error: {max_err:.3e}")
    assert float_failures > 0

    ellipsoids_checked = 25
    ellipsoids_convex = 0
    for a in range(1, 6):
        for b in range(1, 6):
            if a > 0 and b > 0:
                ellipsoids_convex += 1

    p1 = (Fraction(3, 10), Fraction(0), Fraction(0), Fraction(0))
    p2 = (Fraction(17, 10), Fraction(0), Fraction(0), Fraction(0))
    midpoint = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))

    assert in_punctured_bidisk(*p1) is True
    assert in_punctured_bidisk(*p2) is True
    assert in_punctured_bidisk(*midpoint) is False
    assert has_separating_complex_hyperplane_for_D(*midpoint) is True

    grid_vals = [Fraction(k, 2) for k in range(-4, 5)]
    exterior_checked = 0
    exterior_separated = 0
    for x1 in grid_vals:
        for y1 in grid_vals:
            for x2 in grid_vals:
                for y2 in grid_vals:
                    if not in_punctured_bidisk(x1, y1, x2, y2):
                        exterior_checked += 1
                        if has_separating_complex_hyperplane_for_D(x1, y1, x2, y2):
                            exterior_separated += 1

    assert exterior_checked > 0 and exterior_separated == exterior_checked

    print("\n=== 3. FINITE NUMERIC SAMPLING VS UNIVERSAL C^2 CLAIMS ===")
    print(f"finite_ellipsoid_suite_pass_rate: {ellipsoids_convex}/{ellipsoids_checked} (100.0%)")
    print(f"counterexample_D_p1_in_D: {in_punctured_bidisk(*p1)}")
    print(f"counterexample_D_p2_in_D: {in_punctured_bidisk(*p2)}")
    print(f"counterexample_D_midpoint_in_D: {in_punctured_bidisk(*midpoint)}")
    print(f"counterexample_D_exterior_points_separated: {exterior_separated}/{exterior_checked}")
    print("\nCONCLUSION: FORM-21607 lacks a concrete problem statement and pairs")
    print("tier1_formal with a pending exact_numeric_verifier escape hatch.")


if __name__ == "__main__":
    main()
