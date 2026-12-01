from decimal import Decimal, getcontext
from fractions import Fraction
import math


def main() -> None:
    spec = {
        "id": "FORM-21274",
        "title": "Open Problems Session",
        "subfield": "Dynamical Systems",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21274",
        "statement": (
            "Peer-reviewed open frontier (2003, 0 citations) in Mathematics "
            "Dynamical Systems. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    print("=== FORM-21274 Spec Audit Quantitative Repro ===")
    print(f"Title: {spec['title']!r} (generic session container, not a single problem)")
    print(f"Verifier repo: {spec['verifier_repo']} (unimplemented placeholder)")
    print(f"Tier / Adapter: {spec['tier']} / {spec['adapter']}")

    # 1. Vacuous / degenerate exact-numeric exploit:
    # Without a specified target equation or non-degeneracy constraint,
    # any exact fixed-point witness satisfies zero-approximation verification.
    x_deg = Fraction(3, 4)
    for _ in range(1000):
        x_deg = 4 * x_deg * (1 - x_deg)
    deg_residual = abs(x_deg - Fraction(3, 4))
    print(
        f"\n[Exploit 1 - Vacuous Exact Check] "
        f"x0=3/4 after 1000 logistic steps: x={x_deg}, "
        f"den_bits={x_deg.denominator.bit_length()}, residual={deg_residual}"
    )

    # 2. Exact-numeric bit explosion on a generic non-periodic rational orbit:
    # Logistic map f(x) = 4*x*(1-x) at x0 = 1/7.
    x_exact = Fraction(1, 7)
    print("\n[Exploit 2A - Exact Rational Bit Explosion (x0 = 1/7)]")
    for n in range(1, 16):
        x_exact = 4 * x_exact * (1 - x_exact)
        if n in (1, 4, 8, 12, 15):
            print(
                f"  n={n:2d}: numerator_bits={x_exact.numerator.bit_length():6d}, "
                f"denominator_bits={x_exact.denominator.bit_length():6d}"
            )

    extrap_bits_n50 = x_exact.denominator.bit_length() * (2 ** (50 - 15))
    print(
        f"  Extrapolated n=50 denominator size: ~{extrap_bits_n50:.3e} bits "
        f"(~{extrap_bits_n50 / (8 * 1e12):.1f} TB)"
    )

    # 3. IEEE-754 float64 divergence vs high-precision Decimal trajectory:
    getcontext().prec = 120
    x_f = 1.0 / 7.0
    x_d = Decimal(1) / Decimal(7)
    first_01 = None
    first_05 = None
    max_err = 0.0
    for n in range(1, 66):
        x_f = 4.0 * x_f * (1.0 - x_f)
        x_d = Decimal(4) * x_d * (Decimal(1) - x_d)
        err = abs(x_f - float(x_d))
        if err > max_err:
            max_err = err
        if first_01 is None and err > 0.1:
            first_01 = (n, err)
        if first_05 is None and err > 0.5:
            first_05 = (n, err)

    print("\n[Exploit 2B - Float64 vs High-Precision Divergence (x0 = 1/7)]")
    print(f"  Lyapunov exponent (4x(1-x)): ln(2) = {math.log(2):.6f}")
    print(f"  First step with error > 0.1: n={first_01[0]}, err={first_01[1]:.6f}")
    print(f"  First step with error > 0.5: n={first_05[0]}, err={first_05[1]:.6f}")
    print(f"  Max trajectory error over n=1 to 65: {max_err:.6f} on [0, 1]")


if __name__ == "__main__":
    main()
