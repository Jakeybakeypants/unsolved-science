import math
from decimal import Decimal, getcontext
from fractions import Fraction


def landau_g_n(n: int) -> Fraction:
    """Compute Landau's n-th constant G_n = sum_{k=0}^n C(-1/2, k)^2 exactly."""
    total = Fraction(0, 1)
    binom = Fraction(1, 1)
    for k in range(n + 1):
        total += binom * binom
        binom *= Fraction(-(2 * k + 1), 2 * (k + 1))
    return total


def main() -> None:
    print("MATH-10063 Spec Audit: Quantitative Verification of Loopholes")
    print("=" * 64)

    # 1. Ambiguous / conflated target constants
    bloch_upper = (
        math.gamma(1.0 / 3.0)
        * math.gamma(11.0 / 12.0)
        / (math.sqrt(1.0 + math.sqrt(3.0)) * math.gamma(1.0 / 4.0))
    )
    landau_upper = (
        math.gamma(1.0 / 3.0)
        * math.gamma(5.0 / 6.0)
        / math.gamma(1.0 / 6.0)
    )
    bloch_lower = math.sqrt(3.0) / 4.0 + 2.0e-4
    landau_lower = 0.5 + 2.0e-8
    strip_upper = math.pi / 4.0

    print("[1] Conflated target constants in problem statement:")
    print(f"    Bloch constant B bounds : ({bloch_lower:.12f}, {bloch_upper:.12f}]")
    print(f"    Landau constant L bounds: ({landau_lower:.12f}, {landau_upper:.12f}]")
    print(f"    Separation L_lower - B_upper = {landau_lower - bloch_upper:.12f} > 0")
    print(f"    Elementary strip map f(z) = 0.5*log((1+z)/(1-z)) upper bound: pi/4 = {strip_upper:.12f}")

    g_values = [landau_g_n(n) for n in range(5)]
    print(
        "    Homonymous Landau constants G_n (exact rationals):",
        ", ".join(str(g) for g in g_values),
    )

    assert bloch_upper < landau_lower < landau_upper < strip_upper

    # 2. Zero-approximation impossibility under exact_numeric_verifier
    ulp_b = math.ulp(bloch_upper)
    exact_float_b = Fraction(bloch_upper)
    perturbed_rat = exact_float_b + Fraction(1, 10**18)

    print("\n[2] Exact-vs-Float collision under exact_numeric_verifier:")
    print(f"    bloch_upper (float64)    = {bloch_upper!r}")
    print(f"    exact float64 rational   = {exact_float_b.numerator}/{exact_float_b.denominator}")
    print("    perturbed rational       = exact_float64 + 1e-18")
    print(f"    float(perturbed_rat) == bloch_upper: {float(perturbed_rat) == bloch_upper}")
    print(f"    float64 ULP at B_upper   = {ulp_b:.3e} (> 0, violating zero approximation)")
    assert float(perturbed_rat) == bloch_upper
    assert perturbed_rat != exact_float_b

    getcontext().prec = 50
    dec_diff = abs(
        Decimal(exact_float_b.numerator) / Decimal(exact_float_b.denominator)
        - Decimal(str(bloch_upper))
    )
    print(f"    |Fraction(float64) - Decimal(str)| = {dec_diff:.3e}")

    # 3. Verifier oracle paradox
    print("\n[3] Verifier oracle gap:")
    print(f"    Ahlfors-Grunsky conjectured B = {bloch_upper:.15f}")
    print(f"    Rademacher conjectured L      = {landau_upper:.15f}")
    print("    Status: Both exact values are open; no numeric oracle exists to")
    print("    verify an exact value without a tier1_formal proof (Lean 4 / Coq).")


if __name__ == "__main__":
    main()
