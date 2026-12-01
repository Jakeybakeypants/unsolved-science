from collections import Counter
from math import isqrt


def primes_through(limit):
    prime = bytearray([1]) * (limit + 1)
    prime[0] = prime[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if prime[p]:
            for composite in range(p * p, limit + 1, p):
                prime[composite] = 0
    return [n for n in range(2, limit + 1) if prime[n]]


def main():
    limit = 10_000
    primes = primes_through(limit)
    gaps = Counter(q - p for p, q in zip(primes, primes[1:]))
    omitted_gap = 2 * (max(gaps) // 2 + 1)
    assert omitted_gap > max(gaps) and gaps[omitted_gap] == 0
    assert gaps[2] > 0

    # These are abstract gap sequences sharing the exact prime-gap prefix.
    # In one continuation repeat stages 2; 2, 4; 2, 4, 6; and so on.
    # In the other continuation use only strictly increasing even gaps.
    stages = 100
    recurring_tail = Counter(
        2 * j for stage in range(1, stages + 1) for j in range(1, stage + 1)
    )
    growing_tail = Counter(omitted_gap + 2 * j for j in range(1, sum(recurring_tail.values()) + 1))
    assert recurring_tail[2] == stages and growing_tail[2] == 0
    k = omitted_gap // 2
    assert k <= stages
    assert recurring_tail[omitted_gap] == stages - k + 1
    assert growing_tail[omitted_gap] == 0

    print(f'Exact prime prefix through {limit}: {len(primes)} primes, {sum(gaps.values())} consecutive gaps')
    print(f'Twin-prime witnesses: {gaps[2]}; largest observed gap: {max(gaps)}')
    print(f'Even gap {omitted_gap} has {gaps[omitted_gap]} witnesses in the prefix')
    print(f'Each abstract tail adds {sum(recurring_tail.values())} gaps')
    print(f'Additional gap-2 counts: {recurring_tail[2]} versus {growing_tail[2]}')
    print(f'Additional gap-{omitted_gap} counts: {recurring_tail[omitted_gap]} versus {growing_tail[omitted_gap]}')
    print('Continued indefinitely, the staged tail repeats each even gap infinitely often, while the growing tail repeats none infinitely often.')


if __name__ == '__main__':
    main()
