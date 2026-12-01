from fractions import Fraction as F
from math import comb, prod


def derivative(p):
    return [i * p[i] for i in range(1, len(p))]


def audit(n):
    # Interval [0, pi], delay 3*pi/8, and v = (2*t - pi - delay)/b.
    # The support has width b and is inside (delay, pi), since pi > 3.
    b = F(1, n + 1)
    assert b < F(9, 8) and b < F(15, 8)
    f = [F(0)] * (4 * n + 2)
    for r in range(2 * n + 1):
        f[2 * r + 1] = F((-1) ** r * comb(2 * n, r))

    # Zero endpoint jets justify every integration by parts below.
    d = f[:]
    for _ in range(2 * n):
        assert sum(d) == 0
        assert sum((-1) ** i * c for i, c in enumerate(d)) == 0
        d = derivative(d)

    modes = [F(2 * j + 1, 2) for j in range(n + 1)]
    roots = [(b * k) ** 2 for k in modes[:n]]
    p = f[:]
    for root in roots:
        dd = derivative(derivative(p))
        p = [root * c for c in p]
        for i, c in enumerate(dd):
            p[i] += c
    assert any(p) and all(c == 0 for c in p[::2])
    norm_bound = sum(abs(c) for c in p)
    scale = 4 * max(F(1), norm_bound)
    assert norm_bound / scale <= F(1, 4)

    # q(t) = p(v)/scale on the support, zero elsewhere.
    # DD is unchanged identically: its kernel is even in v and p is odd.
    # DN correction at lambda=k*k is b/(4*k*scale) times the sine
    # transform of p. Integration by parts factors that transform.
    def multiplier(k):
        return prod(root - (b * k) ** 2 for root in roots)

    checked = [k * k for k in modes[:n] if multiplier(k) == 0]
    assert len(checked) == n
    assert all(y - x >= 2 for x, y in zip(modes, modes[1:])) is False
    squares = [k * k for k in modes]
    assert all(y - x >= 2 for x, y in zip(squares, squares[1:]))

    # At the next free eigenvalue the sine transform of f is nonzero:
    # sin(z) >= z/2 for 0 <= z <= 1, and f is nonnegative on [0, 1].
    k = modes[-1]
    assert 0 < b * k < 1 and multiplier(k) != 0
    moment = sum(F(2) * c / (i + 2) for i, c in enumerate(f) if i % 2)
    assert moment > 0
    gap = b * b * abs(multiplier(k)) * moment / (8 * scale)
    assert gap > 0
    print(f'N={n}: DD characteristic unchanged identically by oddness')
    print('Exact common DN prefix:', ', '.join(map(str, checked)))
    print(f'At next free DN eigenvalue {k*k}, exact lower bound on |characteristic|: {gap}')


if __name__ == '__main__':
    for count in (1, 4, 8):
        audit(count)
