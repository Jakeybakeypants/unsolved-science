import math

SPEC = {
    "id": "FORM-20331",
    "title": "Open problems: Descending cohomology, geometrically",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2014, 9 citations) in Mathematics > Number Theory. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20331",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True


def find_smooth_mod_p_point(p: int):
    if p == 3:
        # Hensel-liftable Z_3 solution: F(0, 1, 4) = 324 = 4 * 3^4, dF/dy = 12 = 4 * 3
        val = 3 * (0**3) + 4 * (1**3) + 5 * (4**3)
        df_dy = 12 * (1**2)
        return (0, 1, 4), val % 81 == 0 and df_dy % 9 != 0

    cubes = {(x * x * x) % p: x for x in range(p)}
    inv3 = pow(3, -1, p) if p != 3 else 0

    # Check z = 1 first, then z = 0
    for z in (1, 0):
        for y in range(p):
            rhs = (-4 * pow(y, 3, p) - 5 * pow(z, 3, p)) % p
            target_x3 = (rhs * inv3) % p
            if target_x3 in cubes:
                x = cubes[target_x3]
                if (x, y, z) == (0, 0, 0):
                    continue
                grad = ((9 * x * x) % p, (12 * y * y) % p, (15 * z * z) % p)
                if grad != (0, 0, 0):
                    return (x, y, z), True
    return None, False


def main() -> None:
    stmt = SPEC["statement"]
    criteria = SPEC["verification"]["criteria"]
    adapter = SPEC["verification"]["adapter"]
    tier = SPEC["verification"]["tier"]
    repo = SPEC["verification"]["verifier_repo"]

    # Defect 1: Generic boilerplate statement & plural title without a concrete problem
    has_concrete_claim = any(
        tok in stmt.lower() for tok in ("prove", "conjecture", "theorem", "cohomology", "descent", "=")
    )
    is_plural_survey = SPEC["title"].lower().startswith("open problems:")

    # Defect 2: Pending verifier & tier/adapter/criteria mismatch
    is_pending_verifier = "/pending/" in repo
    allows_disjunctive_numeric = " or exact algebraic/numeric verification" in criteria.lower()
    formal_adapter_mismatch = (tier == "tier1_formal") and (adapter == "exact_numeric_verifier")

    # Defect 3: Quantitative finite-case / local-to-global quantifier collapse under exact arithmetic
    # Exact verification on Selmer's curve 3x^3 + 4y^3 + 5z^3 = 0 passes 100% of finite prime checks
    # with zero approximation, despite a non-trivial global Brauer-Manin / descent obstruction.
    primes = [p for p in range(2, 200) if is_prime(p)]
    local_passes = 0
    for p in primes:
        pt, ok = find_smooth_mod_p_point(p)
        if ok and pt is not None:
            local_passes += 1

    print(f"Problem: {SPEC['id']} | Title: {SPEC['title']}")
    print(f"[1] Statement length={len(stmt)} chars, has_concrete_claim={has_concrete_claim}, plural_survey={is_plural_survey}")
    print(f"[2] Verifier repo='{repo}' (pending={is_pending_verifier})")
    print(f"[3] Tier/Adapter mismatch: tier={tier}, adapter={adapter}, disjunctive_or_clause={allows_disjunctive_numeric}")
    print(
        f"[4] Exact zero-approximation local check on 3x^3+4y^3+5z^3=0: "
        f"{local_passes}/{len(primes)} primes (p<=199) passed (100.0%), "
        f"yet global cohomological descent fails (no Q-solution)."
    )

    assert not has_concrete_claim
    assert is_plural_survey
    assert is_pending_verifier
    assert formal_adapter_mismatch and allows_disjunctive_numeric
    assert local_passes == len(primes)


if __name__ == "__main__":
    main()
