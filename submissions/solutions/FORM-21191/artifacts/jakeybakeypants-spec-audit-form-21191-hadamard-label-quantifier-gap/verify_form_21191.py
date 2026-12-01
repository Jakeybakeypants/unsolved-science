from fractions import Fraction


def audit(m):
    n = 1 << (2 * m)
    mask = (1 << m) - 1
    points = range(n)
    h = [[1 - 2 * ((a & x).bit_count() % 2) for x in points] for a in points]
    easy = h[0]
    hard = [1 - 2 * (((x & mask) & (x >> m)).bit_count() % 2) for x in points]
    assert all(sum(h[a]) == (n if a == 0 else 0) for a in points)
    # Walsh products satisfy h[a] * h[b] = h[a ^ b] pointwise.
    # The checked row sums therefore give pairwise orthogonality.
    corr = [sum(y * v for y, v in zip(hard, row)) for row in h]
    root = 1 << m
    assert all(abs(c) == root for c in corr)
    signs = [1 if c > 0 else -1 for c in corr]
    vote = [sum(signs[a] * h[a][x] for a in points) for x in points]
    assert vote == [root * y for y in hard]
    # The uniform mixture of these signed rows has pointwise margin root/n.
    # Thus for any distribution at least one signed row has edge >= root/n.
    # The flat correlations show that the uniform distribution attains this bound.
    # The easy target has edge 1 for every distribution, using one row.
    # For any nonzero correct vote f = sum_a w[a] h[a], orthogonality gives
    # max_a |w[a]| <= mean |f| = mean hard*f <= (root/n) sum_a |w[a]|.
    # If k coefficients are nonzero, sum_a |w[a]| <= k max_a |w[a]|.
    lower = n // root
    assert lower * root == n and lower > 1
    print(f'N={n}: both meet weak correlation promise {Fraction(root, n)} on every distribution')
    print(f'  exact minimum over distributions of best edge: easy=1, bent={Fraction(root, n)}')
    print(f'  zero-error weighted vote: easy uses 1 row, bent requires at least {lower}; explicit bent vote uses {n}')
    print(f'  claim that at least {lower} rows are necessary: true for some labeling, false for every labeling')


if __name__ == '__main__':
    for m in (2, 3, 4):
        audit(m)
