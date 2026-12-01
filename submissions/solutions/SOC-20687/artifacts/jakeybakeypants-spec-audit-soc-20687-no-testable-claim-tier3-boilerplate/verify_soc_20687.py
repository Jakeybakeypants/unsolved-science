import math
import random
import hashlib

SPEC = {
    'id': 'SOC-20687',
    'title': 'Consensus, Disagreements, and Open Questions in the Psychology of Misinformation',
    'statement': 'Peer-reviewed open frontier (2026, 2 citations) in Communication & Media Studies > Digital & Social Media. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20687',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== 1. Testable content in statement + criteria ===')
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
digits = sum(ch.isdigit() for ch in SPEC['criteria'])
needed = ['threshold', 'metric', 'dataset', 'effect size', 'alpha', 'seed', 'tolerance',
          'sample size', 'preregist', 'accuracy', 'auc', 'p <', 'p<', 'ci ', 'baseline',
          'hypothesis', 'estimand', 'prove', 'compute', 'find a', 'show that']
found = [k for k in needed if k in text]
print('numeric tokens in criteria        :', digits)
print('quantitative/problem keywords hit :', found)
print('contains an explicit question mark :', '?' in text)
print('verifier path marked pending       :', 'pending' in SPEC['verifier_repo'])
assert digits == 0 and not found and 'pending' in SPEC['verifier_repo']

print()
print('=== 2. Literal reading of stage 1 (reproducible in-silico screening) ===')

def stage1_reproducible(submission_text):
    # The only operationalisable reading: running the screen twice gives the same output.
    def run(s):
        return hashlib.sha256(s.encode()).hexdigest()
    return run(submission_text) == run(submission_text)

rng = random.Random(0)
garbage = [''.join(rng.choice('abcdefghij ') for _ in range(50)) for _ in range(1000)]
pass_garbage = sum(stage1_reproducible(g) for g in garbage)
print('random-gibberish submissions passing stage 1: %d / 1000' % pass_garbage)
assert pass_garbage == 1000

claim_a = 'Accuracy-nudge interventions reduce belief in misinformation (consensus claim).'
claim_b = 'Accuracy-nudge interventions do NOT reduce belief in misinformation.'
both = stage1_reproducible(claim_a) and stage1_reproducible(claim_b)
print('mutually contradictory claims both pass stage 1:', both)
assert both

print()
print('=== 3. Stage 2 (expert review) has no rule, so the acceptance rate is a free parameter ===')
# Same submission, same reviewer quality (each reviewer approves w.p. p). Only the unspecified
# rule (number of reviewers / quorum) varies.

def accept_prob(p, n, k):
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))

p = 0.5
rules = {'any 1 of 3': (3, 1), 'majority 2 of 3': (3, 2), 'unanimous 3 of 3': (3, 3),
         'any 1 of 1': (1, 1), 'any 1 of 5': (5, 1), 'unanimous 5 of 5': (5, 5)}
vals = {}
for name, (n, k) in rules.items():
    vals[name] = accept_prob(p, n, k)
    print('%-18s acceptance prob = %.4f' % (name, vals[name]))
spread = max(vals.values()) - min(vals.values())
print('spread across equally-compliant readings: %.4f' % spread)
assert spread > 0.9

print()
print('=== 4. Tier/verifier mismatch ===')
print('tier =', SPEC['tier'], '(requires experimental lab confirmation)')
print('adapter =', SPEC['adapter'], '| compute_runs_on =', SPEC['compute_runs_on'])
print('Source is an Annual Review of Psychology synthesis, not a single hypothesis; it has no')
print('wet-lab assay, and no machine verifier exists (verifier_repo is pending).')
print()
print('RESULT: the spec contains no testable claim, so any submission, including contradictory')
print('ones, satisfies the criteria literally, and the pass/fail outcome depends on an')
print('unspecified review rule.')
