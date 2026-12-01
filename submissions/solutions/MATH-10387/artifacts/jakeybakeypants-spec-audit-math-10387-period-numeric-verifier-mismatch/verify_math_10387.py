import math
from decimal import Decimal, ROUND_FLOOR, getcontext


def arctan_inv(k: int, terms: int = 120) -> Decimal:
    inv_k = Decimal(1) / Decimal(k)
    inv_k2 = inv_k * inv_k
    power = inv_k
    total = Decimal(0)
    for n in range(terms):
        term = power / Decimal(2 * n + 1)
        if n % 2 == 0:
            total += term
        else:
            total -= term
        power *= inv_k2
    return total


def compute_pi() -> Decimal:
    return Decimal(4) * (Decimal(4) * arctan_inv(5) - arctan_inv(239))


def compute_e(terms: int = 90) -> Decimal:
    total = Decimal(1)
    fact = Decimal(1)
    for n in range(1, terms):
        fact *= Decimal(n)
        total += Decimal(1) / fact
    return total


def floor_to_scale(x: Decimal, digits: int) -> Decimal:
    scale = Decimal(10) ** digits
    return (x * scale).to_integral_value(rounding=ROUND_FLOOR) / scale


def main() -> None:
    getcontext().prec = 100
    pi_dec = compute_pi()
    e_dec = compute_e()
    inv_pi_dec = Decimal(1) / pi_dec

    print("=== MATH-10387 Spec Audit Repro ===")
    print("Problem: Which transcendental numbers are (exponential) periods?")
    print("Verification spec: tier1_formal + exact_numeric_verifier (zero approximation)")
    print()

    target = inv_pi_dec
    print("1. Numeric indistinguishability across algebraic, period, and exp-period classes:")
    for n in (15, 30, 60):
        q_n = floor_to_scale(target, n)
        eps = Decimal(10) ** (-(n + 2))
        p_n = q_n + pi_dec * eps
        e_n = q_n + e_dec * eps

        err_q = abs(q_n - target)
        err_p = abs(p_n - target)
        err_e = abs(e_n - target)
        diff_pe = abs(p_n - e_n)
        float_collapse = (float(q_n) == float(p_n) == float(e_n) == float(target))

        print(
            f"  Precision 10^-{n:2d}: |q-target|={err_q:.2e}, |p-target|={err_p:.2e}, "
            f"|e_p-target|={err_e:.2e}, |p-e_p|={diff_pe:.2e}, float64_identical={float_collapse}"
        )

    pi_float = math.pi
    e_float = math.e
    m_pi, k_pi = pi_float.as_integer_ratio()
    m_e, k_e = e_float.as_integer_ratio()
    pi_err = abs(Decimal(m_pi) / Decimal(k_pi) - pi_dec)
    e_err = abs(Decimal(m_e) / Decimal(k_e) - e_dec)
    print()
    print("2. Impossibility of exact numeric representation (zero approximation) for transcendentals:")
    print(f"  float64(pi) = {m_pi} / {k_pi} (rational, hence NOT transcendental), error = {pi_err:.3e}")
    print(f"  float64(e)  = {m_e} / {k_e} (rational, hence NOT transcendental), error = {e_err:.3e}")

    steps = 10000
    dx = 1.0 / steps
    simpson_sum = math.exp(0.0) + math.exp(1.0)
    for i in range(1, steps):
        coeff = 4.0 if i % 2 == 1 else 2.0
        simpson_sum += coeff * math.exp(i * dx)
    e_integral = 1.0 + (dx / 3.0) * simpson_sum
    print()
    print("3. Class conflation ('(exponential) periods'):")
    print(f"  e = 1 + int_0^1 exp(x) dx = {e_integral:.15f} (known in EP, conjectured NOT in P)")
    print(f"  Numeric diff from math.e  = {abs(e_integral - math.e):.3e}")
    print("  Conclusion: exact_numeric_verifier cannot separate Q, P\\Q_bar, and EP\\Q_bar,")
    print("  cannot represent transcendentals with zero approximation, and cannot verify")
    print("  an unformalized classification over an uncountable set (|R\\Q_bar| = c > aleph_0 = |EP|).")


if __name__ == "__main__":
    main()
