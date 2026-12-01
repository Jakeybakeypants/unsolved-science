import math
from fractions import Fraction


SPEC = {
    "id": "FORM-21832",
    "title": "25 open questions about vector bundles and their moduli",
    "subfield": "Number Theory",
    "scinet_subfield_id": "mathematics__number-theory",
    "statement": (
        "Peer-reviewed open frontier (2022, 4 citations) in Mathematics > "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21832",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def true_moduli_dim(genus: int, rank: int, degree: int) -> int:
    """Exact dimension of M_C(r, d) for smooth projective curves (g >= 1)."""
    if genus == 1:
        return math.gcd(rank, degree)
    return rank * rank * (genus - 1) + 1


def conjectured_moduli_dim(genus: int, rank: int, degree: int) -> int:
    """Naive universal formula valid for g >= 2 or gcd(r, d) = 1 at g = 1."""
    return rank * rank * (genus - 1) + 1


def hrr_p3_rank2(c1: int, c2: int, twist: int) -> Fraction:
    """Exact Hirzebruch-Riemann-Roch Euler characteristic chi(P^3, E(k))."""
    tc1 = c1 + 2 * twist
    tc2 = c2 + twist * c1 + twist * twist
    num = (tc1 ** 3 - 3 * tc1 * tc2) + 6 * (tc1 ** 2 - 2 * tc2) + 11 * tc1 + 12
    return Fraction(num, 6)


def main() -> None:
    num_questions = 25
    ambiguous_subsets = (1 << num_questions) - 1
    stmt_len = len(SPEC["statement"])
    has_disjunctive_escape = " or " in SPEC["criteria"].lower()
    is_pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")

    # Exploit 1: Coprime-regime exact numeric verification passes a false universal claim.
    coprime_checked = 0
    coprime_passed = 0
    coprime_max_err = Fraction(0)
    full_checked = 0
    full_failed = 0
    worst_rel_err = Fraction(0)

    for g in range(1, 6):
        for r in range(1, 7):
            for d in range(0, 6):
                pred = Fraction(conjectured_moduli_dim(g, r, d))
                truth = Fraction(true_moduli_dim(g, r, d))
                err = abs(pred - truth)
                full_checked += 1
                if err != 0:
                    full_failed += 1
                    rel = err / truth
                    if rel > worst_rel_err:
                        worst_rel_err = rel
                if math.gcd(r, d) == 1:
                    coprime_checked += 1
                    if err == 0:
                        coprime_passed += 1
                    if err > coprime_max_err:
                        coprime_max_err = err

    # Exploit 2: Exact rational integrality on P^3 holds identically for all (c1, c2)
    # with c1*c2 even, proving nothing about bundle existence, stability, or splitting.
    hrr_checked = 0
    hrr_integer = 0
    hrr_max_frac_residual = Fraction(0)
    for c1 in range(-4, 6):
        for c2 in range(-10, 10):
            if (c1 * c2) % 2 != 0:
                continue
            for k in range(-5, 6):
                val = hrr_p3_rank2(c1, c2, k)
                residual = abs(val - round(val))
                hrr_checked += 1
                if residual == 0:
                    hrr_integer += 1
                if residual > hrr_max_frac_residual:
                    hrr_max_frac_residual = residual

    print(f"=== SPEC AUDIT: {SPEC['id']} ===")
    print(f"Title question count: {num_questions} | Specified in statement: 0")
    print(f"Ambiguous non-empty target subsets (2^25 - 1): {ambiguous_subsets:,}")
    print(f"Generic boilerplate statement length: {stmt_len} chars")
    print(f"Tier/Adapter mismatch: tier={SPEC['tier']}, adapter={SPEC['adapter']}")
    print(f"Pending verifier: {is_pending_verifier} ({SPEC['verifier_repo']})")
    print(f"Criteria disjunctive 'or' bypass present: {has_disjunctive_escape}")
    print(f"Misclassified subfield: '{SPEC['subfield']}' (vector bundles/moduli are Algebraic Geometry)")
    print()
    print("[Exploit 1] Coprime cherry-pick under exact_numeric_verifier:")
    print(f"  Coprime grid (gcd(r,d)=1): {coprime_passed}/{coprime_checked} passed, max_err={coprime_max_err}")
    print(f"  Full grid (g in 1..5): {full_failed}/{full_checked} counterexamples, worst_rel_err={float(worst_rel_err):.4f}")
    print()
    print("[Exploit 2] Exact HRR integrality tautology on P^3 (zero-approx bypass):")
    print(f"  Exact integer checks: {hrr_integer}/{hrr_checked} passed, max_residual={hrr_max_frac_residual}")


if __name__ == "__main__":
    main()
