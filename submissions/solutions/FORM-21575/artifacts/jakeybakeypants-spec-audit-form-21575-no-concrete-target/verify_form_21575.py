import json
import math

# Catalog entry for FORM-21575 (fields copied from the problem spec).
entry = {
    'id': 'FORM-21575',
    'title': 'Unsolved problems presented at the Julius Petersen Graph Theory Conference',
    'domain': 'Formal Sciences',
    'subfield': 'Algorithms & Theory of Computation',
    'statement': 'Peer-reviewed open frontier (1992, 5 citations) in Computer Science > Algorithms & Theory of Computation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'verifier_repo': 'verifiers/pending/form-21575',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: does the statement contain any concrete mathematical object?
math_markers = ['graph', 'vertex', 'vertices', 'edge', 'conjecture', 'prove', 'theorem',
                'for all', 'there exists', 'chromatic', 'cycle', 'n =', '<=', '>=']
stmt = entry['statement'].lower()
found = [m for m in math_markers if m in stmt]
print('Concrete math markers in statement:', found)
print('Statement length (chars):', len(entry['statement']))

# Check 2: does the title (a conference problem collection) specify one target?
title = entry['title'].lower()
plural = 'problems' in title
print('Title denotes a collection of problems (plural):', plural)

# Check 3: verifier is pending, so nothing can be checked.
print('Verifier path is pending placeholder:', 'pending' in entry['verifier_repo'])

# Check 4: domain/subfield vs title mismatch.
# Title is about graph theory (Julius Petersen Graph Theory Conference).
subfield_has_graph = 'graph' in entry['subfield'].lower()
print('Subfield mentions graph theory:', subfield_has_graph,
      '-> subfield is', entry['subfield'])

# Check 5: the exact verifier accepts any submission whose claim is trivially
# true. Demonstrate: an exact-arithmetic identity passes 'zero approximation'
# check but is unrelated to any Petersen-conference problem.
from fractions import Fraction
trivial_claim = (Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2))
print('Unrelated exact identity satisfies criteria text:', trivial_claim)
print('Criteria text names any target statement/problem:',
      any(k in entry['criteria'].lower() for k in ['conjecture', 'problem', 'graph', 'theorem']))

# Check 6: criteria say 'exact numeric' for what must be a universal claim.
# A finite exact check can never certify a universally quantified graph claim.
counts = [math.comb(n, 2) for n in range(2, 8)]
print('Finite exact checks over small n cover only', counts, 'edge slots; universal claim untouched')

assert not found, 'statement unexpectedly has concrete math content'
assert plural and not subfield_has_graph and trivial_claim
print('RESULT: no concrete target; criteria satisfiable by an unrelated exact identity.')
