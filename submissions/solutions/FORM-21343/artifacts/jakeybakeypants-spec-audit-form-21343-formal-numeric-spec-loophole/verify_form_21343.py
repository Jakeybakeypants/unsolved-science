import math
from fractions import Fraction


def moser_circle_regions(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def false_power_two(n: int) -> int:
    return 2 ** (n - 1)


def euler_prime_poly(n: int) -> int:
    return n * n + n + 41


def is_prime(k: int) -> bool:
    if k < 2:
        return False
    for d in range(2, math.isqrt(k) + 1):
        if k % d == 0:
            return False
    return True


def best_rational_approx(x: float, max_den: int) -> Fraction:
    return Fraction(x).limit_denominator(max_den)


def main() -> None:
    spec = {
        "id": "FORM-21343",
        "title": "A solution to the open problem OQ. 407",
        "subfield": "Geometry & Topology",
        "status": "open",
        "publication_year": 2001,
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21343",
        "compute_runs_on": "contributor_local",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    print("=== FORM-21343 Specification Audit Quantitative Repro ===")
    print(f"Title: {spec['title']!r} (status={spec['status']!r})")
    print(f"Tier/Adapter: {spec['tier']} / {spec['adapter']}")
    print(f"Verifier repo: {spec['verifier_repo']} ({spec['compute_runs_on']})")
    print()

    moser_prefix = [
        Fraction(moser_circle_regions(n)) == Fraction(false_power_two(n))
        for n in range(1, 6)
    ]
    moser_full = [
        Fraction(moser_circle_regions(n)) == Fraction(false_power_two(n))
        for n in range(1, 11)
    ]
    poly_prefix = [is_prime(euler_prime_poly(n)) for n in range(40)]
    poly_at_40 = euler_prime_poly(40)

    print("[1] Quantifier Collapse (Finite Exact Checks vs Formal Proof)")
    print(
        f"  Moser circle (n=1 to 5): {sum(moser_prefix)}/{len(moser_prefix)} "
        f"exact rational matches ({100.0 * sum(moser_prefix) / len(moser_prefix):.1f}% pass)"
    )
    print(
        f"  Moser circle (n=6): true={moser_circle_regions(6)}, "
        f"false_2^(n-1)={false_power_two(6)}, exact_diff={abs(moser_circle_regions(6) - false_power_two(6))}"
    )
    print(
        f"  Moser circle (n=1 to 10): {sum(moser_full)}/{len(moser_full)} "
        f"matches; at n=10 error={abs(moser_circle_regions(10) - false_power_two(10))}"
    )
    print(
        f"  Euler prime poly n^2+n+41 (n=0 to 39): {sum(poly_prefix)}/{len(poly_prefix)} "
        f"exact prime checks pass ({100.0 * sum(poly_prefix) / len(poly_prefix):.1f}% pass)"
    )
    print(
        f"  Counterexample at n=40: {poly_at_40} = 41 * {poly_at_40 // 41} (composite)"
    )
    print()

    sqrt2_err = abs(math.sqrt(2.0) ** 2 - 2.0)
    sin_pi_err = abs(math.sin(math.pi))
    n_gon = 1_000_000
    gon_perim = 2.0 * n_gon * math.sin(math.pi / n_gon)
    gon_err = abs(gon_perim - 2.0 * math.pi)
    pi_frac = best_rational_approx(math.pi, 1_000_000)
    sqrt2_frac = best_rational_approx(math.sqrt(2.0), 1_000_000)
    pi_frac_err = abs(float(pi_frac) - math.pi)
    sqrt2_frac_sq_err = abs(sqrt2_frac * sqrt2_frac - Fraction(2))

    print("[2] Zero-Approximation Contradiction in Geometry & Topology")
    print(f"  IEEE-754 |(sqrt(2))^2 - 2| = {sqrt2_err:.3e} (> 0, fails exact check)")
    print(f"  IEEE-754 |sin(pi)| = {sin_pi_err:.3e} (> 0, fails exact check)")
    print(f"  IEEE-754 |2*10^6*sin(pi/10^6) - 2*pi| = {gon_err:.3e} (> 0)")
    print(
        f"  Best rational approx (den <= 10^6) for pi: {pi_frac}, "
        f"|approx - pi| = {pi_frac_err:.3e} (> 0)"
    )
    print(
        f"  Best rational approx (den <= 10^6) for sqrt(2): {sqrt2_frac}, "
        f"exact |(p/q)^2 - 2| = {sqrt2_frac_sq_err} = {float(sqrt2_frac_sq_err):.3e} (> 0)"
    )
    print()

    has_formal_pred = any(
        sym in spec["statement"] for sym in ("=", "<", ">", "forall", "exists", "OQ.")
    )
    print("[3] Spec Integrity & Verifier Readiness Metrics")
    print(f"  Statement length: {len(spec['statement'])} chars")
    print(f"  Statement contains formal predicate or OQ. 407 text: {has_formal_pred}")
    print(f"  Title claims existing solution ('A solution to'): {'solution' in spec['title'].lower()}")
    print(f"  Verifier pending: {'pending' in spec['verifier_repo']}")
    print("  Audit verdict: CONFIRMED SPEC LOOPHOLE")


if __name__ == "__main__":
    main()
