from fractions import Fraction
import math

spec = {
    'title': 'AI COMPETITIONS AS INFRASTRUCTURES: EXAMINING POWER RELATIONS ON KAGGLE AND GRAND CHALLENGE IN AI-DRIVEN MEDICAL IMAGING',
    'domain': 'Formal Sciences',
    'statement': 'Peer-reviewed open frontier (2023, 4 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-21528',
}

def words(s):
    out = set()
    for w in s.lower().replace('/', ' ').replace(',', ' ').replace('.', ' ').replace('-', ' ').split():
        w = w.strip('():')
        if len(w) > 3:
            out.add(w)
    return out

stop = {'with', 'that', 'this', 'in', 'and', 'for', 'ready', 'open'}
title_w = words(spec['title']) - stop
spec_w = (words(spec['statement']) | words(spec['criteria'])) - stop
print('Title content words:', sorted(title_w))
print('Overlap of title with statement+criteria (the only target info):', sorted(title_w & spec_w))
print('Quantitative target/observable/threshold in spec? ->', any(k in spec for k in ('target', 'observable', 'threshold', 'instance', 'objective')))

# Literal implementation of the stated criterion: exact check, zero approximation.
# The spec gives no target quantity, so any exact identity is accepted.
def literal_verifier(claim):
    return claim['lhs'] == claim['rhs']

unrelated_claims = {
    '2+2=4': {'lhs': Fraction(2) + Fraction(2), 'rhs': Fraction(4)},
    'sum 1/(k(k+1)), k=1..9 = 9/10': {
        'lhs': sum(Fraction(1, k * (k + 1)) for k in range(1, 10)), 'rhs': Fraction(9, 10)},
    'Catalan(5)=42': {'lhs': Fraction(math.comb(10, 5), 6), 'rhs': Fraction(42)},
}
passed = 0
for name, c in unrelated_claims.items():
    ok = literal_verifier(c)
    passed += ok
    print('PASS' if ok else 'FAIL', '|', name, '| relation to Kaggle/Grand Challenge power relations: none')
print('Unrelated exact claims accepted: %d/%d' % (passed, len(unrelated_claims)))

# Representation ambiguity of 'zero approximation'
flt = (0.1 + 0.2 == 0.3)
fr = (Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))
print('Same identity 0.1+0.2=0.3: float exact ->', flt, '| rational exact ->', fr)

# Observable mismatch: source is a qualitative STS/sociology study
print('Tier1_formal requires a proof or an exact number, but the source studies qualitative power relations, so no exact observable is defined.')
assert passed == 3 and not flt and fr
print('CONCLUSION: spec is vacuous. Any trivially true exact statement satisfies the criteria, and no verifiable claim about the source topic is defined.')
