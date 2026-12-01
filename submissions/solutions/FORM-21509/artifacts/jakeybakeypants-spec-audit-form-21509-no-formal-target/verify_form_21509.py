from fractions import Fraction
import json

SPEC = {
    'id': 'FORM-21509',
    'title': 'Visual analytics: A grand challenge in science - turning information overload into the opportunity of the decade.',
    'domain': 'Formal Sciences',
    'statement': 'Peer-reviewed open frontier (2007, 8 citations) in Computer Science > Computer Graphics & Visualization. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}

# Literal model of the acceptance predicate that the criteria text defines.
# Note: the predicate has NO reference to any problem-specific object, because the spec defines none.
def literal_verifier(payload, problem_id):
    kind = payload.get('kind')
    if kind == 'lean':
        src = payload['source']
        return ('theorem' in src) and ('sorry' not in src)
    if kind == 'exact':
        lhs = payload['lhs']
        rhs = payload['rhs']
        if not all(isinstance(v, Fraction) or isinstance(v, int) for v in (lhs, rhs)):
            return False  # zero approximation: floats are rejected
        return Fraction(lhs) == Fraction(rhs)
    return False

# 1) Does the spec define any formal target (theorem, instance, bound, function, dataset)?
target_markers = ['theorem', 'conjecture', 'instance', 'bound', 'function', 'dataset', 'inequality', 'sequence', 'parameter', 'threshold', 'input_schema']
text = json.dumps(SPEC).lower()
found = [m for m in target_markers if m in text]
print('formal-target markers found in spec:', found, '(count = %d)' % len(found))

# 2) Trivial, problem-irrelevant payloads
trivial = [
    ('Lean 1+1=2', {'kind': 'lean', 'source': 'theorem t : 1 + 1 = 2 := rfl'}),
    ('exact 1/3+1/6==1/2', {'kind': 'exact', 'lhs': Fraction(1, 3) + Fraction(1, 6), 'rhs': Fraction(1, 2)}),
    ('exact 3^2+4^2==5^2', {'kind': 'exact', 'lhs': 3**2 + 4**2, 'rhs': 5**2}),
]
acc = 0
for name, p in trivial:
    ok = literal_verifier(p, 'FORM-21509')
    acc += ok
    print('trivial payload accepted=%s : %s' % (ok, name))
print('trivial accepted: %d/%d' % (acc, len(trivial)))

# 3) Problem-invariance: identical verdicts for unrelated problem ids
ids = ['FORM-21509', 'FORM-00001', 'MATH-12345', 'PHYS-00007']
verdicts = {i: literal_verifier(trivial[0][1], i) for i in ids}
print('same payload, different problem ids ->', verdicts)
assert len(set(verdicts.values())) == 1

# 4) The paper's actual subject (visual analytics effectiveness: human task time, perceptual
#    studies, scalability) is empirical and real-valued. Zero-approximation rules reject it.
mean_task_time_with_va = 41.37 / 3.0   # seconds, float from a user study
mean_task_time_without = 55.12 / 3.0
claim = {'kind': 'exact', 'lhs': mean_task_time_with_va, 'rhs': mean_task_time_with_va}
print('legit empirical (float) claim accepted =', literal_verifier(claim, 'FORM-21509'))
print('0.1+0.2 == 0.3 as floats:', 0.1 + 0.2 == 0.3, '-> residual', abs((0.1 + 0.2) - 0.3))

assert acc == 3 and len(found) == 0
print('RESULT: verifier accepts arbitrary trivial exact statements, cannot be tied to FORM-21509,')
print('and rejects the only kind of evidence relevant to the source paper.')
