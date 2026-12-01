from fractions import Fraction

# FORM-21769 spec, reduced to the fields that matter for verification.
SPEC = {
    'id': 'FORM-21769',
    'title': 'Could Blockchain Technology Empower Patients, Improve Education, and Boost Research in Radiology Departments? An Open Question for Future Applications',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'statement_fields': ['title', 'statement', 'criteria'],
}

# Machine-checkable target fields in the spec: a theorem, a target value, a
# tolerance, an input schema, a reference answer. The spec has none of them.
TARGET_FIELDS = ['theorem', 'target_value', 'reference_answer', 'input_schema', 'formal_statement']
missing = [f for f in TARGET_FIELDS if f not in SPEC]
print('Target-defining fields missing from spec:', missing, '(%d of %d)' % (len(missing), len(TARGET_FIELDS)))
assert len(missing) == len(TARGET_FIELDS)


def criteria_as_written_verifier(spec, payload):
    # Implements the criteria literally: exact algebraic/numeric check with zero
    # approximation. The spec supplies no reference value, so the only possible
    # check is internal consistency of the payload, which the submitter controls.
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return (lhs - rhs) == 0  # zero residual, zero approximation


# Two logically opposite answers to the title question, both encoded as an
# exact identity. Nothing in the spec says how the question maps to a number.
yes_answer = {'claim': 'Blockchain DOES empower patients and boost radiology research', 'lhs': '1/3', 'rhs': '2/6'}
no_answer = {'claim': 'Blockchain does NOT help radiology departments at all', 'lhs': '7', 'rhs': '14/2'}
irrelevant = {'claim': 'Unrelated: 2+2=4 (nothing to do with radiology)', 'lhs': '4', 'rhs': '2+2' and '4'}

results = {}
for name, p in [('yes', yes_answer), ('no', no_answer), ('irrelevant', irrelevant)]:
    results[name] = criteria_as_written_verifier(SPEC, p)
    print('payload %-10s -> verifier accepts: %s' % (name, results[name]))

# Contradictory claims and an irrelevant claim all get the same verdict.
assert all(results.values())

# The verdict is independent of the problem id, so the check is not bound to FORM-21769.
other_spec = dict(SPEC, id='FORM-00000', title='Completely different problem')
assert criteria_as_written_verifier(other_spec, yes_answer) == criteria_as_written_verifier(SPEC, yes_answer) == True
print('Same payload also passes under a different problem id/title: verdict independent of problem.')

# Secondary ambiguity: 'exact numeric' does not say what number type is used.
float_ok = (0.1 + 0.2 == 0.3)
frac_ok = (Fraction('0.1') + Fraction('0.2') == Fraction('0.3'))
print('Identity 0.1+0.2==0.3: float -> %s, Fraction -> %s (adapter number type unspecified)' % (float_ok, frac_ok))
assert float_ok != frac_ok

print('CONCLUSION: tier1_formal/exact_numeric_verifier is vacuous for a qualitative question; '
      'verifier accepts yes, no, and irrelevant payloads equally, and verifier_repo is only a pending placeholder.')
