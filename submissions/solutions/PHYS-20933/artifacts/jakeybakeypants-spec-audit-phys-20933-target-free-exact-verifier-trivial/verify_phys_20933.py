from fractions import Fraction
import random

# Literal implementation of PHYS-20933 verification.criteria:
# 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation'.
# The spec supplies NO target statement, constants, observable, or acceptance predicate,
# so the only checkable content is: every submitted claim is an exactly true rational identity.

def exact_numeric_verifier(problem_id, submission):
    # Note: problem_id is never used. The criteria bind to nothing in the problem.
    for lhs, rhs in submission['claims']:
        if Fraction(lhs) != Fraction(rhs):
            return False
    return len(submission['claims']) > 0

def formal_stub(problem_id, text):
    # Minimal formal-tier check: proof text present and no 'sorry'/'admit'.
    return ('theorem' in text) and ('sorry' not in text) and ('admit' not in text)

print('=== 1. Content-free submission passes for PHYS-20933 ===')
trivial = {'claims': [('1/1 + 1/1', '2')] if False else [(Fraction(1) + Fraction(1), Fraction(2))]}
print('PHYS-20933 accepted:', exact_numeric_verifier('PHYS-20933', trivial))

print('\n=== 2. Same submission accepted for unrelated problem ids (verifier is target-free) ===')
ids = ['PHYS-20933', 'CS-0001', 'MATH-12345', 'BIO-99999', 'CHEM-00042']
res = {i: exact_numeric_verifier(i, trivial) for i in ids}
print(res)
assert all(res.values())

print('\n=== 3. Randomly generated tautologies about nothing physical: acceptance rate ===')
random.seed(1)
n = 2000
acc = 0
for _ in range(n):
    a = Fraction(random.randint(-10**6, 10**6), random.randint(1, 10**6))
    b = Fraction(random.randint(-10**6, 10**6), random.randint(1, 10**6))
    sub = {'claims': [(a * b, b * a), ((a + b) ** 2, a * a + 2 * a * b + b * b)]}
    acc += exact_numeric_verifier('PHYS-20933', sub)
print('accepted %d / %d = %.1f%%' % (acc, n, 100.0 * acc / n))
assert acc == n

print('\n=== 4. Formal-tier stub accepts a vacuous Lean theorem ===')
lean = 'theorem t : 1 + 1 = 2 := rfl'
print('Lean text accepted for PHYS-20933:', formal_stub('PHYS-20933', lean))
assert formal_stub('PHYS-20933', lean)

print('\n=== 5. Ambiguity of zero approximation: float vs exact verdicts disagree ===')
x = 0.1 + 0.2
print('float  0.1+0.2 == 0.3 :', x == 0.3)
print('Fraction string 1/10+2/10 == 3/10 :', Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))
print('Fraction(float) 0.1+0.2 vs 0.3 :', Fraction(x) == Fraction(0.3))
print('Same true identity gets opposite verdicts depending on number representation;')
print('the spec fixes neither representation nor any physical constant or observable.')

print('\nCONCLUSION: the verifier accepts 100% of vacuous claims and is independent of problem_id,')
print('so a +500 solution claim can be satisfied without addressing the source paper question.')
