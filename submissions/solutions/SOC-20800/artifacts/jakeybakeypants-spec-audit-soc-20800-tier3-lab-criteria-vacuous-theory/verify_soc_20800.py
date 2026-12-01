import hashlib
import json

spec = {
    'id': 'SOC-20800',
    'title': 'Political Freedom as an Open Question',
    'field': 'Political Science',
    'subfield': 'Political Theory',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Political Science > Political Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. Concreteness audit of the statement: count measurable or checkable elements.
stmt = spec['statement'].lower()
concrete_markers = ['prove', 'show that', 'compute', 'estimate', 'bound', 'theorem',
                    'dataset', 'sample', 'threshold', 'p <', 'measure', 'define',
                    'hypothesis', 'conjecture', 'function', 'index']
hits = [m for m in concrete_markers if m in stmt]
print('concrete markers in statement:', len(hits), hits)
print('statement chars:', len(spec['statement']),
      '| title-specific words reused in statement:',
      sorted(set(spec['title'].lower().split()) & set(stmt.replace('>', ' ').split())))

# 2. Literal implementation of the criteria text as a checker.
# Stage 1: any deterministic, re-runnable script output (no target value is defined).
# Stage 2: 'experimental lab confirmation OR expert review' -> disjunction, self-attested.
def literal_verifier(sub):
    out1 = sub['script'](sub['seed'])
    out2 = sub['script'](sub['seed'])
    stage1 = out1 == out2
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

def trivial_script(seed):
    return hashlib.sha256(str(seed).encode()).hexdigest()

sub_a = {'claim': 'Political freedom is exclusively negative liberty (non-interference).',
         'script': trivial_script, 'seed': 1, 'expert_review': 'self-attested: approved'}
sub_b = {'claim': 'Political freedom is exclusively positive liberty, and negative liberty is not freedom.',
         'script': trivial_script, 'seed': 1, 'expert_review': 'self-attested: approved'}
sub_c = {'claim': '', 'script': lambda s: 0, 'seed': 0, 'expert_review': 'ok'}

res = {k: literal_verifier(v) for k, v in (('A', sub_a), ('B', sub_b), ('C_empty_claim', sub_c))}
print('verdicts:', json.dumps(res))
print('contradictory claims A and B both accepted:', res['A'] and res['B'])
print('empty claim accepted:', res['C_empty_claim'])

# 3. Tier/verifier mismatch: tier demands a lab stage, but the discipline has no lab observable.
lab_required = 'experimental lab confirmation' in spec['criteria']
lab_observable_defined = any(w in stmt for w in ['assay', 'cell', 'sample', 'instrument', 'experiment'])
print('criteria require lab confirmation:', lab_required,
      '| any lab observable in statement:', lab_observable_defined)

assert res['A'] and res['B'] and res['C_empty_claim']
assert len(hits) == 0 and lab_required and not lab_observable_defined
print('PROOF: criteria are a vacuous disjunction; contradictory and empty claims all pass.')
