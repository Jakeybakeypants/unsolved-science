from fractions import Fraction
import inspect

spec = {
    'id': 'FORM-21053',
    'title': 'Some open problems in Noether-Lefschetz theory for toric varieties',
    'subfield': 'Number Theory',
    'statement': 'Peer-reviewed open frontier (2024, 0 citations) in Mathematics > Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-21053',
}


def literal_verifier(payload):
    # Literal implementation of the criteria: exact check, zero approximation.
    lhs = Fraction(*payload['lhs'])
    rhs = Fraction(*payload['rhs'])
    return lhs == rhs


print('== 1. Statement defines no concrete target ==')
verbs = ['conjecture', 'prove', 'determine', 'compute', 'show that', 'for all', 'bound', 'classify']
hits = [v for v in verbs if v in spec['statement'].lower()]
print('concrete-target keywords found in statement:', len(hits), hits)

print('== 2. Verifier input has no problem-binding parameter ==')
params = list(inspect.signature(literal_verifier).parameters)
print('verifier parameters:', params, '| references problem id/target:', any('id' in p or 'target' in p for p in params))

print('== 3. Unrelated exact identities all pass as FORM-21053 solutions ==')
unrelated = {
    'one-half plus one-third equals five-sixths': {'lhs': (5, 6), 'rhs': (1, 2)},
    'trivial identity 7 = 7': {'lhs': (7, 1), 'rhs': (7, 1)},
}
# build genuinely true unrelated identities
unrelated = {
    '1/2 + 1/3 == 5/6': {'lhs': [Fraction(1, 2) + Fraction(1, 3)], 'rhs': [Fraction(5, 6)]},
    '2**10 == 1024': {'lhs': [2 ** 10], 'rhs': [1024]},
    '(a+b)^2 expansion at a=3,b=4: 49': {'lhs': [(3 + 4) ** 2], 'rhs': [3 * 3 + 2 * 3 * 4 + 4 * 4]},
}
accepted = 0
for name, p in unrelated.items():
    ok = literal_verifier(p)
    accepted += ok
    print(' accepted' if ok else ' rejected', '-', name)
print('accepted', accepted, 'of', len(unrelated), 'payloads with no relation to Noether-Lefschetz theory')

print('== 4. Metadata mismatch ==')
title = spec['title'].lower()
nt_words = ['prime', 'integer', 'diophantine', 'modular', 'zeta', 'arithmetic', 'l-function']
ag_words = ['toric', 'noether-lefschetz', 'variet']
print('number-theory words in title:', [w for w in nt_words if w in title])
print('algebraic-geometry words in title:', [w for w in ag_words if w in title])
print('catalog subfield:', spec['subfield'])
print('verifier_repo is a pending placeholder:', 'pending' in spec['verifier_repo'])

assert accepted == len(unrelated) and not hits
print('PROOF: the exact_numeric_verifier criteria are satisfiable by any true exact identity; no target is defined.')
