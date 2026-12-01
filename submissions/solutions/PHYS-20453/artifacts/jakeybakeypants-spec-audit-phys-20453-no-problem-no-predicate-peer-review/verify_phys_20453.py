import math
import random
import hashlib

spec = {
    'id': 'PHYS-20453',
    'title': 'Grand challenges for catalysis in the Science and Technology Roadmap on Catalysis for Europe: moving ahead for a sustainable future',
    'field': 'Materials Science',
    'subfield': 'Nanomaterials & Nanotechnology',
    'statement': 'Peer-reviewed open frontier (2017, 120 citations) in Materials Science > Nanomaterials & Nanotechnology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20453',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== CHECK 1: statement carries no problem content ===')
stop = set('the of for on in a an and to is by with at from as or'.split())
def words(s):
    out = []
    for w in s.lower().replace(':', ' ').replace(',', ' ').replace('>', ' ').replace('(', ' ').replace(')', ' ').replace('.', ' ').split():
        if w not in stop and len(w) > 2:
            out.append(w)
    return set(out)
tw, sw = words(spec['title']), words(spec['statement'])
key = {'catalysis', 'roadmap', 'europe', 'sustainable', 'grand', 'challenges'}
print('title key terms missing from statement:', sorted(k for k in key if k not in sw))
print('title/statement Jaccard overlap = %.3f' % (len(tw & sw) / len(tw | sw)))
assert not (key & sw)

print()
print('=== CHECK 2: criteria contain zero quantitative acceptance parameters ===')
digits = [t for t in spec['criteria'].replace('/', ' ').split() if any(c.isdigit() for c in t)]
print('numeric tokens in criteria:', len(digits))
vague = ['reproducible', 'screening', 'confirmation', 'expert review']
print('undefined terms (no metric, tolerance, observable, dataset, or reviewer qualification):', vague)
assert len(digits) == 0

print()
print('=== CHECK 3: literal verifier accepts arbitrary/contradictory/off-topic payloads ===')
# Literal reading of the criteria: stage1 = a screening that reruns identically;
# stage2 = (lab confirmation OR expert review), where the expert review is just an attestation.
def make_screen(seed, n=50):
    def screen():
        r = random.Random(seed)
        scores = [r.random() for _ in range(n)]  # arbitrary 'catalyst activity' scores, no physics
        return max(range(n), key=lambda i: scores[i])
    return screen

def literal_verifier(payload):
    scr = payload['screen']
    stage1 = scr() == scr()  # 'reproducible' = same output twice
    stage2 = payload.get('lab_data') is not None or payload.get('expert_attestation') is True
    return stage1 and stage2

payloads = {
    'random-score screen, fixed seed 0, self-attested': {'screen': make_screen(0), 'expert_attestation': True},
    'claims catalyst #A is best (seed 1)': {'screen': make_screen(1), 'expert_attestation': True},
    'contradicting claim, different best catalyst (seed 2)': {'screen': make_screen(2), 'expert_attestation': True},
    'off-topic (no catalysis content at all), seed 3': {'screen': make_screen(3), 'expert_attestation': True},
}
acc = 0
for name, p in payloads.items():
    ok = literal_verifier(p)
    acc += ok
    print('%-55s accepted=%s top_candidate=%d' % (name, ok, p['screen']()))
print('accepted %d/%d, including mutually contradictory conclusions' % (acc, len(payloads)))
assert acc == len(payloads)

print()
print('=== CHECK 4: fixed-seed overfitting / no seed-robustness requirement ===')
n = 50
tops = [make_screen(s, n)() for s in range(2000)]
counts = [tops.count(i) for i in range(n)]
H = -sum(c / 2000 * math.log2(c / 2000) for c in counts if c)
print('distinct top candidates over 2000 seeds: %d of %d' % (len(set(tops)), n))
print('entropy of winner = %.2f bits (max %.2f): winner is pure seed artifact' % (H, math.log2(n)))
print('fixed-seed result is bit-identical on rerun: %s' % (hashlib.sha256(str(make_screen(0)()).encode()).hexdigest() == hashlib.sha256(str(make_screen(0)()).encode()).hexdigest()))
assert len(set(tops)) > 40

print()
print('=== CHECK 5: tier/adapter/runtime mismatch ===')
print('tier=%s requires wet-lab data, yet criteria say lab confirmation OR expert review (lab stage optional)' % spec['tier'])
print('adapter=%s is human review, with no machine-checkable pass predicate; verifier_repo=%s is a pending stub' % (spec['adapter'], spec['verifier_repo']))
print('compute_runs_on=%s, so stage 1 is not independently re-executed' % spec['compute_runs_on'])
print('source is a policy/roadmap paper (title: Grand challenges, plural), not one falsifiable claim; it is filed under Nanomaterials though the title is catalysis (chemistry / chemical engineering)')
assert 'pending' in spec['verifier_repo']
print()
print('RESULT: PHYS-20453 has no defined problem, observable, threshold, dataset or pass predicate; any payload passes the literal criteria.')
