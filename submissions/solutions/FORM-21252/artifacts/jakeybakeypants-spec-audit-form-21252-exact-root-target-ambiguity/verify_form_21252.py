from math import comb


def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def quadratic_power(n, constant):
    out = [0] * (2 * n + 1)
    for k in range(n + 1):
        out[2 * k] = comb(n, k) * constant ** (n - k)
    return out


def strip_root(a, r):
    multiplicity = 0
    while len(a) > 1:
        q = [0] * (len(a) - 1)
        q[-1] = a[-1]
        for i in range(len(q) - 2, -1, -1):
            q[i] = a[i + 1] + r * q[i + 1]
        if a[0] + r * q[0] != 0:
            break
        a = q
        multiplicity += 1
    return a, multiplicity


def certify(a):
    degree = len(a) - 1
    assert a[-1] == 1
    rest, left = strip_root(a, -1)
    rest, right = strip_root(rest, 1)
    assert left > 0 and right > 0
    # The residual is strictly positive everywhere on the real line.
    assert rest[0] > 0
    assert all(c == 0 if i % 2 else c >= 0 for i, c in enumerate(rest))
    # Reconstruct the input to certify the factorization over integers.
    rebuilt = rest
    for r, count in ((-1, left), (1, right)):
        for _ in range(count):
            rebuilt = mul(rebuilt, [-r, 1])
    assert rebuilt == a
    # Signs follow from factor parity, not from sampling.
    signs = ((-1) ** (left + right), (-1) ** right, 1)
    observable = (degree, a[-1], (-1, 1), signs)
    return observable, (left, right), left + right


def main():
    m = 101
    p = quadratic_power(m, -1)
    q = mul([-1, 0, 1], quadratic_power(m - 1, 1))
    p_obs, p_mult, p_count = certify(p)
    q_obs, q_mult, q_count = certify(q)
    assert p_obs == q_obs == (202, 1, (-1, 1), (1, -1, 1))
    assert p_count == p_obs[0] and q_count == 2
    print('Shared exact data: degree, leading coefficient, distinct real zeros, interval signs')
    print(p_obs)
    print(f'P: multiplicities {p_mult}; real roots counted with multiplicity: {p_count}; real-rooted: True')
    print(f'Q: multiplicities {q_mult}; real roots counted with multiplicity: {q_count}; real-rooted: False')
    print(f'Exact discrepancy: {p_count - q_count} real roots counted with multiplicity.')


if __name__ == '__main__':
    main()
