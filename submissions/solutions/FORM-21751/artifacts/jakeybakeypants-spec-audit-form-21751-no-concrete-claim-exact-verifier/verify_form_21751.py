from fractions import Fraction as F

# FORM-21751: 'Ethical Artificial Intelligence - An Open Question'
# tier1_formal / exact_numeric_verifier. Criteria: 'Formal proof (Lean 4 / Coq) or exact
# algebraic/numeric verification with zero approximation'.
# The statement is a catalog template. It names no theorem, no target quantity and no
# acceptance predicate, and verifier_repo is 'verifiers/pending/form-21751'.
# The only checkable content is therefore 'some exact statement is true'.

def literal_exact_verifier(problem_id, claim):
    # Literal implementation of the criteria. The only requirement is exactness.
    # problem_id is never consulted, because the spec contains nothing to consult.
    lhs, rhs = claim
    return lhs == rhs

print('=== PART 1: acceptance is independent of the problem ===')
trivial_claims = [
    (F(1, 2) + F(1, 3), F(5, 6)),
    (F(2) * F(3), F(6)),
    (F(7, 7), F(1)),
]
for pid in ['FORM-21751', 'FORM-00001', 'MATH-99999']:
    res = [literal_exact_verifier(pid, c) for c in trivial_claims]
    print(pid, res)
    assert all(res)
print('Trivial identities are accepted as exact verifications of the open problem on Ethical AI.')
print('A false claim is rejected, so the check is non-vacuous but problem-agnostic:',
      literal_exact_verifier('FORM-21751', (F(1, 2), F(1, 3))))

print()
print('=== PART 2: exact verification does not identify which ethical property is the target ===')
# Two groups: A has 100 people with 50 positives (base rate 1/2).
# B has 100 people with 25 positives (base rate 1/4).
nA, pA = 100, 50
nB, pB = 100, 25

def rates(n, p, tp, fp):
    neg = n - p
    return {'pos_rate': F(tp + fp, n), 'TPR': F(tp, p), 'FPR': F(fp, neg)}

# Classifier 1: perfect predictor (prediction = label).
c1 = {'A': rates(nA, pA, 50, 0), 'B': rates(nB, pB, 25, 0)}
# Classifier 2: forced demographic parity. Both groups get 25 positive predictions, all of them true positives.
c2 = {'A': rates(nA, pA, 25, 0), 'B': rates(nB, pB, 25, 0)}

def demographic_parity(c):
    return c['A']['pos_rate'] == c['B']['pos_rate']

def equalized_odds(c):
    return c['A']['TPR'] == c['B']['TPR'] and c['A']['FPR'] == c['B']['FPR']

for name, c in [('perfect', c1), ('parity-forced', c2)]:
    print(name, 'DP =', demographic_parity(c), '| EO =', equalized_odds(c))
    print('   A:', {k: str(v) for k, v in c['A'].items()})
    print('   B:', {k: str(v) for k, v in c['B'].items()})

assert demographic_parity(c1) is False and equalized_odds(c1) is True
assert demographic_parity(c2) is True and equalized_odds(c2) is False
print()
print('Each classifier passes one exact, zero-approximation fairness check and fails the other.')
print('Whether it counts as an ethical-AI result depends on an unspecified choice of formalization.')
print('RESULT: the spec admits trivial accepted proofs and mutually contradictory formalizations; no unique target is identified.')
