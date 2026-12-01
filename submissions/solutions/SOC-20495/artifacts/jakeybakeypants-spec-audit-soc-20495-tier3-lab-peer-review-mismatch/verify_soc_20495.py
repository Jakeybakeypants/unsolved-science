import math

SPEC = {
    'id': 'SOC-20495',
    'title': 'Communicating with citizens. The European Union communication policies between recurring crises and unsolved problems',
    'domain': 'Social Sciences',
    'subfield': 'Mass Communication & Journalism',
    'statement': 'Peer-reviewed open frontier (2019, 6 citations) in Communication & Media Studies > Mass Communication & Journalism. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20495',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}


def toks(s):
    out = []
    cur = ''
    for ch in s.lower():
        if ch.isalnum():
            cur += ch
        else:
            if len(cur) > 3:
                out.append(cur)
            cur = ''
    if len(cur) > 3:
        out.append(cur)
    return set(out)


# 1. Static checks: does the spec define any falsifiable quantity?
text = SPEC['statement'] + ' ' + SPEC['criteria']
num_tokens = [t for t in text.replace('(', ' ').replace(')', ' ').replace(',', ' ').split() if any(c.isdigit() for c in t)]
print('numeric tokens in statement+criteria:', num_tokens, '(only publication-year/citation metadata, no threshold)')
overlap = toks(SPEC['title']) & toks(SPEC['criteria'] + ' ' + SPEC['statement'])
print('title-vs-criteria/statement content-word overlap:', sorted(overlap))
threshold_words = {'threshold', 'error', 'tolerance', 'accuracy', 'p-value', 'significance', 'baseline', 'metric', 'sample', 'dataset', 'hypothesis'}
print('threshold/metric/dataset words present:', sorted(threshold_words & toks(text)))
print('verifier_repo pending:', 'pending' in SPEC['verifier_repo'])
print('tier requires lab confirmation but domain is', SPEC['domain'], '/', SPEC['subfield'], '(no wet-lab observable exists)')


# 2. Literal verifier implementing ONLY what the criteria text defines.
def literal_verifier(payload):
    # Stage 1: 'reproducible in-silico / analytical screening' -> no input,
    # metric or threshold specified; the only checkable thing is a non-empty analysis.
    stage1 = bool(str(payload.get('analysis', '')).strip())
    # Stage 2: 'lab confirmation OR expert review' -> either self-attested flag;
    # compute_runs_on=contributor_local, so nothing independent checks it.
    stage2 = bool(payload.get('lab_confirmation')) or bool(payload.get('expert_review'))
    return stage1 and stage2


claim_A = {'analysis': 'EU communication policy has succeeded in engaging citizens.', 'expert_review': True}
claim_B = {'analysis': 'EU communication policy has failed to engage citizens.', 'lab_confirmation': True}
claim_junk = {'analysis': 'x', 'expert_review': True}
claim_off_topic = {'analysis': 'Protein folding energy is minimised at 300 K.', 'lab_confirmation': True}
claim_empty_stage2 = {'analysis': 'Careful analysis with real data.'}

results = {
    'claim_A (policy succeeded)': literal_verifier(claim_A),
    'claim_B (policy failed, contradicts A)': literal_verifier(claim_B),
    'junk one-character analysis': literal_verifier(claim_junk),
    'off-topic protein claim': literal_verifier(claim_off_topic),
    'honest analysis w/o attestation flag': literal_verifier(claim_empty_stage2),
}
for k, v in results.items():
    print(f'{k}: accepted={v}')

# Discrimination power: fraction of semantically distinct claims accepted among those carrying the flag.
flagged = [claim_A, claim_B, claim_junk, claim_off_topic]
acc = sum(literal_verifier(c) for c in flagged) / len(flagged)
print('acceptance rate of contradictory/junk/off-topic flagged claims:', acc)
print('information (bits) discriminated between correct and incorrect claims by the criteria:', math.log2(1.0 / max(acc, 1e-9)))

assert acc == 1.0
assert results['claim_A (policy succeeded)'] and results['claim_B (policy failed, contradicts A)']
assert not results['honest analysis w/o attestation flag']
assert not num_tokens or all(t.strip('.').isdigit() for t in num_tokens)
print('PROOF: criteria accept contradictory, junk, and off-topic claims given a self-attested flag, and reject a genuine analysis lacking the flag; the spec has zero falsifiable content.')
