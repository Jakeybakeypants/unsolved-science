from fractions import Fraction

SPEC = {
    'id': 'FORM-21367',
    'title': 'High Level Information Fusion (HLIF): Survey of models, issues, and grand challenges',
    'domain': 'Formal Sciences',
    'statement': 'Peer-reviewed open frontier (2012, 146 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21367',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}

# 1. Machine-readable target check: what a verifier would need to bind a payload to HLIF.
REQUIRED = ['target_quantity', 'instance', 'objective', 'acceptance_predicate',
            'hlif_model_definition', 'reference_value']
text = repr(SPEC).lower()
missing = [k for k in REQUIRED if k not in SPEC and k.replace('_', ' ') not in text]
print('Missing problem-binding fields:', missing, f'({len(missing)}/{len(REQUIRED)})')

# 2. Literal implementation of the only stated criterion: exact rational arithmetic, zero approximation.
def literal_exact_numeric_verifier(spec, payload):
    # spec is never consulted for a target because none exists.
    total = Fraction(0)
    for n, d in payload['terms']:
        total += Fraction(n, d)
    claimed = Fraction(*payload['claimed_sum'])
    return total == claimed

# Trivial exact identities unrelated to information fusion.
trivial_a = {'terms': [[1, 3], [1, 6]], 'claimed_sum': [1, 2]}
trivial_b = {'terms': [[2, 5], [3, 5]], 'claimed_sum': [1, 1]}
trivial_c = {'terms': [[1, 7]] * 7, 'claimed_sum': [1, 1]}
wrong = {'terms': [[1, 3], [1, 6]], 'claimed_sum': [1, 3]}

for name, p in [('a', trivial_a), ('b', trivial_b), ('c', trivial_c), ('wrong', wrong)]:
    print(f'payload {name}: accepted={literal_exact_numeric_verifier(SPEC, p)}')

# 3. Acceptance is independent of problem identity: the same payload passes under any id/title.
other = dict(SPEC, id='FORM-00001', title='Completely different problem')
same = literal_exact_numeric_verifier(SPEC, trivial_a) == literal_exact_numeric_verifier(other, trivial_a)
print('Verdict invariant to problem id/title:', same)

# 4. Survey source cannot define a single exact target: contradictory 'solutions' both pass.
sol1 = {'terms': [[1, 2], [1, 2]], 'claimed_sum': [1, 1]}
sol2 = {'terms': [[3, 4], [1, 4]], 'claimed_sum': [1, 1]}
both = literal_exact_numeric_verifier(SPEC, sol1) and literal_exact_numeric_verifier(SPEC, sol2)
print('Two unrelated payloads both certified for FORM-21367:', both)

assert len(missing) == len(REQUIRED)
assert literal_exact_numeric_verifier(SPEC, trivial_a)
assert not literal_exact_numeric_verifier(SPEC, wrong)
assert same and both
print('PROOF: exact_numeric_verifier criteria accept vacuous true arithmetic for FORM-21367 because no HLIF-specific target, instance or predicate exists.')
