from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21323",
    "title": "On the open problem OQ. 493",
    "subfield": "Geometry & Topology",
    "statement": "Peer-reviewed open frontier (2001, 0 citations) in Mathematics › Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21323",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
    "source_url": "https://doi.org/10.5555/501655.501743",
}


def det3(u: tuple[int, int, int], v: tuple[int, int, int], w: tuple[int, int, int]) -> int:
    return (
        u[0] * (v[1] * w[2] - v[2] * w[1])
        - u[1] * (v[0] * w[2] - v[2] * w[0])
        + u[2] * (v[0] * w[1] - v[1] * w[0])
    )


def count_lattice_points_tab(a: int, b: int) -> tuple[int, int]:
    interior = 0
    boundary = 0
    z_max = max(1, a, b)
    for x in (0, 1):
        for y in (0, 1):
            for z in range(0, z_max + 1):
                l1 = Fraction(x)
                l2 = Fraction(y)
                l3 = Fraction(z - a * x - b * y)
                l0 = 1 - l1 - l2 - l3
                m = min(l0, l1, l2, l3)
                if m > 0:
                    interior += 1
                elif m == 0:
                    boundary += 1
    return interior, boundary


def count_lattice_points_reeve(r: int) -> tuple[int, int]:
    interior = 0
    boundary = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in range(0, r + 1):
                l3 = Fraction(z, r)
                l1 = x - l3
                l2 = y - l3
                l0 = 1 - l1 - l2 - l3
                m = min(l0, l1, l2, l3)
                if m > 0:
                    interior += 1
                elif m == 0:
                    boundary += 1
    return interior, boundary


def solve_pell(d: int) -> tuple[int, int]:
    a0 = math.isqrt(d)
    m, k, a = 0, 1, a0
    num1, num = 1, a0
    den1, den = 0, 1
    while num * num - d * den * den != 1:
        m = k * a - m
        k = (d - m * m) // k
        a = (a0 + m) // k
        num1, num = num, a * num + num1
        den1, den = den, a * den + den1
    return num, den


def main() -> None:
    print("=== FORM-21323 Specification Audit ===")
    has_math_predicate = any(sym in SPEC["statement"] for sym in ("=", "<", ">", "forall", "exists"))
    uses_dummy_doi = "10.5555/" in SPEC["source_url"]
    verifier_pending = "pending/" in SPEC["verifier_repo"]
    disjunctive_formal_numeric = (
        SPEC["tier"] == "tier1_formal"
        and SPEC["adapter"] == "exact_numeric_verifier"
        and " or " in SPEC["criteria"].lower()
    )
    print(f"Statement contains formal predicate: {has_math_predicate}")
    print(f"Uses non-resolving 10.5555 dummy DOI: {uses_dummy_doi} ({SPEC['source_url']})")
    print(f"Verifier unimplemented (pending): {verifier_pending} ({SPEC['verifier_repo']})")
    print(f"Tier/adapter/criteria mismatch (tier1_formal accepts numeric): {disjunctive_formal_numeric}")

    # Proof 1: Exact rational numeric verification passes 100% on 400 3D lattice simplices
    # for a false universal 3D Pick-style formula V = (B + 2*I - 3) / 6, yet fails on Reeve tetrahedra.
    passed_simplices = 0
    total_simplices = 0
    max_err_pass = Fraction(0)
    for a in range(20):
        for b in range(20):
            total_simplices += 1
            i_cnt, b_cnt = count_lattice_points_tab(a, b)
            vol_exact = Fraction(abs(det3((1, 0, a), (0, 1, b), (0, 0, 1))), 6)
            vol_conj = Fraction(b_cnt + 2 * i_cnt - 3, 6)
            err = abs(vol_exact - vol_conj)
            if err == 0:
                passed_simplices += 1
            if err > max_err_pass:
                max_err_pass = err

    reeve_failures = []
    for r in range(1, 11):
        i_cnt, b_cnt = count_lattice_points_reeve(r)
        vol_exact = Fraction(abs(det3((1, 0, 0), (0, 1, 0), (1, 1, r))), 6)
        vol_conj = Fraction(b_cnt + 2 * i_cnt - 3, 6)
        err = abs(vol_exact - vol_conj)
        if err != 0:
            reeve_failures.append((r, i_cnt, b_cnt, vol_exact, vol_conj, err))

    print("\n--- Proof 1: 3D Geometry & Topology Exact-Numeric Loophole ---")
    print(
        f"Unimodular simplices tested with exact Fraction arithmetic: "
        f"{passed_simplices}/{total_simplices} exact matches, max_error={max_err_pass}"
    )
    print(
        f"Reeve tetrahedra counterexamples (r=2 to 10): {len(reeve_failures)}/9 fail; "
        f"at r=10: I={reeve_failures[-1][1]}, B={reeve_failures[-1][2]}, "
        f"V_exact={reeve_failures[-1][3]}, V_conj={reeve_failures[-1][4]}, error={reeve_failures[-1][5]}"
    )

    # Proof 2: Exact integer arithmetic passes 50,000 consecutive cases of a false universal claim.
    n_horizon = 50_000
    passed_int = 0
    for n in range(1, n_horizon + 1):
        val = 991 * n * n + 1
        root = math.isqrt(val)
        if root * root != val:
            passed_int += 1
    x_pell, y_pell = solve_pell(991)
    assert x_pell * x_pell - 991 * y_pell * y_pell == 1
    print("\n--- Proof 2: Exact Integer Verification vs. Universal Proof ---")
    print(f"Exact non-square checks for 991*n^2 + 1 (n=1 to {n_horizon}): {passed_int}/{n_horizon} passed (0 approximation)")
    print(f"Exact Pell counterexample digits: n has {len(str(y_pell))} digits (n={y_pell})")

    # Proof 3: Continuous geometric invariants cannot be represented with zero approximation in finite rationals.
    pi_approx = Fraction(math.pi)
    pi_diff = abs(float(pi_approx) - math.pi)
    pi_cf = Fraction(math.pi).limit_denominator(10_000)
    print("\n--- Proof 3: Rational Approximation Gap for Continuous Geometric Invariants ---")
    print(f"Best rational approximation to pi with denom <= 10000: {pi_cf} (abs error = {abs(float(pi_cf) - math.pi):.3e})")
    print(f"IEEE-754 float(pi) vs exact rationalized float diff = {pi_diff:.1f}, masking 53-bit truncation error")


if __name__ == "__main__":
    main()
