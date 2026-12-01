from math import isqrt

OFFSETS = (0, 2, 6, 8)
LIMIT = 100_000


def prime_table(limit):
    table = bytearray(b'\x01') * (limit + 1)
    table[0] = table[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if table[p]:
            for m in range(p * p, limit + 1, p):
                table[m] = 0
    return table


def count_quadruplets(predicate, start, stop):
    return sum(all(predicate(n + h) for h in OFFSETS) for n in range(start, stop))


def main():
    primes = prime_table(LIMIT)

    def finite_prefix(n):
        return 0 <= n <= LIMIT and bool(primes[n])

    def infinite_extension(n):
        if n <= LIMIT:
            return finite_prefix(n)
        return n % 30 in (11, 13, 17, 19)

    mismatches = sum(finite_prefix(n) != infinite_extension(n) for n in range(LIMIT + 1))
    stop = LIMIT - max(OFFSETS) + 1
    verified = count_quadruplets(finite_prefix, 2, stop)
    assert mismatches == 0
    assert verified > 0
    assert verified == count_quadruplets(infinite_extension, 2, stop)
    tail_start = LIMIT + 1
    tail_stop = tail_start + 30_000
    finite_tail = count_quadruplets(finite_prefix, tail_start, tail_stop)
    infinite_tail = count_quadruplets(infinite_extension, tail_start, tail_stop)
    assert finite_tail == 0 and infinite_tail == 1_000
    print(f'Exact primality entries shared by both predicates: {LIMIT + 1:,}; mismatches: {mismatches}')
    print(f'Exact prime quadruplets with all four entries in that prefix: {verified}')
    print(f'Quadruplet starts in [{tail_start:,}, {tail_stop:,}): finite={finite_tail:,}, infinite={infinite_tail:,}')
    print('For every n > LIMIT with n = 11 mod 30, the infinite extension has all four entries; the finite prefix has no starts above LIMIT.')
    print('These are comparison predicates, not alternative definitions of primality. The witness shows what the bounded certificate alone does not establish.')


if __name__ == '__main__':
    main()
