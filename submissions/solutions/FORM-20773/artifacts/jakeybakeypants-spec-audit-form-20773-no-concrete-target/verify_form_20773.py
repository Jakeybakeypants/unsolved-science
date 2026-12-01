import json

problem = {
    'title': 'On an open problem regarding totally Fenchel unstable functions',
    'statement': 'Peer-reviewed open frontier (2008, 1 citations) in Computer Science > Algorithms & Theory of Computation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'subfield': 'Algorithms & Theory of Computation',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-20773',
}

# Check 1: statement names no mathematical object or claim.
math_terms = ['fenchel', 'convex', 'conjugate', 'banach', 'function', 'theorem', 'prove', 'show that', 'for all', 'exists']
stmt = problem['statement'].lower()
hits = [t for t in math_terms if t in stmt]
print('math terms in statement:', hits)
assert hits == []

# Check 2: title topic (Fenchel duality / convex analysis) vs subfield (CS algorithms).
title_topic = 'convex analysis / functional analysis'
print('title topic:', title_topic, '| subfield:', problem['subfield'])
mismatch = 'algorithm' in problem['subfield'].lower() and 'fenchel' in problem['title'].lower()
print('domain mismatch:', mismatch)
assert mismatch

# Check 3: verifier is pending and criteria define no target.
print('verifier pending:', 'pending' in problem['verifier_repo'])
assert 'pending' in problem['verifier_repo']

# Check 4: any trivially true exact check passes under the generic criteria.
from fractions import Fraction
trivial_claim = Fraction(1, 3) + Fraction(2, 3) == 1
print('vacuous exact-arithmetic check passes:', trivial_claim)
assert trivial_claim

print('RESULT: no fixed target statement; exact_numeric_verifier cannot bind a submission to the open problem; any unrelated exact identity satisfies the generic criteria.')
