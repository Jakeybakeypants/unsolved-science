import math
import time


SPEC = {
    "id": "FORM-21310",
    "title": "On the open problem OQ. 507, II.",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21310",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def poly_exact_div_monic(num: list[int], den: list[int]) -> list[int]:
    rem = list(num)
    deg_d = len(den) - 1
    q_len = len(rem) - deg_d
    quot = [0] * q_len
    for i in range(q_len - 1, -1, -1):
        c = rem[i + deg_d]
        quot[i] = c
        if c != 0:
            for j in range(deg_d + 1):
                rem[i + j] -= c * den[j]
    if any(r != 0 for r in rem):
        raise ValueError("Polynomial division left a nonzero remainder")
    while len(quot) > 1 and quot[-1] == 0:
        quot.pop()
    return quot


def compute_cyclotomic_polys(limit_n: int) -> dict[int, list[int]]:
    phis: dict[int, list[int]] = {}
    for n in range(1, limit_n + 1):
        poly = [-1] + [0] * (n - 1) + [1]
        for d in range(1, n):
            if n % d == 0:
                poly = poly_exact_div_monic(poly, phis[d])
        phis[n] = poly
    return phis


def main() -> None:
    t0 = time.perf_counter()

    tier = SPEC["verification"]["tier"]
    adapter = SPEC["verification"]["adapter"]
    criteria = SPEC["verification"]["criteria"]
    verifier_repo = SPEC["verification"]["verifier_repo"]
    statement = SPEC["statement"]

    has_tier_adapter_mismatch = (
        tier == "tier1_formal"
        and adapter == "exact_numeric_verifier"
        and "or exact algebraic/numeric verification" in criteria
    )
    has_pending_verifier = verifier_repo.startswith("verifiers/pending/")
    math_tokens = ["=", "<", "forall", "exists", "theorem", "conjecture", "manifold", "OQ. 507"]
    statement_formula_tokens = [tok for tok in math_tokens if tok in statement]

    print("=== FORM-21310 Spec Audit Verification ===")
    print(f"tier={tier}, adapter={adapter}")
    print(f"tier_adapter_disjunction_mismatch={has_tier_adapter_mismatch}")
    print(f"pending_verifier={has_pending_verifier} ({verifier_repo})")
    print(f"statement_formula_tokens_found={len(statement_formula_tokens)} (len={len(statement)} chars)")

    moser_pass = 0
    for n in range(1, 6):
        regions = math.comb(n, 4) + math.comb(n, 2) + 1
        if regions == 2 ** (n - 1):
            moser_pass += 1
    r6 = math.comb(6, 4) + math.comb(6, 2) + 1
    print(
        f"[Quantifier Collapse A - Circle Regions] "
        f"exact_pass_1_to_5={moser_pass}/5 (error=0), counterexample n=6: R(6)={r6} != {2**5}"
    )
    assert moser_pass == 5 and r6 == 31 and r6 != 32

    phis = compute_cyclotomic_polys(105)
    cyclo_pass = 0
    for n in range(1, 105):
        if max(abs(c) for c in phis[n]) <= 1:
            cyclo_pass += 1
    max_abs_105 = max(abs(c) for c in phis[105])
    print(
        f"[Quantifier Collapse B - Cyclotomic Bound] "
        f"exact_pass_1_to_104={cyclo_pass}/104 (error=0), counterexample n=105: max|c|={max_abs_105}"
    )
    assert cyclo_pass == 104 and max_abs_105 == 2

    pell_limit = 200_000
    pell_pass = 0
    for n in range(1, pell_limit + 1):
        val = 61 * n * n + 1
        r = math.isqrt(val)
        if r * r != val:
            pell_pass += 1
    n_ce = 226_153_980
    m_ce = 1_766_319_049
    assert 61 * n_ce * n_ce + 1 == m_ce * m_ce
    print(
        f"[Quantifier Collapse C - Pell 61*n^2+1] "
        f"exact_pass_1_to_{pell_limit}={pell_pass}/{pell_limit} (error=0), "
        f"counterexample n={n_ce}: 61*n^2+1 == {m_ce}^2"
    )
    assert pell_pass == pell_limit

    platonic_solids = [
        ("tetrahedron", 4, 6, 4),
        ("cube", 8, 12, 6),
        ("octahedron", 6, 12, 8),
        ("dodecahedron", 20, 30, 12),
        ("icosahedron", 12, 30, 20),
    ]
    euler_residuals = [abs((v - e + f) - 2) for _, v, e, f in platonic_solids]
    print(
        f"[Unbound Target Check - Euler Polyhedra] "
        f"exact_pass={sum(r == 0 for r in euler_residuals)}/{len(platonic_solids)}, "
        f"max_abs_error={max(euler_residuals)}"
    )
    assert max(euler_residuals) == 0

    elapsed = time.perf_counter() - t0
    print(f"elapsed_seconds={elapsed:.4f}")


if __name__ == "__main__":
    main()
