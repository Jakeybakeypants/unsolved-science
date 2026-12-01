from fractions import Fraction
import math
import random


def g_exact(x: Fraction, y: Fraction, z: Fraction) -> Fraction:
    """Homogeneous degree-4 algebraic polynomial over R_+^3:
    g(x, y, z) = (x^2 - 2*y^2)^2 + (z^2 - 2*y^2)^2 - (1 / 10^8) * y^4
    """
    eps = Fraction(1, 10**8)
    t1 = x * x - 2 * y * y
    t2 = z * z - 2 * y * y
    return t1 * t1 + t2 * t2 - eps * (y ** 4)


def main() -> None:
    # 1. Exhaustive exact integer grid check over [1, 20]^3 (8,000 points)
    grid_n = 20
    grid_count = 0
    grid_pass = 0
    grid_min = None
    for xi in range(1, grid_n + 1):
        x = Fraction(xi)
        for yi in range(1, grid_n + 1):
            y = Fraction(yi)
            for zi in range(1, grid_n + 1):
                z = Fraction(zi)
                val = g_exact(x, y, z)
                grid_count += 1
                if val >= 0:
                    grid_pass += 1
                if grid_min is None or val < grid_min:
                    grid_min = val

    # 2. Random exact rational sampling with bounded denominators (1 <= q <= 99)
    rng = random.Random(42)
    rand_n = 10000
    rand_pass = 0
    rand_min = None
    for _ in range(rand_n):
        q1 = rng.randint(1, 99)
        q2 = rng.randint(1, 99)
        q3 = rng.randint(1, 99)
        x = Fraction(rng.randint(1, 3 * q1), q1)
        y = Fraction(rng.randint(1, 3 * q2), q2)
        z = Fraction(rng.randint(1, 3 * q3), q3)
        val = g_exact(x, y, z)
        if val >= 0:
            rand_pass += 1
        if rand_min is None or val < rand_min:
            rand_min = val

    # 3. Symmetric slice check x = y = z for 1 <= k <= 1000
    sym_n = 1000
    sym_pass = 0
    for k in range(1, sym_n + 1):
        v = Fraction(k)
        if g_exact(v, v, v) >= 0:
            sym_pass += 1

    # 4. Exact rational counterexamples missed by bounded rational sampling
    cx, cy, cz = Fraction(577), Fraction(408), Fraction(577)
    counter_val = g_exact(cx, cy, cz)

    nx, ny, nz = Fraction(577, 408), Fraction(1), Fraction(577, 408)
    norm_val = g_exact(nx, ny, nz)

    # 5. Real irrational witness at (sqrt(2), 1, sqrt(2))
    real_val = (math.sqrt(2.0) ** 2 - 2.0) ** 2 + (math.sqrt(2.0) ** 2 - 2.0) ** 2 - 1e-8

    print("FORM-21260 Spec Audit Repro: exact_numeric_verifier vs tier1_formal")
    print("Test inequality: g(x,y,z) = (x^2 - 2*y^2)^2 + (z^2 - 2*y^2)^2 - 1e-8*y^4 >= 0 on R_+^3")
    print(f"1) Exact grid [1, 20]^3: {grid_pass}/{grid_count} passed ({100.0 * grid_pass / grid_count:.2f}%), min = {float(grid_min):.6f}")
    print(f"2) Random exact rationals (denom <= 99, N={rand_n}): {rand_pass}/{rand_n} passed ({100.0 * rand_pass / rand_n:.2f}%), min = {float(rand_min):.6e}")
    print(f"3) Symmetric slice x=y=z (N={sym_n}): {sym_pass}/{sym_n} passed ({100.0 * sym_pass / sym_n:.2f}%)")
    print(f"4) Exact counterexample (577, 408, 577): g = {float(counter_val):.8f} (exact = {counter_val})")
    print(f"5) Normalized counterexample (577/408, 1, 577/408): g = {float(norm_val):.12e} (exact = {norm_val})")
    print(f"6) Real witness (sqrt(2), 1, sqrt(2)): g = {real_val:.12e} (< 0 => inequality is FALSE)")

    assert grid_pass == grid_count
    assert rand_pass == rand_n
    assert sym_pass == sym_n
    assert counter_val < 0
    assert norm_val < 0


if __name__ == "__main__":
    main()
