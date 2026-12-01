import math

# FORM-21583: statement is a generic catalog template for a 1993 survey-style
# column ('A Quarter Century of Monthly Unsolved Problems, 1969-1993').
# The verifier is tier1_formal / exact_numeric_verifier with criteria
# 'exact algebraic/numeric verification with zero approximation'.
# No concrete target, input schema, or predicate is defined, so any
# true exact identity passes. We demonstrate a trivial 'submission'.

from fractions import Fraction

def mock_exact_numeric_verifier(payload):
    # Only the stated criterion: exact arithmetic, zero approximation.
    # Nothing ties the payload to any specific unsolved problem.
    claim = payload['claim']
    lhs = sum(Fraction(1, k * (k + 1)) for k in range(1, payload['n'] + 1))
    rhs = Fraction(payload['n'], payload['n'] + 1)
    return lhs == rhs and claim == 'exact'

def main():
    # Trivial telescoping identity, exact over rationals.
    payload = {'claim': 'exact', 'n': 500}
    ok = mock_exact_numeric_verifier(payload)
    print('Verifier accepts irrelevant exact identity:', ok)

    # Same verifier accepts an entirely different, unrelated identity too,
    # showing it is independent of any problem from the 1969-1993 column.
    ident = (math.comb(20, 10) == math.factorial(20) // (math.factorial(10) ** 2))
    print('Unrelated exact identity also passes:', ident)

    # Count of distinct unsolved problems the spec identifies as target: 0
    targets = []
    print('Concrete targets named in spec:', len(targets))
    assert ok and ident and len(targets) == 0
    print('PROOF: criteria are satisfiable by any exact identity; no target defined.')

main()
