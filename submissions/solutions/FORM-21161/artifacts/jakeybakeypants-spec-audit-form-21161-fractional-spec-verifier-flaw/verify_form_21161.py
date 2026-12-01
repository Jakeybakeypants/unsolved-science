import decimal
import math


def decimal_pi(prec: int = 60) -> decimal.Decimal:
    with decimal.localcontext() as ctx:
        ctx.prec = prec + 12
        eps = decimal.Decimal(10) ** (-(prec + 10))

        def arctan(inv_x: int) -> decimal.Decimal:
            x_sq = decimal.Decimal(inv_x * inv_x)
            term = decimal.Decimal(1) / decimal.Decimal(inv_x)
            total = term
            k = 1
            while True:
                term = -term / x_sq
                add = term / decimal.Decimal(2 * k + 1)
                total += add
                if abs(add) < eps:
                    break
                k += 1
            return total

        pi_val = 4 * (4 * arctan(5) - arctan(239))
    with decimal.localcontext() as ctx:
        ctx.prec = prec
        return +pi_val


def midpoint_rl_integral_half(n_steps: int, x: float = 1.0) -> float:
    # Composite midpoint quadrature of I^{1/2}(t) at t=x:
    # (1 / sqrt(pi)) * int_0^x (x - t)^(-1/2) * t dt
    h = x / n_steps
    acc = 0.0
    for i in range(n_steps):
        t = (i + 0.5) * h
        acc += ((x - t) ** -0.5) * t
    return (h * acc) / math.sqrt(math.pi)


def main() -> None:
    print("=== FORM-21161 Spec Audit Quantitative Verification ===")
    print()

    # 1. Operator unidentifiability: Riemann-Liouville vs Caputo on f(t) = 1
    alpha = 0.5
    x = 1.0
    d_rl_const = (x ** (-alpha)) / math.gamma(1.0 - alpha)
    d_caputo_const = 0.0
    print("[1] Fractional Operator Definition Ambiguity (alpha=0.5, x=1.0, f(t)=1):")
    print(f"    Riemann-Liouville D_RL^0.5(1) = {d_rl_const:.12f}")
    print(f"    Caputo            D_C^0.5(1)  = {d_caputo_const:.12f}")
    print(f"    Absolute discrepancy          = {abs(d_rl_const - d_caputo_const):.12f}")
    print()

    # 2. Cherry-picking / metric gaming in exact_numeric_verifier
    # Composition identity D_C^0.5(D_C^0.5 f) == f' holds on f(x)=x but fails on f(x)=sqrt(x)
    d_caputo_sq_linear = 1.0
    d1_linear = 1.0
    d_caputo_sq_sqrt = 0.0  # D_C^0.5(x^0.5) = sqrt(pi)/2 (constant), derivative is 0
    d1_sqrt = 0.5
    print("[2] Exact-Numeric Gaming on Composition Law D_C^0.5(D_C^0.5 f) == f':")
    print(f"    Cherry-picked f(x)=x      : error = {abs(d_caputo_sq_linear - d1_linear):.12f} (passes)")
    print(f"    Continuous   f(x)=sqrt(x) : error = {abs(d_caputo_sq_sqrt - d1_sqrt):.12f} (fails)")
    print()

    # 3. Tier/adapter mismatch: exact numeric verification with zero approximation
    # Even for f(t) = t, I^0.5(t)(1) = 4 / (3 * sqrt(pi)) is transcendental
    with decimal.localcontext() as ctx:
        ctx.prec = 50
        pi_50 = decimal_pi(50)
        exact_50 = decimal.Decimal(4) / (decimal.Decimal(3) * pi_50.sqrt())
        float64_val = 4.0 / (3.0 * math.sqrt(math.pi))
        float64_err = abs(decimal.Decimal.from_float(float64_val) - exact_50)

    print("[3] Exactness Impossibility in IEEE-754 float64 & Quadrature (I^0.5(t) at x=1):")
    print(f"    Exact 50-digit value : {str(exact_50)[:28]}")
    print(f"    IEEE-754 float64 val : {float64_val:.17f}")
    print(f"    float64 rounding err : {float(float64_err):.3e} (> 0, violates zero approximation)")
    for n in (10, 100, 1000, 10000):
        approx = midpoint_rl_integral_half(n, x=1.0)
        quad_err = abs(approx - float64_val)
        print(f"    Midpoint N={n:<5d}     : approx={approx:.8f}, err={quad_err:.3e}")
    print()

    # 4. n-Dimensional Riesz potential normalization singularity at alpha -> n (n=1)
    print("[4] n-Dimensional Riesz Normalization Singularity (n=1, alpha -> 1-):")
    for eps in (0.1, 0.01, 0.001, 0.0001):
        a = 1.0 - eps
        c_1_a = math.gamma((1.0 - a) / 2.0) / ((2.0 ** a) * math.sqrt(math.pi) * math.gamma(a / 2.0))
        print(f"    alpha={a:.4f} -> c_{{1,alpha}} = {c_1_a:10.4f} (diverges as alpha -> n=1)")


if __name__ == "__main__":
    main()
