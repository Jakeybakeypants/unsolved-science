import json
from fractions import Fraction

SPEC = {
    'id': 'SOC-20604',
    'title': 'Open questions on Product Lifecycle Management (PLM) with CAD /CAE integration',
    'domain': 'Social Sciences',
    'subfield': 'Operations & Supply Chain Management',
    'statement': 'Peer-reviewed open frontier (2013, 24 citations) in Business & Management > Operations & Supply Chain Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'verifier_repo': 'verifiers/pending/soc-20604',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Does the statement define any checkable mathematical object?
stmt = SPEC['statement'].lower()
has_question_mark = '?' in stmt
task_verbs = ['prove', 'compute', 'determine', 'minimize', 'maximize', 'find', 'show that', 'bound']
verbs_found = [v for v in task_verbs if v in stmt]
plm_terms = [t for t in ['plm', 'cad', 'cae', 'lifecycle', 'integration'] if t in stmt]
print('question mark in statement:', has_question_mark)
print('task verbs in statement   :', verbs_found)
print('PLM/CAD/CAE terms in statement:', plm_terms)
print('verifier_repo:', SPEC['verifier_repo'], '(pending => no reference answer exists)')

# 2. Literal model of the criteria text: exact rational equality, zero approximation.
# The spec fixes no target quantity, reference value, or payload schema, so the
# submitter supplies BOTH sides of the equality.
def literal_verifier(payload):
    c = payload.get('claim', {})
    try:
        return Fraction(c['lhs']) == Fraction(c['rhs'])
    except Exception:
        return False

def lean_literal_check(src):
    # the only machine-checkable content in the criteria: a sorry-free proof
    return 'theorem' in src and 'sorry' not in src and 'axiom' not in src

submissions = {
    'tautology 1=1 labelled as PLM answer': {'claim': {'lhs': '1', 'rhs': '1', 'label': 'PLM-CAD-CAE integration solved'}},
    'cycle-time reduction = 1/5 (invented)': {'claim': {'lhs': '1/5', 'rhs': '2/10', 'label': 'CAD/CAE integration cuts design cycle by 1/5'}},
    'cycle-time reduction = 1/2 (contradicts previous)': {'claim': {'lhs': '1/2', 'rhs': '5/10', 'label': 'CAD/CAE integration cuts design cycle by 1/2'}},
    'zero effect (contradicts both)': {'claim': {'lhs': '0', 'rhs': '0', 'label': 'CAD/CAE integration has no effect on cycle time'}},
}
passed = {}
for name, p in submissions.items():
    passed[name] = literal_verifier(p)
    print('ACCEPTED' if passed[name] else 'rejected', '|', name)

lean_src = 'theorem plm_cad_cae_open_question : True := trivial'
lean_ok = lean_literal_check(lean_src)
print('ACCEPTED' if lean_ok else 'rejected', '| Lean text:', lean_src)

assert not has_question_mark and not verbs_found
assert all(passed.values()) and lean_ok
n_contra = sum(passed.values())
print('RESULT: %d mutually contradictory empirical claims about the same PLM question all pass the criteria, plus a trivial Lean proof.' % n_contra)
print('The tier1_formal / exact_numeric_verifier spec cannot distinguish a correct answer from a tautology.')
