import json, random, re

SPEC = json.loads(r'''
{
 "id": "SOC-20775",
 "title": "Can AI Fix Distracted CFO Syndrome? It\u2019s Still an Open Question",
 "domain": "Social Sciences",
 "field": "Business & Management",
 "subfield": "Information Systems & Digital Business",
 "statement": "Peer-reviewed open frontier (2024, 0 citations) in Business & Management > Information Systems & Digital Business. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
 "verification": {
  "tier": "tier3_hybrid_lab",
  "adapter": "protocol_peer_review",
  "verifier_repo": "verifiers/pending/soc-20775",
  "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
  "compute_runs_on": "contributor_local"
 }
}
''')

stmt = SPEC['statement']
crit = SPEC['verification']['criteria']
ver = SPEC['verification']

print('=== CHECK 1: does the statement define any checkable quantity? ===')
stripped = re.sub(r'\(2024, 0 citations\)', '', stmt)
nums = re.findall(r'\d+(?:\.\d+)?', stripped)
metric_words = ['accuracy','error','threshold','p-value','dataset','baseline','metric','rmse','auc',
                'sample','n=','hypothesis','variable','outcome','effect','measure','score','percent','%']
found = [w for w in metric_words if w in (stmt + ' ' + crit).lower()]
print('numeric thresholds in statement/criteria:', nums)
print('metric/observable/dataset/hypothesis words found:', found)
assert not nums and not found
print('=> no observable, dataset, effect size, or acceptance threshold is defined.')

print()
print('=== CHECK 2: tier/domain mismatch ===')
lab_terms = ['lab' in ver['tier'], 'lab' in crit.lower()]
social = SPEC['domain'] == 'Social Sciences'
material_terms = ['assay','cell','sample','reagent','instrument','specimen','wet']
print('tier demands lab:', lab_terms, '| domain:', SPEC['domain'], '/', SPEC['subfield'])
print('wet-lab material terms in spec:', [m for m in material_terms if m in (stmt+crit).lower()])
assert all(lab_terms) and social
print('=> hybrid_lab tier assigned to a management/IS opinion-style question with no lab-testable object.')

print()
print('=== CHECK 3: criteria as a literal acceptance function ===')
print('verifier_repo:', ver['verifier_repo'], '(pending: no executable verifier)')
print('compute_runs_on:', ver['compute_runs_on'], '(stage 1 is self-reported)')
print('criteria uses disjunction "lab confirmation OR expert review":', ' or ' in crit)

def literal_verifier(sub):
    # Literal reading of the criteria. Stage 1: some 'reproducible screening' is claimed.
    # No observable is defined, so reproducibility reduces to a boolean flag.
    stage1 = bool(sub.get('screening_claimed'))
    # Stage 2: lab confirmation OR expert review (disjunction makes the lab optional).
    stage2 = bool(sub.get('lab_confirmed')) or bool(sub.get('expert_review'))
    return stage1 and stage2

rng = random.Random(0)
claims = ['AI fully fixes distracted-CFO syndrome',
          'AI makes distracted-CFO syndrome strictly worse',
          'AI has no effect on distracted-CFO syndrome',
          'the question is ill-posed']
pass_count = 0
N = 1000
verdicts_by_claim = {c: 0 for c in claims}
for i in range(N):
    c = rng.choice(claims)
    sub = {
        'claim': c,
        'screening_claimed': True,
        'fake_metric': rng.random(),   # arbitrary number, nothing checks it
        'lab_confirmed': False,        # no lab exists for this problem
        'expert_review': True,         # one friendly reviewer suffices
    }
    ok = literal_verifier(sub)
    pass_count += ok
    verdicts_by_claim[c] += ok
print(f'passed {pass_count}/{N} random submissions with arbitrary numbers and lab_confirmed=False')
print('pass counts per mutually contradictory claim:', verdicts_by_claim)
assert pass_count == N
assert all(v > 0 for v in verdicts_by_claim.values())

print()
print('=== CONCLUSION ===')
print('Contradictory claims (AI fixes it / makes it worse / no effect) are all accepted at 100%.')
print('The acceptance outcome does not depend on the scientific content of the payload.')
print('The "hybrid lab" tier collapses to a single unspecified expert-review opinion.')
print('LOOPHOLE DEMONSTRATED: spec is unfalsifiable and tier/verifier are mismatched.')
