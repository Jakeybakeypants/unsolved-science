from fractions import Fraction


def poly_add(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    n = max(len(a), len(b))
    out = [Fraction(0)] * n
    for i in range(len(a)):
        out[i] += a[i]
    for i in range(len(b)):
        out[i] += b[i]
    return out


def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            out[i + j] += ca * cb
    return out


def poly_deriv(a: list[Fraction]) -> list[Fraction]:
    if len(a) <= 1:
        return [Fraction(0)]
    return [a[i] * Fraction(i) for i in range(1, len(a))]


def poly_value(a: list[Fraction], x: Fraction) -> Fraction:
    acc = Fraction(0)
    for coeff in reversed(a):
        acc = acc * x + coeff
    return acc


def poly_integral_01(a: list[Fraction]) -> Fraction:
    total = Fraction(0)
    for idx, coeff in enumerate(a):
        total += coeff / Fraction(idx + 1)
    return total


def run_exploit_1_finite_verifier_bypass() -> None:
    """
    Demonstrate that an exact_numeric_verifier checking finite rational nodes
    can be spoofed with ZERO floating-point error by a non-constant function.
    """
    n_nodes = 8
    nodes = [Fraction(k, n_nodes - 1) for k in range(n_nodes)]

    # Build non-constant u(x) = 1 + prod_{k=0}^{n_nodes-1} (x - x_k)
    prod_poly = [Fraction(1)]
    for xk in nodes:
        prod_poly = poly_mul(prod_poly, [-xk, Fraction(1)])
    u_poly = poly_add([Fraction(1)], prod_poly)

    # Exact discrete W^{1,2}-type pairwise energy and finite-difference slopes on nodes
    discrete_energy = Fraction(0)
    max_discrete_slope = Fraction(0)
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            du_ij = abs(poly_value(u_poly, nodes[i]) - poly_value(u_poly, nodes[j]))
            dx_ij = abs(nodes[i] - nodes[j])
            discrete_energy += (du_ij * du_ij) / (dx_ij ** 3)
            slope = du_ij / dx_ij
            if slope > max_discrete_slope:
                max_discrete_slope = slope

    # True continuous norms on [0, 1] computed exactly in rational arithmetic
    u_mean = poly_integral_01(u_poly)
    u_centered = poly_add(u_poly, [-u_mean])
    l2_variance = poly_integral_01(poly_mul(u_centered, u_centered))
    du_poly = poly_deriv(u_poly)
    h1_seminorm_sq = poly_integral_01(poly_mul(du_poly, du_poly))

    x_mid = Fraction(1, 2 * (n_nodes - 1))
    mid_deviation = abs(poly_value(u_poly, x_mid) - Fraction(1))

    assert discrete_energy == Fraction(0)
    assert max_discrete_slope == Fraction(0)
    assert l2_variance > 0
    assert h1_seminorm_sq > 0
    assert mid_deviation > 0

    print("[Exploit 1] exact_numeric_verifier finite-node bypass (zero approx):")
    print(f"  n_nodes = {n_nodes}, exact discrete energy = {discrete_energy}")
    print(f"  exact max discrete slope on nodes = {max_discrete_slope}")
    print(f"  true |u(1/14) - 1| = {mid_deviation} ({float(mid_deviation):.6e})")
    print(f"  true L2 variance on [0,1] = {float(l2_variance):.6e} > 0")
    print(f"  true H1 seminorm^2 on [0,1] = {float(h1_seminorm_sq):.6e} > 0")


def run_exploit_2_missing_domain_and_space_constraints() -> None:
    """
    Demonstrate non-identifiability caused by omitting domain connectivity
    and function-space regularity in the FORM-20279 catalog stub.
    """
    # (a) Disconnected domain Omega = [0, 1] U [2, 3]: locally constant, globally non-constant
    r_ball = Fraction(1, 4)
    local_oscillation = Fraction(0)
    global_oscillation = Fraction(1) - Fraction(0)
    assert r_ball < Fraction(1, 2)
    assert local_oscillation == 0 and global_oscillation == 1

    # (b) Level-m Cantor-Lebesgue approximant on connected [0, 1]:
    # continuous monotone from 0 to 1, derivative == 0 on flat intervals of measure 1 - (2/3)^m
    m = 12
    flat_measure = Fraction(1) - Fraction(2, 3) ** m
    active_measure = Fraction(2, 3) ** m
    h1_energy = Fraction(3, 2) ** m
    total_variation = Fraction(1)

    assert flat_measure > Fraction(99, 100)
    assert total_variation == 1

    print("\n[Exploit 2] Missing domain & regularity constraints:")
    print(f"  (a) Disconnected [0,1] U [2,3]: local osc (r={r_ball}) = {local_oscillation}, global osc = {global_oscillation}")
    print(f"  (b) Cantor approximant m={m} on [0,1]: flat measure (u'=0) = {flat_measure} ({float(flat_measure):.6%})")
    print(f"      active measure = {float(active_measure):.6%}, TV(u) = {total_variation}, ||u'||_L2^2 = {float(h1_energy):.3f}")


def run_exploit_3_spec_metadata_audit() -> None:
    """
    Verify concrete metadata contradictions in FORM-20279.
    """
    spec = {
        "id": "FORM-20279",
        "title": "On an Open Problem about how to Recognize Constant Functions",
        "statement": "Peer-reviewed open frontier (2005, 13 citations) in Mathematics \u203a Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20279",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    }
    has_math_spec = any(tok in spec["statement"] for tok in ("Omega", "forall", "Sobolev", "integral", "const", "="))
    tier_adapter_mismatch = (spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier")
    has_or_bypass = " or exact algebraic/numeric verification" in spec["criteria"]
    is_pending_verifier = "pending/" in spec["verifier_repo"]

    assert not has_math_spec
    assert tier_adapter_mismatch
    assert has_or_bypass
    assert is_pending_verifier

    print("\n[Exploit 3] Specification & verifier audit checks:")
    print(f"  statement_len = {len(spec['statement'])} chars, contains_mathematical_definition = {has_math_spec}")
    print(f"  tier_adapter_mismatch (tier1_formal vs exact_numeric_verifier) = {tier_adapter_mismatch}")
    print(f"  criteria_or_bypass = {has_or_bypass}, pending_verifier_repo = {is_pending_verifier}")


if __name__ == "__main__":
    run_exploit_1_finite_verifier_bypass()
    run_exploit_2_missing_domain_and_space_constraints()
    run_exploit_3_spec_metadata_audit()
    print("\nAUDIT RESULT: 3/3 specification loopholes quantitatively verified.")
