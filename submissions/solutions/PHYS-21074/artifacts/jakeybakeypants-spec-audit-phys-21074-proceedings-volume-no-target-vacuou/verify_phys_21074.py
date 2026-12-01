from fractions import Fraction
import random

spec = {
    'id': 'PHYS-21074',
    'title': 'Unsolved problems of the Milky Way. Proceedings. 169th Symposium of the International Astronomical Union, The Hague (Netherlands), 23 - 29 Aug 1994.',
    'statement': 'Peer-reviewed open frontier (1996, 0 citations) in Physics & Astronomy > Astrophysics & Cosmology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

print('=== 1. Does the spec define any target quantity / claim / reference value? ===')
target_words = ['prove', 'determine', 'compute', 'find', 'show that', 'value of', 'bound', 'conjecture', 'theorem', 'equals', 'kpc', 'km/s']
text = (spec['title'] + ' ' + spec['statement'] + ' ' + spec['criteria']).lower()
found = [w for w in target_words if w in text]
print('target-defining words found:', found)
assert found == []
print('Title is a conference proceedings VOLUME (many unrelated papers), not a problem.')


def literal_verifier(payload):
    # Literal implementation of the only criterion given: exact rational
    # equality with zero approximation. No target is specified, so the
    # only thing it can check is internal consistency of the claim.
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs


print()
print('=== 2. Vacuous acceptance: trivial identity passes ===')
trivial = {'lhs': '1/1', 'rhs': '2/2'}
print('payload', trivial, '->', literal_verifier(trivial))
assert literal_verifier(trivial)

print()
print('=== 3. Mutually contradictory Milky Way claims both pass ===')
# Oort constants: Omega0 = A - B (km/s/kpc). Two incompatible parameter sets.
A1, B1 = Fraction(153, 10), Fraction(-119, 10)   # IAU-style approx values
A2, B2 = Fraction(10), Fraction(-10)             # unrelated made-up values
claim1 = {'lhs': str(A1 - B1), 'rhs': '136/5'}
claim2 = {'lhs': str(A2 - B2), 'rhs': '20'}
r1 = literal_verifier(claim1)
r2 = literal_verifier(claim2)
print('Claim 1 Omega0 =', A1 - B1, 'passes:', r1)
print('Claim 2 Omega0 =', A2 - B2, 'passes:', r2)
assert r1 and r2 and (A1 - B1) != (A2 - B2)

print()
print('=== 4. Unbounded number of accepted submissions (no uniqueness / target) ===')
random.seed(0)
accepted = 0
N = 5000
for _ in range(N):
    a = Fraction(random.randint(-10**6, 10**6), random.randint(1, 10**3))
    b = Fraction(random.randint(-10**6, 10**6), random.randint(1, 10**3))
    p = {'lhs': str((a + b) ** 2), 'rhs': str(a * a + 2 * a * b + b * b)}
    accepted += literal_verifier(p)
print('random exact algebraic identities accepted: %d / %d' % (accepted, N))
assert accepted == N

print()
print('=== 5. Zero-approximation criterion is incompatible with the empirical subject ===')
# Galactic parameters are measured with uncertainty, e.g. R0 ~ 8.0 +/- 0.5 kpc.
R0_lo, R0_hi = Fraction(75, 10), Fraction(85, 10)
candidates = [Fraction(75, 10) + Fraction(k, 1000) for k in range(0, 1001)]
print('distinct exact rationals consistent with R0 range [7.5, 8.5]: %d (a continuum)' % len(candidates))
print('=> there is no unique exact value; exact verification either rejects all real data or accepts arbitrary values.')

print()
print('=== 6. Tier/adapter mismatch ===')
print('tier:', spec['tier'], '(formal proof) vs adapter:', spec['adapter'], '(numeric checker)')
print('verifier_repo is verifiers/pending/phys-21074: no verifier or reference answer exists.')
print('Criteria offer Lean/Coq OR numeric, but with no theorem statement a Lean file proving 1+1=2 would equally satisfy it.')

print()
print('RESULT: spec is vacuous; any trivially true exact statement satisfies it, and contradictory physical claims both pass.')
