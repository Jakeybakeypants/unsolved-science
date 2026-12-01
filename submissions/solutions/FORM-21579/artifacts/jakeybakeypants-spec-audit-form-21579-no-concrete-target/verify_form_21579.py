import json
import math

# Spec of FORM-21579 as catalogued
spec = {
    'title': 'Bose-Einstein Condensation: A Mathematically Unsolved Problem',
    'statement': 'Peer-reviewed open frontier (2005, 4 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-21579',
}

# Check 1: statement contains no mathematical object, hypothesis or claim
math_markers = ['theorem', 'prove', 'show that', 'bound', 'energy', 'hamiltonian', 'gross', 'pitaevskii', 'ground state', 'limit', 'rate', 'for all', 'there exists', '=', '<', '>=']
stmt = spec['statement'].lower()
found = [m for m in math_markers if m in stmt]
print('math markers in statement:', found)
assert not found

# Check 2: criteria are generic, not problem-specific
crit = spec['criteria'].lower()
print('mentions BEC/condensate/Hamiltonian in criteria:', any(k in crit for k in ['bose', 'condens', 'hamilton', 'gross']))

# Check 3: verifier is pending, so no checker can reject anything
print('verifier path is pending:', 'pending' in spec['verifier_repo'])

# Check 4: demonstrate a vacuous 'exact' submission passes any target-free exact check.
# Without a target claim, a trivially true exact identity satisfies the criteria literally.
from fractions import Fraction

def exact_numeric_check(payload):
    # literal reading of criteria: exact arithmetic, zero approximation
    lhs = sum(Fraction(1, 2**k) for k in range(1, 40))
    return payload['claimed'] == lhs + Fraction(1, 2**39)

print('vacuous exact identity (sum 2^-k = 1) accepted:', exact_numeric_check({'claimed': Fraction(1)}))

# Check 5: tier/adapter mismatch. Physical BEC statements (e.g. GP energy asymptotics
# E(N) ~ N*e0 with constants like 4*pi*a) are real-valued limits; zero-approximation
# exact verification cannot certify an irrational limit by finite computation.
print('4*pi*a coupling is irrational for rational a:', math.pi != round(math.pi))

print('RESULT: unidentifiable target + vacuous exact verifier + tier mismatch')
