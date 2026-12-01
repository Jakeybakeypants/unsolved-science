from fractions import Fraction


def phase(k, x):
    return (k * x) % 1


def main():
    # Exact direction tokens for periodic unforced Navier-Stokes shears:
    # u = -(0, cos(2 pi k x), sin(2 pi k x)) times
    # exp(-4 pi^2 nu k^2 t) / (2 pi k), with nu > 0.
    # Curl has the same positive damping and direction encoded by phase(k, x).
    n = 16
    grid = [Fraction(j, n) for j in range(n)]
    reference = tuple(phase(1, x) for x in grid)
    bound = 8
    # The k=1 direction is 2 pi-Lipschitz in torus distance d.
    # Since d <= 1, its 1/2-Holder seminorm is at most 2 pi < 8.
    print('Reference: squared 1/2-Holder seminorm is below 64.')
    for m in (1, 10, 1000):
        k = 1 + m * n
        observed = tuple(phase(k, x) for x in grid)
        assert observed == reference
        h = Fraction(1, 4 * k)
        assert phase(k, Fraction(0)) == 0
        assert phase(k, h) == Fraction(1, 4)
        # The directions are perpendicular, so squared chord distance is 2.
        # Squaring the 1/2-Holder quotient removes the square root.
        quotient_squared = 2 / h
        assert quotient_squared == 8 * k > bound ** 2
        print(f'k={k}: {n}/{n} exact grid matches at every finite time; '
              f'off-grid distance={h}; squared Holder quotient={quotient_squared} > {bound ** 2}')


if __name__ == '__main__':
    main()
