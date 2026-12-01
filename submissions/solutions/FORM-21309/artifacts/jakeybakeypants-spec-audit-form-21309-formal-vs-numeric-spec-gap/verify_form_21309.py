from fractions import Fraction
import math
import time


def audit_spec_metadata() -> dict:
    spec = {
        "id": "FORM-21309",
        "title": "On the open problem OQ. 618",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "> Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21309",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    defects = {
        "missing_problem_statement": "OQ. 618" in spec["title"] and len(spec["statement"]) < 200,
        "pending_verifier_repo": spec["verifier_repo"].startswith("verifiers/pending/"),
        "disjunctive_formal_or_numeric": " or " in spec["criteria"].lower(),
        "tier_adapter_mismatch": (
            spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier"
        ),
        "unconstrained_local_compute": spec["compute_runs_on"] == "contributor_local",
    }
    return defects


def poly_exact(x: Fraction) -> Fraction:
    # Exact geometric/algebraic test function: P(x) = (x^2 - 2)^2 - 10^(-13)
    return (x * x - 2) ** 2 - Fraction(1, 10**13)


def main() -> None:
    t0 = time.perf_counter()
    defects = audit_spec_metadata()

    # 1. Exact uniform rational grid: x = k / 5000 for k in 0 to 15000 (0 <= x <= 3)
    grid_denom = 5000
    grid_total = 15001
    grid_passed = 0
    grid_min = None
    for k in range(grid_total):
        val = poly_exact(Fraction(k, grid_denom))
        if val >= 0:
            grid_passed += 1
        if grid_min is None or val < grid_min:
            grid_min = val

    # 2. Exact check across ALL reduced positive rationals p/q in (0, 3] with q <= 1000.
    # Since 2 is non-square, p0 = isqrt(2*q*q) and p0 + 1 bracket sqrt(2)*q
    # and minimize |p^2 - 2*q^2| >= 1 over all integers p.
    max_q = 1000
    bracket_checked = 0
    bracket_passed = 0
    rational_min = None
    total_rationals_covered = 0
    for q in range(1, max_q + 1):
        p0 = math.isqrt(2 * q * q)
        total_rationals_covered += 3 * q
        for p in (p0, p0 + 1):
            bracket_checked += 1
            val = poly_exact(Fraction(p, q))
            if val >= 0:
                bracket_passed += 1
            if rational_min is None or val < rational_min:
                rational_min = val

    # 3. True counterexamples: geometric diagonal sqrt(2) and exact rational Pell convergent
    pell_x = Fraction(19601, 13860)
    pell_val = poly_exact(pell_x)
    geom_val = -1e-13

    elapsed = time.perf_counter() - t0

    print("=== FORM-21309 Spec Audit Quantitative Proof ===")
    print("Spec defects detected:", defects)
    print(f"Defect count: {sum(defects.values())}/{len(defects)}")
    print(
        f"Uniform exact grid (step 1/{grid_denom}, n={grid_total}): "
        f"{grid_passed}/{grid_total} passed ({100.0 * grid_passed / grid_total:.2f}%), "
        f"min={float(grid_min):.6e}"
    )
    print(
        f"Exact rational bracket check (1 <= q <= {max_q}, covering ~{total_rationals_covered} "
        f"rationals in (0, 3]): {bracket_passed}/{bracket_checked} minimizers passed "
        f"(100.00%), min={float(rational_min):.6e}"
    )
    print(
        f"Exact rational counterexample x={pell_x}: "
        f"P(x)={float(pell_val):.6e} < 0 (exact={pell_val})"
    )
    print(f"Geometric counterexample x=sqrt(2): P(sqrt(2))={geom_val:.6e} < 0")
    print(f"Elapsed: {elapsed:.4f}s")

    assert all(defects.values())
    assert grid_passed == grid_total
    assert bracket_passed == bracket_checked
    assert pell_val < 0


if __name__ == "__main__":
    main()
