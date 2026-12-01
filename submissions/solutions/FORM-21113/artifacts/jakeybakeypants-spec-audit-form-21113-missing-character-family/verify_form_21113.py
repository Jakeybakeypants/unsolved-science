from fractions import Fraction as Q


def sawtooth_nonzero(a, p):
    r = a % p
    assert r != 0
    return Q(r, p) - Q(1, 2)


def dedekind_sum(h, p):
    return sum(sawtooth_nonzero(a, p) * sawtooth_nonzero(h * a, p)
               for a in range(1, p))


def normalized_moment(p, subgroup):
    assert 1 in subgroup and (p - 1) not in subgroup
    assert {(a * b) % p for a in subgroup for b in subgroup} == subgroup
    count = (p - 1) // (2 * len(subgroup))
    # Odd-character orthogonality and the Dedekind cotangent identity.
    return count, Q(2, p) * sum(dedekind_sum(h, p) for h in subgroup)


def full_family_candidate(p):
    return Q((p - 1) * (p - 2), 6 * p * p)


primes = (3, 5, 7, 11, 13, 17, 19)
assert all(normalized_moment(p, {1})[1] == full_family_candidate(p)
           for p in primes)

p = 7
residues = {a * a % p for a in range(1, p)}
full_count, full = normalized_moment(p, {1})
restricted_count, restricted = normalized_moment(p, residues)
# For the unique odd quadratic character, the Gauss-sum formula gives
# the squared L-value divided by pi squared as the squared weighted sum over p cubed.
weighted = sum(a if a in residues else -a for a in range(1, p))
quadratic = Q(weighted * weighted, p ** 3)
assert (full_count, restricted_count) == (3, 1)
assert full == Q(5, 49) and restricted == quadratic == Q(1, 7)
assert restricted - full == Q(2, 49)
print(f'Full-family candidate: {len(primes)}/{len(primes)} exact checks pass with H={{1}}')
print(f'p={p}, H={{1}}: {full_count} odd characters, normalized mean={full}')
print(f'p={p}, H={sorted(residues)}: {restricted_count} odd character, normalized mean={restricted}')
print(f'Independent quadratic-character calculation: {quadratic}')
print(f'Exact error from substituting the full-family answer: {restricted - full} ({(restricted - full) / restricted} of the restricted mean)')
