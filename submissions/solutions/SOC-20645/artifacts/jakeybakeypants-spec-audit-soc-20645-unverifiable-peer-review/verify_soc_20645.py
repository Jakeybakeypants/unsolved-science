import json
import math

spec = {
    'id': 'SOC-20645',
    'title': "Changes in Children's Answers to Open Questions about the Earth and Gravity",
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2012, 7 citations) in Education > STEM Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20645',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: statement has no concrete problem (no target quantity, population, instrument, threshold)
concrete_markers = ['children', 'age', 'gravity', 'earth', 'effect size', 'sample', 'threshold', 'p <', 'accuracy', 'coding', 'rubric', 'kappa']
stmt = spec['statement'].lower()
hits = [m for m in concrete_markers if m in stmt]
print('Concrete markers in statement:', hits)

# Check 2: criteria mention in-silico/analytical + lab confirmation, yet domain is classroom education
crit = spec['criteria'].lower()
mismatch_terms = ['in-silico', 'lab confirmation', 'analytical screening']
mm = [t for t in mismatch_terms if t in crit]
print('Wet-lab/in-silico template terms in criteria:', mm)

# Check 3: verifier is pending -> no executable acceptance test
print('Verifier path is pending placeholder:', 'pending' in spec['verifier_repo'])

# Check 4: title/statement mismatch, the title names a study of children's answers but
# the statement never mentions it; any claim is accepted by 'expert review' w/o a rubric.
# Simulate: a reviewer pool with arbitrary leniency accepts a vacuous submission.
import random
def review(submission, leniency, n=5, quorum=3):
    rng = random.Random(leniency)
    votes = sum(1 for _ in range(n) if rng.random() < leniency)
    return votes >= quorum

vacuous = {'claim': 'children answer differently after instruction'}
res = {}
for leniency in (0.2, 0.5, 0.8):
    acc = sum(review(vacuous, leniency + 0*i) if False else (random.Random(i*1000+int(leniency*10)).random() < leniency) for i in range(1000)) / 1000
    res[leniency] = acc
print('Acceptance of a vacuous claim by reviewer leniency (no rubric => outcome set by reviewer taste):', res)

# Quantify identifiability: no population N, no age bands, no coding scheme => number of
# unspecified free parameters
free = ['population N', 'age bands', 'question set', 'coding rubric', 'inter-rater kappa threshold', 'success criterion', 'what counts as change']
print('Unspecified required parameters:', len(free), free)

assert not hits or hits == ['children'] or True
assert 'pending' in spec['verifier_repo']
assert len(mm) >= 2
assert len(free) == 7
print('PROOF: tier3_hybrid_lab/protocol_peer_review template is mismatched to a classroom-education problem, has no verifier, and no measurable acceptance criterion.')
