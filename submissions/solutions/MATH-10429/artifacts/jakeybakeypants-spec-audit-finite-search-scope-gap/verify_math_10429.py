from math import isqrt, prod


def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


bound = 1000
base = 47
primes = [p for p in range(2, bound + 1) if is_prime(p)]
residues = [pow(base, p - 1, p * p) for p in primes]
hits = [p for p, r in zip(primes, residues) if r == 1]
assert len(primes) == 168 and not hits

# Preserve the full bounded residue transcript while planting a witness
# at a prime outside the search range, in a different integer base.
q = 1009
assert q > bound and is_prime(q)
modulus = prod(p * p for p in primes)
q2 = q * q
other_base = base + modulus * (((1 - base) * pow(modulus, -1, q2)) % q2)
assert other_base != base
other_residues = [pow(other_base, p - 1, p * p) for p in primes]
matched = sum(r == s for r, s in zip(residues, other_residues))
assert matched == len(primes)
witness_residue = pow(other_base, q - 1, q2)
assert witness_residue == 1

print(f'Base {base}: checked {len(primes)} primes through {bound}; found {len(hits)} witnesses.')
print(f'Comparison base: {matched}/{len(primes)} exact bounded residues match base {base}.')
print(f'Outside that range, the comparison base has prime witness {q}: residue {witness_residue} modulo {q2}.')
print('The bounded transcript certifies a search range, not global nonexistence.')
