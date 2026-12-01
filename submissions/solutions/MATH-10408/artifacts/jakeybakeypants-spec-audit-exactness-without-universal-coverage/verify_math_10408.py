from math import isqrt


def main():
    cutoff = 10_000
    probe = 20_016
    limit = probe + 2
    prime = bytearray([1]) * (limit + 1)
    prime[0] = prime[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if prime[p]:
            start = p * p
            prime[start:limit + 1:p] = bytes(1 + (limit - start) // p)

    twins = {p for p in range(2, probe + 1)
             if prime[p] and ((p >= 2 and prime[p - 2]) or prime[p + 2])}
    capped = {p for p in twins if p <= cutoff}
    candidates = sorted(capped)
    checked = 0
    for n in range(4210, cutoff + 1, 2):
        for p in candidates:
            if 2 * p > n:
                raise AssertionError(f'No witness for {n}')
            if n - p in capped:
                break
        else:
            raise AssertionError(f'No witness for {n}')
        checked += 1

    # Above the cap, every sum from the capped witness set has a fixed upper bound.
    upper_bound = 2 * max(capped)
    assert probe > upper_bound
    assert 10_007 + 10_009 == probe
    assert 10_007 in twins and 10_009 in twins
    print(f'Exact prefix: {checked}/{checked} even inputs pass (4210 through {cutoff}).')
    print(f'Truncating witnesses at {cutoff} preserves every prefix result: positive addends of n <= {cutoff} cannot exceed {cutoff}.')
    print(f'Capped witness sums are at most {upper_bound}, so the capped model fails at {probe}.')
    print(f'The actual twin-prime witnesses 10007 + 10009 = {probe} pass the same probe.')
    print('Zero approximation on the checked prefix does not certify universal coverage.')


if __name__ == '__main__':
    main()
