from math import isqrt


def digital_root(n):
    while n >= 10:
        n = sum(int(digit) for digit in str(n))
    return n


limit = 1_000_000
prime = bytearray([1]) * (limit + 1)
prime[0] = prime[1] = 0
for p in range(2, isqrt(limit) + 1):
    if prime[p]:
        start = p * p
        count = (limit - start) // p + 1
        prime[start:limit + 1:p] = bytes(count)

allowed = {(2, 4), (5, 7), (8, 1)}
assert prime[3] and prime[5]
assert (digital_root(3), digital_root(5)) == (3, 5)

# Digital roots of positive integers depend only on residue modulo 9.
# The three classes below cover every lower endpoint of the form 6k - 1.
assert {((n - 1) % 9 + 1, (n + 1) % 9 + 1) for n in (5, 11, 17)} == allowed

true_pairs = [n for n in range(5, limit - 1) if prime[n] and prime[n + 2]]
observed = {(digital_root(n), digital_root(n + 2)) for n in true_pairs}
assert observed == allowed

# These are exactly the residue classes admitted by the root-pair rule.
screen_hits = range(5, limit - 1, 6)
true_hits = sum(prime[n] and prime[n + 2] for n in screen_hits)
false_hits = len(screen_hits) - true_hits
assert (len(true_pairs), true_hits, false_hits) == (8168, 8168, 158498)

# Adding 90 preserves both roots and the lower endpoint's factor of 5.
starts = (35, 65, 95)
assert {(digital_root(n), digital_root(n + 2)) for n in starts} == allowed
assert all(n > 5 and n % 5 == 0 for n in starts)
assert 90 % 5 == 90 % 9 == 0

print(f'Endpoint bound: {limit:,}; exceptional twin pair: (3, 5)')
print(f'Exact forward check: {true_hits:,}/{len(true_pairs):,} nonexceptional twin pairs have allowed roots')
print(f'Exact reverse check: {false_hits:,}/{len(screen_hits):,} allowed-root pairs are not twin primes')
print(f'Screen precision: {true_hits / len(screen_hits):.4%}')
print('Every allowed class has infinitely many false positives: lower endpoints 35, 65, or 95 plus 90 times any nonnegative integer')
