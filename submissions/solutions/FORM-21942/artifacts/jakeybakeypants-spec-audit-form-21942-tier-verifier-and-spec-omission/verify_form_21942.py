"""Spec audit reproducer for FORM-21942 (Neutrosophic Ring Theory).
Demonstrates: (1) missing problem/axiom specification and pending verifier,
(2) tier1_formal vs exact_numeric_verifier finite-ring reward-hacking, and
(3) structural collapse / axiom ambiguity across neutrosophic ring variants.
"""

import itertools
import math

SPEC = {
    "id": "FORM-21942",
    "title": "A Study Of Some Interesting Open Questions In Neutrosophic Ring Theory",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2020, 0 citations) in Mathematics > Number Theory. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21942",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def check_spec_defects() -> dict:
    has_pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    has_disjunctive_criteria = " or " in SPEC["criteria"].lower()
    has_formal_vs_numeric_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )
    has_math_content = any(
        tok in SPEC["statement"].lower()
        for tok in ("ring", "ideal", "neutrosophic", "indeterminacy", "conjecture", "prove")
    )
    misclassified_subfield = (
        "Ring Theory" in SPEC["title"] and SPEC["subfield"] == "Number Theory"
    )
    return {
        "pending_verifier": has_pending_verifier,
        "disjunctive_criteria_bypass": has_disjunctive_criteria,
        "tier_adapter_mismatch": has_formal_vs_numeric_mismatch,
        "missing_mathematical_statement": not has_math_content,
        "misclassified_subfield": misclassified_subfield,
    }


def zn_i_unit_bias_demo() -> list[tuple[int, int, int, float]]:
    """For R(I) = {a + bI : a, b in Z_n, I^2 = I}, evaluate the false universal
    conjecture C1: 'Every unit of R(I) belongs to R (i.e., b == 0).'
    Returns (n, total_units, units_with_b_zero, pass_rate_on_Zn).
    """
    results = []
    for n in range(2, 8):
        elems = [(a, b) for a in range(n) for b in range(n)]

        def mul(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
            a, b = x
            c, d = y
            return ((a * c) % n, (a * d + b * c + b * d) % n)

        units = []
        for x in elems:
            if any(mul(x, y) == (1, 0) for y in elems):
                units.append(x)
        trivial_units = [x for x in units if x[1] == 0]
        rate = len(trivial_units) / len(units)
        results.append((n, len(units), len(trivial_units), rate))
    return results


def verify_m2_z2_collapse() -> tuple[int, int]:
    """Verify over non-commutative R = M_2(Z_2) that central R(I) (I^2 = I)
    is exactly isomorphic to R x R via phi(a + bI) = (a, a + b).
    """
    mats = list(itertools.product([0, 1], repeat=4))

    def m_add(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[int, ...]:
        return (x[0] ^ y[0], x[1] ^ y[1], x[2] ^ y[2], x[3] ^ y[3])

    def m_mul(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[int, ...]:
        return (
            (x[0] & y[0]) ^ (x[1] & y[2]),
            (x[0] & y[1]) ^ (x[1] & y[3]),
            (x[2] & y[0]) ^ (x[3] & y[2]),
            (x[2] & y[1]) ^ (x[3] & y[3]),
        )

    r_i = [(a, b) for a in mats for b in mats]
    phi_images = {(a, m_add(a, b)) for a, b in r_i}
    if len(phi_images) != len(r_i):
        raise AssertionError("phi is not bijective")

    checked_pairs = 0
    mismatches = 0
    for a, b in r_i:
        for c, d in r_i:
            sum_ri = (m_add(a, c), m_add(b, d))
            prod_ri = (
                m_mul(a, c),
                m_add(m_mul(a, d), m_add(m_mul(b, c), m_mul(b, d))),
            )
            pa0, pa1 = a, m_add(a, b)
            pc0, pc1 = c, m_add(c, d)
            lhs_sum = (sum_ri[0], m_add(sum_ri[0], sum_ri[1]))
            rhs_sum = (m_add(pa0, pc0), m_add(pa1, pc1))
            lhs_prod = (prod_ri[0], m_add(prod_ri[0], prod_ri[1]))
            rhs_prod = (m_mul(pa0, pc0), m_mul(pa1, pc1))
            if lhs_sum != rhs_sum or lhs_prod != rhs_prod:
                mismatches += 1
            checked_pairs += 1
    return checked_pairs, mismatches


def z3_axiom_ambiguity_audit() -> dict[str, dict[str, int]]:
    """Over Z_3, measure ring invariants under three omitted indeterminacy axioms:
    I^2 = I (idempotent), I^2 = 0 (nilpotent), I^2 = -1 (2 mod 3, imaginary).
    """
    n = 3
    elems = [(a, b) for a in range(n) for b in range(n)]
    zero = (0, 0)
    one = (1, 0)
    out = {}
    for label, i_sq in (("I^2 = I", 1), ("I^2 = 0", 0), ("I^2 = -1", 2)):

        def mul(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
            a, b = x
            c, d = y
            if label == "I^2 = I":
                return ((a * c) % n, (a * d + b * c + b * d) % n)
            return ((a * c + i_sq * b * d) % n, (a * d + b * c) % n)

        units = 0
        nonzero_zd = 0
        nonzero_nilp = 0
        for x in elems:
            if x == zero:
                continue
            if any(mul(x, y) == one for y in elems):
                units += 1
            if any(y != zero and mul(x, y) == zero for y in elems):
                nonzero_zd += 1
            p = x
            for _ in range(1, 5):
                if p == zero:
                    nonzero_nilp += 1
                    break
                p = mul(p, x)
        out[label] = {
            "units": units,
            "nonzero_zero_divisors": nonzero_zd,
            "nonzero_nilpotents": nonzero_nilp,
        }
    return out


def main() -> None:
    print("=== FORM-21942 Spec Audit Repro ===")
    defects = check_spec_defects()
    for k, v in defects.items():
        print(f"defect.{k}: {v}")

    print("\n[1] Finite-Ring Gaming of exact_numeric_verifier (false claim: all units have b=0):")
    for n, total_u, triv_u, rate in zn_i_unit_bias_demo():
        expected_phi = sum(1 for k in range(1, n) if math.gcd(k, n) == 1)
        print(
            f"  Z_{n}(I): units={total_u}, units_with_b0={triv_u}, "
            f"exact_numeric_pass_rate={rate:.4f} (1/phi(n)={1.0/expected_phi:.4f})"
        )

    pairs, mismatches = verify_m2_z2_collapse()
    print(
        f"\n[2] Structural Collapse on M_2(Z_2)(I) ~= M_2(Z_2) x M_2(Z_2): "
        f"checked_pairs={pairs}, mismatches={mismatches}"
    )

    print("\n[3] Unspecified Indeterminacy Axiom Invariants over Z_3(I):")
    amb = z3_axiom_ambiguity_audit()
    for axiom, stats in amb.items():
        print(f"  {axiom}: {stats}")


if __name__ == "__main__":
    main()
