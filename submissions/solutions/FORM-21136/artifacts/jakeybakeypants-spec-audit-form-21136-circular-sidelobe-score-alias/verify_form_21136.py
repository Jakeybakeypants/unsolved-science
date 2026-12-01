def aperiodic(a):
    n = len(a)
    return tuple(sum(a[j] * a[j + k] for j in range(n - k)) for k in range(1, n))


def circular(a):
    n = len(a)
    return tuple(sum(a[j] * a[(j + k) % n] for j in range(n)) for k in range(1, n))


def peak(values):
    return max(abs(v) for v in values)


def main():
    a = (1, 1, 1, -1, -1, 1, -1)
    b = a[1:] + a[:1]
    ca, cb = circular(a), circular(b)
    aa, ab = aperiodic(a), aperiodic(b)
    assert ca == cb == (-1,) * 6
    assert peak(aa) == 1 and peak(ab) >= 2
    for label, x, c, r in (('A', a, ca, aa), ('B', b, cb, ab)):
        assert all(c[k - 1] == r[k - 1] + r[len(x) - k - 1] for k in range(1, len(x)))
        print(f'{label}: sequence={x}, circular={c}, aperiodic={r}')
        print(f'{label}: exact circular peak={peak(c)}, exact aperiodic peak={peak(r)}')
    limit = 1
    assert (peak(ca) <= limit, peak(cb) <= limit) == (True, True)
    assert (peak(aa) <= limit, peak(ab) <= limit) == (True, False)
    print('Illustrative bound <= 1: circular accepts both; aperiodic accepts only A.')

    p = 127
    squares = {j * j % p for j in range(1, p)}
    base = tuple(1 if j == 0 or j in squares else -1 for j in range(p))
    assert circular(base) == (-1,) * (p - 1)
    scores = [peak(aperiodic(base[s:] + base[:s])) for s in range(p)]
    assert max(scores) > 1
    print(f'N={p}: all {p} rotations have identical circular sidelobes and circular peak 1; aperiodic peaks range from {min(scores)} to {max(scores)}.')
    print('This is an observable mismatch, not a test of a deployed verifier or a disproof of an asymptotic bound.')


if __name__ == '__main__':
    main()
