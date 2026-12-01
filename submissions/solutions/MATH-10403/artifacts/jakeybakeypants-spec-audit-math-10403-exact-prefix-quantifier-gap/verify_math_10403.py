from math import isqrt, prod


def primes_through(limit):
    return [n for n in range(2, limit + 1)
            if all(n % d for d in range(2, isqrt(n) + 1))]


cutoff, endpoint = 100, 1000
primes = primes_through(endpoint)
prefix = [p for p in primes if p <= cutoff]
window = [p for p in primes if p > cutoff]
factors = {p: [q for q in primes if (p - 1) % q == 0] for p in primes}


def primitive(a, p):
    return a % p != 0 and all(
        pow(a, (p - 1) // q, p) != 1 for q in factors[p]
    )


# Preserve every residue of 2 on the prefix, but force residue 1 on the window.
m = 8 * prod(p for p in prefix if p != 2)
q = prod(window)
a = 2 + m * ((-pow(m, -1, q)) % q)
assert a % 8 == 2 and isqrt(a) ** 2 != a
assert all(a % p == 2 % p for p in prefix)
assert all(a % p == 1 for p in window)
prefix_hits = sum(primitive(a, p) for p in prefix)
window_hits_two = sum(primitive(2, p) for p in window)
window_hits_a = sum(primitive(a, p) for p in window)
assert prefix_hits == sum(primitive(2, p) for p in prefix) > 0
assert window_hits_two > window_hits_a == 0

# A second eligible integer refutes a uniform finite prime cutoff.
z = 1 + prod(p for p in primes if p != 2)
z = 1 + (z - 1) * (pow(z - 1, -1, 8) % 8)
assert z % 8 == 2 and isqrt(z) ** 2 != z
zero_hits = sum(primitive(z, p) for p in primes)
assert zero_hits == 0

print(f'Identical exact residues at all {len(prefix)} primes through {cutoff}; both inputs have {prefix_hits} primitive-root hits.')
print(f'Across the next {len(window)} primes through {endpoint}: a=2 has {window_hits_two} hits; the eligible {len(str(a))}-digit CRT input has {window_hits_a}.')
print(f'Another eligible input has {zero_hits} hits across all {len(primes)} primes through {endpoint}.')
