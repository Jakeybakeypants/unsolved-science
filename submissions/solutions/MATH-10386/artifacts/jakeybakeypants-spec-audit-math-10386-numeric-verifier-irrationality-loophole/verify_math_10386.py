from decimal import Decimal, getcontext
from fractions import Fraction
import math

getcontext().prec = 95


def arctan_inv(x: int) -> Decimal:
    power = Decimal(1) / Decimal(x)
    x_sq = Decimal(x * x)
    total = Decimal(0)
    k = 0
    while True:
        term = power / Decimal(2 * k + 1)
        if abs(term) < Decimal("1e-92"):
            break
        total += term if k % 2 == 0 else -term
        power /= x_sq
        k += 1
    return total


def compute_pi() -> Decimal:
    return Decimal(4) * (Decimal(4) * arctan_inv(5) - arctan_inv(239))


def compute_zeta3() -> Decimal:
    total = Decimal(0)
    binom = 1
    for k in range(1, 180):
        binom = binom * 2 * (2 * k - 1) // k
        term = Decimal(1) / (Decimal(k ** 3) * Decimal(binom))
        if term < Decimal("1e-92"):
            break
        total += term if (k % 2 == 1) else -term
    return (Decimal(5) / Decimal(2)) * total


def compute_catalan(pi: Decimal) -> Decimal:
    series = Decimal(0)
    binom = 1
    for n in range(0, 180):
        if n > 0:
            binom = binom * 2 * (2 * n - 1) // n
        term = Decimal(1) / (Decimal((2 * n + 1) ** 2) * Decimal(binom))
        if term < Decimal("1e-92"):
            break
        series += term
    return (pi / Decimal(8)) * (Decimal(2) + Decimal(3).sqrt()).ln() + (Decimal(3) / Decimal(8)) * series


def bernoulli_numbers(max_n: int) -> list[Fraction]:
    b = [Fraction(0)] * (max_n + 1)
    b[0] = Fraction(1)
    for n in range(1, max_n + 1):
        s = Fraction(0)
        for j in range(n):
            s += math.comb(n + 1, j) * b[j]
        b[n] = -s / (n + 1)
    return b


def compute_euler_gamma() -> Decimal:
    n_sum = 1000
    b = bernoulli_numbers(30)
    harmonic = sum((Decimal(1) / Decimal(k) for k in range(1, n_sum + 1)), Decimal(0))
    gamma = harmonic - Decimal(n_sum).ln() - Decimal(1) / Decimal(2 * n_sum)
    n_pow = Decimal(n_sum * n_sum)
    for m in range(1, 16):
        b2m = b[2 * m]
        corr = (Decimal(b2m.numerator) / Decimal(b2m.denominator)) / (Decimal(2 * m) * n_pow)
        gamma += corr
        n_pow *= Decimal(n_sum * n_sum)
    return gamma


def find_close_rational(x: Decimal, target_err: Decimal) -> tuple[int, int, Decimal]:
    val = x
    p_prev, p_curr = 0, 1
    q_prev, q_curr = 1, 0
    for _ in range(140):
        a = int(val)
        p_next = a * p_curr + p_prev
        q_next = a * q_curr + q_prev
        p_prev, p_curr = p_curr, p_next
        q_prev, q_curr = q_curr, q_next
        err = abs(x - Decimal(p_curr) / Decimal(q_curr))
        if err < target_err:
            return p_curr, q_curr, err
        frac = val - Decimal(a)
        if frac == 0:
            break
        val = Decimal(1) / frac
    raise RuntimeError("Target precision not reached")


def main() -> None:
    pi = compute_pi()
    gamma = compute_euler_gamma()
    catalan = compute_catalan(pi)
    zeta3 = compute_zeta3()

    assert str(gamma).startswith("0.57721566490153286060651209008240243")
    assert str(catalan).startswith("0.915965594177219015054603514932")
    assert str(zeta3).startswith("1.202056903159594285399738161511")

    print("=== MATH-10386 SPEC AUDIT: QUANTITATIVE PROOF ===")
    print("1) Verifier impossibility (exact_numeric_verifier for irrationality/transcendence):")
    target = Decimal("1e-50")
    sqrt2 = Decimal(2).sqrt()
    shift = Decimal("1e-55")

    for name, val in [("gamma", gamma), ("G (Catalan)", catalan), ("zeta(3) (Apery)", zeta3)]:
        p, q, err = find_close_rational(val, target)
        f_num, f_den = float(val).as_integer_ratio()
        alg_val = Decimal(p) / Decimal(q) + sqrt2 * shift
        alg_err = abs(val - alg_val)
        print(f"  [{name}]")
        print(f"    float64 representation is an EXACT dyadic rational: {f_num} / 2^{f_den.bit_length() - 1}")
        print(f"    CF rational p/q (q={q.bit_length()}-bit) matches to {err:.2e} (< 1e-50)")
        print(f"    Degree-2 algebraic p/q + sqrt(2)*1e-55 matches to {alg_err:.2e} (< 1e-50)")

    title = "Are Euler's constant \\gamma and Catalan's constant G irrational?"
    statement = (
        "Are Euler's constant \\gamma and Catalan's constant G irrational? "
        "Are they transcendental? Is Apéry's constant \\zeta(3) transcendental?"
        "For some background on the numbers in this problem, see articles by "
        "Eric W. Weisstein at Wolfram MathWorld (all articles accessed 22 August 2024):"
    )
    title_questions = title.count("?")
    stmt_questions = statement.count("?")
    print("\n2) Multi-question bundling & truncated statement:")
    print(f"  Title questions: {title_questions} (irrationality of gamma, G)")
    print(f"  Statement questions: {stmt_questions} (irrationality of gamma, G; transcendence of gamma, G, zeta(3))")
    print(f"  Statement ends with dangling colon: {statement.endswith(':')!r} (truncated MathWorld link list)")


if __name__ == "__main__":
    main()
