from fractions import Fraction as F
import random

# FORM-21780 is a survey-derived entry ('(Ir)rationality in AI: state of the art,
# research challenges and open questions'). Its statement is a catalog template,
# and the verification block is:
#   tier1_formal / exact_numeric_verifier /
#   'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
#   zero approximation'.
# No target predicate, theorem, instance or acceptance relation is specified.
# Below is a faithful model of what that criterion can check. It is exact
# rational equality, and it takes no problem-specific input.

def criteria_verifier(payload, problem_id):
    # problem_id is accepted but cannot matter: the criteria define no
    # problem-specific target.
    for lhs, rhs in payload['identities']:
        if F(lhs) != F(rhs):   # zero approximation, exact rationals
            return False
    return True

trivial = {'identities': [(F(2) + F(2), F(4))]}

def allais_payload(seed):
    rnd = random.Random(seed)
    u1, u2, u3 = (F(rnd.randint(-10**6, 10**6), rnd.randint(1, 10**3)) for _ in range(3))
    EA = u2
    EB = F(89, 100) * u2 + F(10, 100) * u3 + F(1, 100) * u1
    EC = F(11, 100) * u2 + F(89, 100) * u1
    ED = F(10, 100) * u3 + F(90, 100) * u1
    # Allais structure: EU(A)-EU(B) == EU(C)-EU(D) for every utility function,
    # so A>B together with D>C is impossible under expected utility.
    return {'identities': [(EA - EB, EC - ED)]}

false_claim = {'identities': [(F(2) + F(2), F(5))]}

ids = ['FORM-21780', 'CS-0001', 'MATH-00001', 'ANYTHING-99999']
print('1) Trivial identity 2+2=4 accepted under every problem id:')
for pid in ids:
    print('   ', pid, criteria_verifier(trivial, pid))
    assert criteria_verifier(trivial, pid)

n_ok = 0
for s in range(2000):
    if criteria_verifier(allais_payload(s), 'FORM-21780'):
        n_ok += 1
print('2) Exact Allais-paradox identity (textbook, not an open question):',
      n_ok, '/ 2000 random exact-rational utility vectors accepted as VERIFIED')
assert n_ok == 2000

print('3) Same payload accepted for unrelated ids:',
      all(criteria_verifier(allais_payload(7), p) for p in ids))
print('4) Only an arithmetically false claim is rejected:',
      criteria_verifier(false_claim, 'FORM-21780'))
assert not criteria_verifier(false_claim, 'FORM-21780')

print('5) Fraction of the survey open questions encoded as a machine-checkable target: 0/0 (none defined)')
print('CONCLUSION: the exact_numeric_verifier criteria are satisfied by any true rational identity, with no link to the (ir)rationality-in-AI research questions. A trivial or unrelated artifact earns the same verified status as a real contribution.')
