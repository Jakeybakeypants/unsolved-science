import re
import random

spec = {
    'id': 'HLTH-20296',
    'title': 'Unsolved problems in CDH follow-up',
    'statement': 'Peer-reviewed open frontier (2022, 7 citations) in Medicine & Clinical Sciences > Pediatrics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20296',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. Concrete measurable content in statement + criteria (numbers, units, thresholds, endpoints)
text = spec['statement'] + ' ' + spec['criteria']
nums = re.findall(r'\d+(?:\.\d+)?', spec['statement'].split('Pediatrics')[1] + ' ' + spec['criteria'])
endpoint_words = ['survival', 'mortality', 'ecmo', 'lung', 'hypoplasia', 'auc', 'hazard', 'threshold', 'cohort', 'outcome', 'sensitivity', 'p-value', 'tolerance']
found = [w for w in endpoint_words if w in text.lower()]
print('numeric thresholds in actionable text:', len(nums))
print('clinical endpoint / metric words found:', found)

# 2. Acronym ambiguity: CDH is never expanded in title or statement
expansions = ['congenital diaphragmatic hernia', 'congenital dislocation of the hip', 'chronic daily headache', 'cadherin (CDH1/CDH2 genes)', 'congenital dyserythropoietic anemia (CDA/CDH-like)', 'cdh = coronary disease/heart']
expanded = any(e.split(' (')[0] in spec['title'].lower() + spec['statement'].lower() for e in expansions)
print('CDH expanded in spec:', expanded, '| candidate expansions:', len(expansions))

# 3. Model the stated gate. Stage 1 has no metric, no dataset, no seed, no pass threshold.
# Stage 2 is 'lab confirmation OR expert review' -> a disjunction satisfied by review alone.
def stage1(sub):
    return isinstance(sub.get('claim'), str) and len(sub['claim']) > 0  # only thing 'reproducible screening' can mean without a metric

def stage2(sub):
    return sub.get('lab') is True or sub.get('expert_review') is True

def gate(sub):
    return stage1(sub) and stage2(sub)

random.seed(0)
words = ['CDH', 'follow-up', 'lung', 'ECMO', 'banana', 'quantum', 'zebra', 'trial', 'xyz']
passed = 0
N = 2000
for _ in range(N):
    claim = ' '.join(random.choice(words) for _ in range(random.randint(1, 8)))
    sub = {'claim': claim, 'expert_review': True, 'lab': random.random() < 0.0}
    passed += gate(sub)
print('random nonsense claims passing gate: %d / %d' % (passed, N))

# 4. Mutually contradictory claims both pass: no identifiable target quantity
a = {'claim': 'CDH follow-up survival improves with protocol X', 'expert_review': True}
b = {'claim': 'CDH follow-up survival worsens with protocol X', 'expert_review': True}
print('contradictory claims both accepted:', gate(a) and gate(b))

# 5. Tier/verifier mismatch
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
print('tier requires lab but follow-up of a pediatric surgical cohort has no wet-lab assay defined:', 'assay' not in text.lower())

assert len(nums) == 0 and not expanded and passed == N and gate(a) and gate(b)
print('PROOF: spec is unfalsifiable; every non-empty claim with any review passes.')
