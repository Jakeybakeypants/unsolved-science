import math
import json

SPEC = {
    "id": "FORM-21121",
    "title": "On some open problems of number theory",
    "statement": (
        "Peer-reviewed open frontier (2018, 0 citations) in Mathematics "
        "> Number Theory. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21121",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def fundamental_pell_solution(d: int) -> tuple[int, int]:
    """Compute minimal positive integer (x, y) with x^2 - d*y^2 = 1 via continued fraction."""
    a0 = math.isqrt(d)
    if a0 * a0 == d:
        raise ValueError("d must be nonsquare")
    m, k, a = 0, 1, a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    while p_curr * p_curr - d * q_curr * q_curr != 1:
        m = k * a - m
        k = (d - m * m) // k
        a = (a0 + m) // k
        p_prev, p_curr = p_curr, a * p_curr + p_prev
        q_prev, q_curr = q_curr, a * q_curr + q_prev
    return p_curr, q_curr


def main() -> None:
    print("=== FORM-21121 Spec Audit Reproduction ===")

    stmt_lower = SPEC["statement"].lower()
    is_catalog_placeholder = "ready for anti-loophole formalization" in stmt_lower
    is_plural_title = "problems" in SPEC["title"].lower()
    is_pending_verifier = SPEC["verification"]["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = " or exact algebraic/numeric verification" in SPEC["verification"]["criteria"].lower()

    print(f"[1] Plural unquantified title: {SPEC['title']!r} (plural={is_plural_title})")
    print(f"[1] Catalog template statement (no concrete theorem): {is_catalog_placeholder}")
    print(f"[1] Verifier pending: {SPEC['verification']['verifier_repo']!r} (pending={is_pending_verifier})")
    print(f"[1] Tier1 formal permits numeric OR-bypass: {has_or_bypass}")

    fermat_prefix = [is_prime((1 << (1 << k)) + 1) for k in range(5)]
    fermat_5 = (1 << (1 << 5)) + 1
    fermat_5_factor = 641
    assert all(fermat_prefix) and fermat_5 % fermat_5_factor == 0

    euler_poly_prefix = [is_prime(n * n + n + 41) for n in range(40)]
    euler_poly_40 = 40 * 40 + 40 + 41
    assert all(euler_poly_prefix) and euler_poly_40 == 41 * 41

    print(
        f"[2a] Fermat primes F_0 to F_4 exact check: {sum(fermat_prefix)}/5 pass (100.0%), "
        f"counterexample F_5 = {fermat_5} = {fermat_5_factor} * {fermat_5 // fermat_5_factor}"
    )
    print(
        f"[2b] Euler polynomial n^2+n+41 for n=0 to 39: {sum(euler_poly_prefix)}/40 pass (100.0%), "
        f"counterexample n=40 yields {euler_poly_40} = 41^2"
    )

    d = 61
    x_sol, y_sol = fundamental_pell_solution(d)
    exact_residual = x_sol * x_sol - d * y_sol * y_sol
    assert exact_residual == 1

    search_bound = 100_000
    found_below_bound = False
    for y_test in range(1, search_bound + 1):
        rhs = 1 + d * y_test * y_test
        x_test = math.isqrt(rhs)
        if x_test * x_test == rhs:
            found_below_bound = True
            break
    assert not found_below_bound

    float_residual = float(x_sol) * float(x_sol) - float(d) * float(y_sol) * float(y_sol)
    assert float_residual != 1.0

    print(
        f"[3a] Pell x^2 - 61*y^2 = 1 bounded check (1 <= y <= {search_bound:,}): "
        f"0 solutions found (100.0% false negative for non-existence), "
        f"true minimal y = {y_sol:,} (x = {x_sol:,}, exact residual = {exact_residual})"
    )
    print(
        f"[3b] Float64 precision loss on exact witness (x^2 > 2^53): "
        f"float residual = {float_residual} vs exact int residual = {exact_residual}"
    )

    summary_metrics = {
        "plural_title": is_plural_title,
        "catalog_template_only": is_catalog_placeholder,
        "pending_verifier": is_pending_verifier,
        "tier1_numeric_or_bypass": has_or_bypass,
        "fermat_prefix_pass_rate": 1.0,
        "euler_poly_prefix_pass_rate": 1.0,
        "pell_bounded_false_negative_rate": 1.0,
        "pell_minimal_y": y_sol,
        "pell_exact_residual": exact_residual,
        "pell_float64_residual": float_residual,
    }
    print("SUMMARY_JSON=" + json.dumps(summary_metrics))


if __name__ == "__main__":
    main()
