from fractions import Fraction


def mat_mul(a, b):
    n = len(a)
    out = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = Fraction(0)
            for k in range(n):
                s += a[i][k] * b[k][j]
            out[i][j] = s
    return out


def mat_sub(a, b):
    n = len(a)
    return [[a[i][j] - b[i][j] for j in range(n)] for i in range(n)]


def mat_max_norm(a):
    return max(abs(x) for row in a for x in row)


def pi_true(n):
    return [
        [Fraction(1), Fraction(n), Fraction(n * (n - 1), 2)],
        [Fraction(0), Fraction(1), Fraction(n)],
        [Fraction(0), Fraction(0), Fraction(1)],
    ]


def pi_spoof(n, window_n):
    m = pi_true(n)
    if abs(n) > 2 * window_n:
        excess = abs(n) - 2 * window_n
        m[0][2] += Fraction(excess ** 3)
    return m


def pi_quasi(n):
    return [
        [Fraction(1), Fraction((10 * n) // 7)],
        [Fraction(0), Fraction(1)],
    ]


def rho_exact(n):
    return [
        [Fraction(1), Fraction(10 * n, 7)],
        [Fraction(0), Fraction(1)],
    ]


def main():
    window_n = 15
    max_window_defect = Fraction(0)
    max_window_diff = Fraction(0)
    pair_count = 0

    for n in range(-window_n, window_n + 1):
        diff = mat_max_norm(mat_sub(pi_spoof(n, window_n), pi_true(n)))
        if diff > max_window_diff:
            max_window_diff = diff
        for m in range(-window_n, window_n + 1):
            pair_count += 1
            lhs = pi_spoof(n + m, window_n)
            rhs = mat_mul(pi_spoof(n, window_n), pi_spoof(m, window_n))
            defect = mat_max_norm(mat_sub(lhs, rhs))
            if defect > max_window_defect:
                max_window_defect = defect

    print(f"[1] Finite exact-numeric window [-{window_n}, {window_n}] ({pair_count} pairs):")
    print(f"    max |pi_spoof(n) - pi_true(n)| = {max_window_diff}")
    print(f"    max |pi_spoof(n+m) - pi_spoof(n)*pi_spoof(m)| = {max_window_defect}")

    print("[2] Asymptotic divergence outside finite window (pi_spoof is not a quasirep):")
    outside_defects = []
    for k in (5, 10, 20, 40):
        n = 2 * window_n + k
        lhs = pi_spoof(n + n, window_n)
        rhs = mat_mul(pi_spoof(n, window_n), pi_spoof(n, window_n))
        defect = mat_max_norm(mat_sub(lhs, rhs))
        outside_defects.append((n, defect))
        print(f"    n=m={n}: defect = {defect}")

    sublattice_defect = Fraction(0)
    sublattice_dist = Fraction(0)
    for k in range(-20, 21):
        n = 7 * k
        m = 7 * (k - 3)
        d_sub = mat_max_norm(mat_sub(pi_quasi(n + m), mat_mul(pi_quasi(n), pi_quasi(m))))
        dist_sub = mat_max_norm(mat_sub(pi_quasi(n), rho_exact(n)))
        sublattice_defect = max(sublattice_defect, d_sub)
        sublattice_dist = max(sublattice_dist, dist_sub)

    full_defect = Fraction(0)
    full_dist = Fraction(0)
    for n in range(-50, 51):
        full_dist = max(full_dist, mat_max_norm(mat_sub(pi_quasi(n), rho_exact(n))))
        for m in range(-50, 51):
            d = mat_max_norm(mat_sub(pi_quasi(n + m), mat_mul(pi_quasi(n), pi_quasi(m))))
            full_defect = max(full_defect, d)

    print("[3] Unbounded quasirep pi_quasi(n) vs exact homomorphism rho_exact(n):")
    print(f"    on sublattice 7*Z: max defect = {sublattice_defect}, max dist = {sublattice_dist}")
    print(f"    on [-50, 50]:      max defect = {full_defect}, max dist = {full_dist}")

    assert max_window_defect == Fraction(0)
    assert max_window_diff == Fraction(0)
    assert outside_defects[-1][1] > Fraction(1000000)
    assert sublattice_defect == Fraction(0) and sublattice_dist == Fraction(0)
    assert full_defect == Fraction(1) and full_dist == Fraction(6, 7)
    print("VERDICT: exact_numeric_verifier cannot decide or bound global quasirepresentation approximation.")


if __name__ == "__main__":
    main()
