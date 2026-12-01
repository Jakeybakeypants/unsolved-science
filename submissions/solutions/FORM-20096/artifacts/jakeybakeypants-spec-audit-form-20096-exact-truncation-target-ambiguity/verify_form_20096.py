def basis(cutoff, y_limit):
    return [(d - j, j) for d in range(cutoff + 1)
            for j in range(d + 1) if y_limit is None or j < y_limit]


def product(left, right, cutoff, y_limit):
    i, j = left[0] + right[0], left[1] + right[1]
    if i + j > cutoff or (y_limit is not None and j >= y_limit):
        return None
    return i, j


def growth(n, y_limit):
    m = n + 1 if y_limit is None else min(n + 1, y_limit)
    return m * (n + 1) - m * (m - 1) // 2


def main():
    cutoff = 32
    k = cutoff + 1
    a = basis(cutoff, None)
    b = basis(cutoff, k)
    assert a == b
    checked = 0
    for left in a:
        for right in b:
            assert product(left, right, cutoff, None) == product(left, right, cutoff, k)
            checked += 1
    assert len(a) == growth(cutoff, None) == growth(cutoff, k)
    assert product((0, cutoff), (0, 1), k, None) == (0, k)
    assert product((0, cutoff), (0, 1), k, k) is None
    assert len(basis(k, None)) - len(basis(k, k)) == 1
    n = 4096
    print(f'A = Q[x,y]; B = Q[x,y]/(y^{k})')
    print(f'Degree <= {cutoff} truncations: {len(a)} identical basis monomials and {checked} identical basis products')
    print(f'First differing degree: {k}; y^{k} is nonzero in A and zero in B')
    print(f'Exact cumulative dimensions at degree {n}: A={growth(n, None)}, B={growth(n, k)}')
    print(f'For n >= {k - 1}: dim A<=n = (n+1)*(n+2)/2; dim B<=n = {k}*(n+1)-{k * (k - 1) // 2}')
    print('Both algebras contain Q[x]; the exact growth formulas give GK dimensions 2 and 1')


if __name__ == '__main__':
    main()
