import random

SPEC = {
    'id': 'LIFE-20029',
    'title': 'Some Open Problems about Catalytic, Numerical, and Spiking Neural P Systems - (Extended Abstract).',
    'subfield': 'Biomedical Engineering & Imaging',
    'statement': ('Peer-reviewed open frontier (2013, 1 citations) in Biomedical Sciences > Biomedical Engineering & Imaging. '
                  'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20029',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}


def toks(s):
    return set(w.strip(',.()-:;/').lower() for w in s.split())


print('=== Check 1: domain / subfield mismatch ===')
MEMBRANE = {'catalytic', 'numerical', 'spiking', 'neural', 'p', 'systems'}
BIOMED = {'biomedical', 'imaging', 'engineering', 'clinical', 'cell', 'tissue', 'patient', 'assay', 'protein', 'gene', 'tumor'}
title_t = toks(SPEC['title'])
sub_t = toks(SPEC['subfield'])
print('title membrane-computing tokens:', sorted(title_t & MEMBRANE))
print('title biomedical tokens        :', sorted(title_t & BIOMED))
print('title/subfield token overlap   :', sorted(title_t & sub_t))
assert len(title_t & MEMBRANE) >= 4 and len(title_t & BIOMED) == 0 and len(title_t & sub_t) == 0

print('=== Check 2: statement + criteria carry zero problem-specific content ===')
keywords = ['catalytic', 'numerical', 'spiking', 'p system', 'membrane', 'universal', 'catalyst', 'neuron', 'spike']
blob = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
hits = [k for k in keywords if k in blob]
print('problem-specific keywords found in statement+criteria:', hits)
assert hits == []

print('=== Check 3: tier3 lab stage is nominal ===')
crit = SPEC['criteria'].lower()
print('criteria offers "lab confirmation OR expert review":', 'confirmation or expert review' in crit)
print('verifier_repo is a pending placeholder:', 'pending' in SPEC['verifier_repo'])
assert 'confirmation or expert review' in crit and 'pending' in SPEC['verifier_repo']

print('=== Check 4: fixed-seed reproducibility hides nondeterminism of P systems ===')
# Toy nondeterministic spiking neural P system, one neuron, 2 spikes initially.
# s=2: rule A  a^2/a -> a (s becomes 1, emit 1) OR rule B a^2 -> a (s becomes 0, emit 1)
# s=1: rule C  a -> a (s becomes 0, emit 1)
# Result = total spikes emitted to the environment.

def run(rng):
    s, emitted = 2, 0
    while s > 0:
        if s == 2:
            if rng.choice('AB') == 'A':
                s = 1
            else:
                s = 0
        else:
            s = 0
        emitted += 1
    return emitted


def exhaustive(s=2):
    if s == 0:
        return {0}
    if s == 2:
        return {1 + x for x in exhaustive(1)} | {1 + x for x in exhaustive(0)}
    return {1 + x for x in exhaustive(0)}


true_set = exhaustive()
for seed in range(40):
    if run(random.Random(seed)) != run(random.Random(seed)):
        raise SystemExit('replay not reproducible')
print('same-seed replay identical for 40 seeds: True')

# Contributor claims the system computes exactly {v}, backed by a fixed-seed script
seed_claim = 1
claimed_value = run(random.Random(seed_claim))
claimed_set = {claimed_value}
# Stage-1 style check: rerun the contributor's script, compare with claim
stage1_pass = run(random.Random(seed_claim)) in claimed_set
print('claimed set (fixed seed %d):' % seed_claim, claimed_set, '-> stage-1 reproducibility check passes:', stage1_pass)
print('true set by exhaustive enumeration:', true_set)
empirical = set(run(random.Random(s)) for s in range(200))
print('set observed over 200 seeds:', empirical)
assert stage1_pass and claimed_set != true_set and empirical == true_set

print('=== Check 5: contradictory claims both satisfy every machine-checkable criterion ===')

def spec_gate(claim):
    # Only things the stated criteria can check: a replayable script and a review flag.
    return claim['script_replays'] and claim['reviewer_signed']

claim_a = {'text': 'computes exactly {1}', 'script_replays': True, 'reviewer_signed': True}
claim_b = {'text': 'computes exactly {2}', 'script_replays': True, 'reviewer_signed': True}
print('claim A passes:', spec_gate(claim_a), '| claim B passes:', spec_gate(claim_b))
assert spec_gate(claim_a) and spec_gate(claim_b)

print('PROOF COMPLETE: wrong domain, content-free statement, nominal lab tier, and a fixed-seed gaming vector for nondeterministic P systems.')
