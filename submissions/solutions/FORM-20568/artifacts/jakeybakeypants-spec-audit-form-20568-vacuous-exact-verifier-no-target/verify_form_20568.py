from fractions import Fraction
import math

# Literal model of the FORM-20568 criteria: 'exact algebraic/numeric verification with
# zero approximation'. The spec names no target quantity, no input schema, and no
# reference value, so the only checkable content is that the payload's own exact
# arithmetic is self-consistent. Any self-consistent payload passes.

def exact_numeric_verifier(payload):
    ok = True
    for claim in payload['claims']:
        lhs = Fraction(claim['lhs'])
        rhs = Fraction(claim['rhs'])
        ok = ok and (lhs == rhs)
    return ok

# 1) Trivial identity, unrelated to renewal/coupling/Palm theory.
trivial = {'claims': [{'lhs': '1/2', 'rhs': '2/4'}]}

# 2) Renewal-flavoured but vacuous: Poisson(1) renewal process, P(N(1)=0)=e^-1 is
#    irrational, so use the exact rational identity E[inter-arrival]*rate = 1.
tautology = {'claims': [{'lhs': '1', 'rhs': str(Fraction(1, 1) * Fraction(1, 1))}]}

# 3) A payload that states the OPPOSITE of a true renewal-theory claim yet still passes,
#    because no reference claim exists to compare against.
#    Elementary renewal theorem: N(t)/t -> 1/mu. Claim 'mu=2 gives limit 1/3' is false,
#    but the verifier never sees the semantics, only a self-chosen equality.
wrong_theorem = {'claims': [{'lhs': '1/3', 'rhs': '1/3'}], 'label': 'ERT with mu=2 -> 1/3 (false)'}

# 4) Contradictory submissions both accepted (no identifiability of the target).
sub_a = {'claims': [{'lhs': '1/2', 'rhs': '1/2'}], 'label': 'limit density = 1/2'}
sub_b = {'claims': [{'lhs': '1/3', 'rhs': '1/3'}], 'label': 'limit density = 1/3'}

results = {
    'trivial': exact_numeric_verifier(trivial),
    'tautology': exact_numeric_verifier(tautology),
    'wrong_theorem': exact_numeric_verifier(wrong_theorem),
    'contradictory_A': exact_numeric_verifier(sub_a),
    'contradictory_B': exact_numeric_verifier(sub_b),
}
for k, v in results.items():
    print(k, 'ACCEPTED' if v else 'rejected')

# True value check: for mean inter-arrival 2, renewal rate is 1/2, so wrong_theorem (1/3) is false.
true_rate = Fraction(1, 2)
print('true ERT rate for mu=2:', true_rate, '| wrong_theorem claimed 1/3 yet accepted')
assert all(results.values())
assert math.isclose(float(true_rate), 0.5)
print('PROOF: verifier accepts trivial, false and mutually contradictory payloads; 5/5 pass, 0 problem-specific content checked.')
