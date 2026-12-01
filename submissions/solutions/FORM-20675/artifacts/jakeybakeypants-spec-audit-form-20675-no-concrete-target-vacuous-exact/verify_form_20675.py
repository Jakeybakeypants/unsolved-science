import json
from fractions import Fraction

# Models the criteria of FORM-20675: 'exact algebraic/numeric verification with
# zero approximation' under adapter exact_numeric_verifier, where the statement
# names NO concrete target (no sequence, map, conjecture, or claimed value).

statement = ('Peer-reviewed open frontier (2000, 2 citations) in Mathematics > '
             'Dynamical Systems. Ready for anti-loophole formalization, '
             'benchmarking, or verifiable breakthroughs.')

# 1. The statement contains no mathematical object at all.
math_tokens = ['map', 'sequence', 'equation', 'conjecture', 'periodic', 'stable',
               'difference', 'recurrence', 'iterate', 'x_n', 'f(x)', '=', 'prove']
found = [t for t in math_tokens if t in statement.lower()]
print('mathematical tokens present in statement:', found)

# 2. A generic exact verifier can only check a payload against a target.
# With no target, any exactly true identity is accepted.
def exact_verifier(payload):
    # zero-approximation rational check of a self-declared claim
    a = Fraction(payload['lhs_num'], payload['lhs_den'])
    b = Fraction(payload['rhs_num'], payload['rhs_den'])
    return a == b

# Trivial 'dynamical systems' payload: logistic-type map x -> 4x(1-x) has
# fixed point 3/4 exactly. This is true, exact, and irrelevant to the paper.
x = Fraction(3, 4)
fx = 4 * x * (1 - x)
trivial = {'lhs_num': fx.numerator, 'lhs_den': fx.denominator,
           'rhs_num': x.numerator, 'rhs_den': x.denominator}
print('trivial payload accepted by exact verifier:', exact_verifier(trivial))

# Unrelated payload: a different true identity is equally accepted.
other = {'lhs_num': 1, 'lhs_den': 2, 'rhs_num': 2, 'rhs_den': 4}
print('unrelated payload accepted:', exact_verifier(other))

# 3. Verifier path is 'pending' - no checker binds payload to a problem.
verifier_repo = 'verifiers/pending/form-20675'
print('verifier is pending placeholder:', 'pending' in verifier_repo)

# 4. Tier claims formal proof, yet the adapter is numeric: criteria disjunction.
criteria_options = ['Lean 4 / Coq proof', 'exact algebraic/numeric verification']
print('criteria accept two non-equivalent evidence kinds:', len(criteria_options))

assert not found or found == ['=']
assert exact_verifier(trivial) and exact_verifier(other)
print('RESULT: spec names no target; any exact true identity satisfies it (vacuous).')
