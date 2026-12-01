from math import isqrt, prod


def baseline(n):
    return n


def candidate(n, probes):
    return n + prod(n - k for k in probes)


def main():
    p = 127
    assert all(p % d != 0 for d in range(2, isqrt(p) + 1))
    probes = tuple(range(1, p))
    expected = tuple(baseline(n) for n in probes)
    observed = tuple(candidate(n, probes) for n in probes)
    assert observed == expected
    assert all(value % n == 0 for n, value in zip(probes, observed))
    good_remainder = baseline(p) % p
    bad_remainder = candidate(p, probes) % p
    assert good_remainder == 0 and bad_remainder == p - 1
    print(f'Exact integer outputs matched on {len(probes)} of {len(probes)} probes.')
    print(f'Both candidates passed divisibility on every probe from 1 through {p - 1}.')
    print(f'First omitted input n={p}: baseline remainder={good_remainder}, modified remainder={bad_remainder}.')
    print('The same exact transcript supports the bounded claim but cannot certify the universal claim.')


if __name__ == '__main__':
    main()
