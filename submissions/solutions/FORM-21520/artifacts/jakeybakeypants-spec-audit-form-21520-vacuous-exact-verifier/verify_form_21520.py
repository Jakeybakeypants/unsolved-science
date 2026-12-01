from fractions import Fraction

# FORM-21520 declares tier1_formal / exact_numeric_verifier with criteria:
# 'Formal proof or exact algebraic/numeric verification with zero approximation'.
# The verifier repo is 'pending', so we model the verifier literally as the criteria
# state it: accept a payload if every exact rational identity it contains holds.
# Nothing in the spec binds the payload to the source paper's question.

def spec_verifier(payload):
    ok = True
    for c in payload['identities']:
        lhs = sum(Fraction(p, q) for p, q in c['lhs'])
        rhs = sum(Fraction(p, q) for p, q in c['rhs'])
        ok = ok and (lhs == rhs)
    return ok

# The title asks: 'will grand challenges be solved on hybrid systems?'
# Submission A: asserts YES, content is a trivial tautology.
yes = {'claim': 'grand challenges WILL be solved on hybrid systems',
       'identities': [{'lhs': [(1, 2), (1, 2)], 'rhs': [(1, 1)]}]}
# Submission B: asserts the opposite, same trivial tautology.
no = {'claim': 'grand challenges will NOT be solved on hybrid systems',
      'identities': [{'lhs': [(0, 1)], 'rhs': [(0, 1)]}]}
# Submission C: empty identity list.
empty = {'claim': 'anything', 'identities': []}

print('A (YES) accepted:', spec_verifier(yes))
print('B (NO) accepted :', spec_verifier(no))
print('C (empty) accepted:', spec_verifier(empty))
assert spec_verifier(yes) and spec_verifier(no) and spec_verifier(empty)
print('=> contradictory claims, and a claim-free payload, all pass: verifier is vacuous.')

# Exact-vs-empirical mismatch: HPC performance (speedup, efficiency, wall-time) is
# measured as floats. A zero-approximation check rejects honest measurements.
t1, tp, p = 10.0, 3.0, 4
measured_speedup = t1 / tp
claimed = Fraction(10, 3)
print('float speedup == exact 10/3 ?', Fraction(measured_speedup) == claimed)
print('0.1+0.2 == 0.3 exactly ?', Fraction(0.1) + Fraction(0.2) == Fraction(0.3))
assert Fraction(measured_speedup) != claimed
# Only an idealised rational model (e.g. Amdahl) can pass, which is not a hardware result.
f = Fraction(1, 10)
amdahl = 1 / (f + (1 - f) / p)
print('Amdahl exact speedup, f=1/10, p=4:', amdahl, '(model value, says nothing about real hybrid systems)')
print('RESULT: exact verifier cannot test the empirical question, but accepts trivial identities.')
