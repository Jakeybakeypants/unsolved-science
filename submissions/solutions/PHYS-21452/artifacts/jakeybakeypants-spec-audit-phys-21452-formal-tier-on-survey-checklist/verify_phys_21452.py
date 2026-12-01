from fractions import Fraction
import re

spec = {
    'id': 'PHYS-21452',
    'title': 'Surveying volcanic crises exercises: From open-question questionnaires to a prototype checklist',
    'statement': 'Peer-reviewed open frontier (2023, 4 citations) in Environmental Science > Natural Hazards & Disaster Science. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/phys-21452',
}

print('== 1. Does the statement define any target quantity? ==')
nums = re.findall(r'\d+', spec['statement'])
print('numbers in statement:', nums, '(publication year and citation count only; metadata, not a target)')
assert nums == ['2023', '4']
print('no theorem, input schema, target value, tolerance or acceptance predicate is given.')

print()
print('== 2. Model of the criteria as written: exact numeric verification, zero approximation ==')

def exact_numeric_verifier(payload):
    # Literal reading of the criteria. Nothing links the payload to PHYS-21452.
    return all(Fraction(l) == Fraction(r) for l, r in payload['claims'])

trivial = {'claims': [('1/3', '2/6'), ('7', '7')]}
r1 = exact_numeric_verifier(trivial)
print('payload unrelated to volcanoes (1/3 == 2/6, 7 == 7) verified:', r1)
assert r1

print()
print('== 3. Incompatible "prototype checklists" are both accepted ==')

def checklist_claim(n_items, weight):
    total = Fraction(weight) * n_items
    return {'claims': [(total, Fraction(weight) * n_items)]}

cA = checklist_claim(5, '1/5')
cB = checklist_claim(50, '3/7')
rA = exact_numeric_verifier(cA)
rB = exact_numeric_verifier(cB)
print('5-item checklist, total score', cA['claims'][0][0], 'verified:', rA)
print('50-item checklist, total score', cB['claims'][0][0], 'verified:', rB)
assert rA and rB
print('Two contradictory deliverables both pass because there is no ground truth, so the score is unidentifiable.')

print()
print('== 4. Exact vs float ambiguity is unspecified ==')
print('float 0.1+0.2==0.3 :', 0.1 + 0.2 == 0.3)
print('Fraction same      :', Fraction('0.1') + Fraction('0.2') == Fraction('0.3'))
assert (0.1 + 0.2 == 0.3) is False
print('The criteria do not say which arithmetic is used, so identical claims can pass or fail.')

print()
print('== 5. Tier/source mismatch ==')
needed = ['theorem_statement', 'input_schema', 'target_value', 'acceptance_predicate']
present = [k for k in needed if k in spec]
print('formal-verification fields present in spec:', present)
assert present == []
print('The source paper (J. Volcanology & Geothermal Research 2023) is an empirical survey of exercise questionnaires, not a theorem or numeric identity.')
print('tier1_formal + exact_numeric_verifier cannot meaningfully check it, and the verifier repo is only a pending placeholder.')
print()
print('RESULT: a vacuous exact-arithmetic payload satisfies the stated criteria, so the spec is gameable.')
