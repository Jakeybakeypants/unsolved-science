from math import gcd


def invariant_polynomials(d, q, slope):
    if d < 0:
        return 0
    total = 0
    for u in range(-d, d + 1):
        span = d - abs(u)
        for v in range(-span, span + 1):
            remaining = span - abs(v)
            if remaining % 2 == 0 and (u + slope * v) % q == 0:
                total += remaining // 2 + 1
    return total


def multiplicity(d, q, slope):
    # Removing the squared-radius multiples leaves the harmonic part.
    return invariant_polynomials(d, q, slope) - invariant_polynomials(d - 2, q, slope)


def check(cutoff):
    a = cutoff + 1
    b = a + 1
    limit = cutoff + 2
    q = 2 * a * b + 1
    assert gcd(q, a) == gcd(q, b) == 1
    assert q > b * limit

    left = [multiplicity(d, q, a) for d in range(limit + 1)]
    right = [multiplicity(d, q, b) for d in range(limit + 1)]
    assert all(m >= 0 for m in left + right)
    prefix_error = sum(abs(left[d] - right[d]) for d in range(cutoff + 1))
    assert prefix_error == 0
    first = next(d for d, (x, y) in enumerate(zip(left, right)) if x != y)
    assert first == limit
    assert left[first] - right[first] == 2
    print(f'L({q}; 1, {a}) vs L({q}; 1, {b}): exact prefix error = {prefix_error} '
          f'through eigenvalue {cutoff * (cutoff + 2)}; '
          f'first mismatch at eigenvalue {first * (first + 2)}, '
          f'multiplicities {left[first]} vs {right[first]}')


if __name__ == '__main__':
    for cutoff in (4, 20, 40):
        check(cutoff)
