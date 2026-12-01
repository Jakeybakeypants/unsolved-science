import json
from fractions import Fraction

SPEC = {
    'id': 'FORM-21180',
    'title': 'Innovations and Open Problems in Supervised, Unsupervised and Reinforcement Learning [Invited Lecture]',
    'statement': 'Peer-reviewed open frontier (2014, 0 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21180',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}


def tokens(s):
    out = set()
    for w in s.lower().replace('[', ' ').replace(']', ' ').replace(',', ' ').replace('.', ' ').replace('(', ' ').replace(')', ' ').replace('/', ' ').split():
        if len(w) > 3:
            out.add(w)
    return out


# 1. The spec fixes no mathematical target: no quantity, bound, class, or instance.
math_markers = ['theorem', 'bound', 'prove', 'regret', 'complexity', 'sample', 'convergence',
                'error', 'minimax', 'optimal', 'lemma', 'equals', '<=', '>=', '=', 'epsilon', 'dimension']
stmt = SPEC['statement'].lower()
crit = SPEC['verification']['criteria'].lower()
found = [m for m in math_markers if m in stmt or m in crit]
print('math-target markers in statement+criteria:', found, '-> count =', len(found))

# 2. Title topics never appear in the verification criteria, so criteria are topic-independent.
topic = {'supervised', 'unsupervised', 'reinforcement', 'learning', 'innovations', 'lecture'}
shared = topic & (tokens(SPEC['verification']['criteria']) | tokens(SPEC['statement']))
print('title topic words appearing in statement/criteria:', sorted(shared))


# 3. A literal implementation of the stated criterion 'exact numeric verification with zero
#    approximation'. Nothing in the spec says WHAT must be checked, so the verifier only
#    checks that the submitted exact identities hold.
def naive_exact_verifier(problem_id, payload):
    for lhs, rhs in payload['identities']:
        if Fraction(lhs) != Fraction(rhs):
            return False
    return True


def lhs_sum(a, b):
    return str(Fraction(a) + Fraction(b))


trivial_payloads = [
    {'identities': [(lhs_sum('1/2', '1/3'), '5/6')]},        # arithmetic fact
    {'identities': [('0', '0')]},                            # tautology
    {'identities': [('7', '7'), ('1/9', '1/9')]},            # unrelated constants
]
res = [naive_exact_verifier('FORM-21180', p) for p in trivial_payloads]
print('trivial unrelated payloads accepted for FORM-21180:', res)

# 4. Verifier is independent of the problem id: any other problem accepts the same payload.
other = [naive_exact_verifier(pid, trivial_payloads[0]) for pid in ['FORM-00001', 'MATH-12345', 'PHYS-99999']]
print('same payload accepted under other problem ids:', other)

# 5. Mutually contradictory research 'claims' both pass, since the claim is not bound to the spec.
claim_a = {'claim_text': 'optimal sample-complexity exponent for the RL setting is 1', 'identities': [('1', '1')]}
claim_b = {'claim_text': 'optimal sample-complexity exponent for the RL setting is 2', 'identities': [('2', '2')]}
both = (naive_exact_verifier('FORM-21180', claim_a), naive_exact_verifier('FORM-21180', claim_b))
print('contradictory claims both accepted:', both)

# 6. Tier mismatch: the source is a 2014 invited lecture survey of empirical ML.
#    Its topics (supervised, unsupervised, RL) are empirical/statistical, not tier1 formal theorems.
print('tier:', SPEC['verification']['tier'], '| verifier_repo:', SPEC['verification']['verifier_repo'], '(pending, no code)')

assert len(found) == 0
assert len(shared) <= 1
assert all(res) and all(other) and all(both)
print(json.dumps({'vacuous_pass': True, 'free_target_parameters': 0}))
print('PROOF: spec has no checkable target; exact verifier accepts arbitrary unrelated true identities.')
