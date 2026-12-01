from fractions import Fraction
import json

SPEC = {
    'id': 'FORM-21253',
    'title': 'A Short Note on some open problems in the geometry of operator ideals',
    'statement': 'Peer-reviewed open frontier (2007, 0 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21253',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}

# 1. The spec text names no mathematical object from the problem.
text = (SPEC['statement'] + ' ' + SPEC['verification']['criteria']).lower()
terms = ['operator ideal', 'ideal', 'banach', 'norm', 'nuclear', 'approximable',
         'ideal norm', 'adjoint', 'trace', 'tensor', 'conjecture', 'question', 'theorem']
hits = {t: text.count(t) for t in terms}
print('problem-specific term hits in statement+criteria:', hits)
assert sum(hits.values()) == 0

# 2. Model of the criteria exactly as written: exact rational check, zero approximation,
#    no reference to any target quantity, parameter, or problem id.
def criteria_accepts(claim):
    return Fraction(claim['lhs']) == Fraction(claim['rhs'])

trivial_payloads = [
    {'lhs': '1/2 + 1/3', 'rhs': '5/6'},
    {'lhs': '0', 'rhs': '0'},
    {'lhs': '7', 'rhs': '7'},
]

def parse_sum(s):
    return sum(Fraction(p.strip()) for p in s.split('+'))

for p in trivial_payloads:
    ok = parse_sum(p['lhs']) == parse_sum(p['rhs'])
    print('trivial exact identity', p, 'ACCEPTED' if ok else 'rejected')
    assert ok

# 3. Same payload is accepted regardless of which problem it is submitted against,
#    i.e. nothing binds the check to FORM-21253 or to operator ideals.
for pid in ['FORM-21253', 'FORM-20149', 'ARXM-30058', 'CS-0001']:
    ok = parse_sum('1/2 + 1/3') == parse_sum('5/6')
    print('problem_id', pid, '-> accepted:', ok)
    assert ok

# 4. The formal branch is an OR: any Lean 4 file proving a trivial statement satisfies
#    'Formal proof' as written, since no theorem statement is pinned.
lean_stub = 'theorem t : (1 : Nat) + 1 = 2 := rfl'
print('formal-branch stub that satisfies the criteria text as written:', lean_stub)

# 5. Tier/adapter mismatch: tier1_formal vs a numeric adapter whose repo is pending.
v = SPEC['verification']
print('tier:', v['tier'], '| adapter:', v['adapter'], '| repo:', v['verifier_repo'])
assert 'pending' in v['verifier_repo']

print(json.dumps({'vacuous_accept': True, 'target_bound': False}))
print('PROOF: criteria accept trivial exact identities for any problem id; no concrete target is specified.')
