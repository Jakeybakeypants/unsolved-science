from fractions import Fraction


def laplacian(values):
    padded = [0, *values, 0]
    return [2 * padded[j] - padded[j - 1] - padded[j + 1]
            for j in range(1, len(values) + 1)]


def main():
    # H = I + (q A q + p A p)/2 - epsilon*q[1].
    # A is the half-line Dirichlet Laplacian; the rotor has frequency 1.
    epsilon = Fraction(1, 10)
    print('N | exact invariance residual | finite torus norm squared | minimum full-chain prefix norm squared')
    for n in (16, 64, 256, 1024, 4096):
        p = [0] * n
        q = [epsilon * (n + 1 - j) / (n + 1) for j in range(1, n + 1)]
        force = [epsilon] + [0] * (n - 1)
        residual = max(abs(x) for x in laplacian(p) +
                       [f - a for f, a in zip(force, laplacian(q))])
        assert residual == 0
        finite_norm_sq = sum(x * x for x in q)
        assert finite_norm_sq == epsilon**2 * Fraction(n * (2 * n + 1), 6 * (n + 1))

        # Any full-chain solution of A q = epsilon*e1 has q[j] = epsilon + b*j.
        # Minimize the prefix norm over every possible real slope b.
        s1 = n * (n + 1) // 2
        s2 = n * (n + 1) * (2 * n + 1) // 6
        best_slope = -epsilon * Fraction(s1, s2)
        prefix_min = epsilon**2 * (n - Fraction(s1 * s1, s2))
        assert prefix_min == sum((epsilon + best_slope * j)**2 for j in range(1, n + 1))
        assert prefix_min == epsilon**2 * Fraction(n * (n - 1), 2 * (2 * n + 1))
        assert prefix_min >= epsilon**2 * Fraction(n, 10)
        print(f'{n} | {residual} | {finite_norm_sq} | {prefix_min}')
    print('The exact prefix lower bound grows at least as N/1000, ruling out every square-summable solution of A q = epsilon*e1.')


if __name__ == '__main__':
    main()
