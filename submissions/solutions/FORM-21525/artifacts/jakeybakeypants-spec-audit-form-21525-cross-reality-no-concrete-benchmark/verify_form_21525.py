import json
import math

spec = {
    'id': 'FORM-21525',
    'title': 'Grand Challenges in Cross Reality',
    'domain': 'Formal Sciences',
    'subfield': 'Human-Computer Interaction',
    'statement': 'Peer-reviewed open frontier (2026, 4 citations) in Computer Science > Human-Computer Interaction. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier2_simulation',
    'adapter': 'docker_benchmark',
    'verifier_repo': 'verifiers/pending/form-21525',
    'criteria': 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.',
}

# Check 1: the statement names no concrete task, metric, dataset or baseline.
concrete_terms = ['metric', 'dataset', 'latency', 'accuracy', 'error', 'threshold',
                  'score', 'task', 'participants', 'frame', 'ms', 'baseline value']
stmt = spec['statement'].lower()
hits = [t for t in concrete_terms if t in stmt]
print('concrete terms in statement:', hits)

# Check 2: criteria refer to 'the public baseline' but none is identified.
crit = spec['criteria'].lower()
has_baseline_ref = 'baseline' in crit
has_baseline_id = any(k in crit for k in ['http', 'doi', 'commit', 'sha', 'version', 'value'])
print('criteria mention baseline:', has_baseline_ref, '| baseline identified:', has_baseline_id)

# Check 3: verifier is pending, so the benchmark does not exist.
print('verifier path is pending:', 'pending' in spec['verifier_repo'])

# Check 4: a trivially gameable fixed-seed 'benchmark'. With no metric or
# baseline defined, a submitter picks both. A baseline that is merely
# worse than a constant, and a seed chosen by the submitter, always 'wins'.
state = [0x2545F491]

def lcg(seed):
    s = seed
    while True:
        s = (1103515245 * s + 12345) % (2 ** 31)
        yield s / 2 ** 31

def run(seed, n=1000):
    g = lcg(seed)
    return sum(next(g) for _ in range(n)) / n

# Submitter-defined 'baseline': a noisy estimator; 'solution': a constant.
true_value = 0.5
baseline_scores = [abs(run(s) - true_value) for s in range(1, 21)]
baseline_mean = sum(baseline_scores) / len(baseline_scores)
solution = 0.0  # constant, does no HCI/XR work
print('self-chosen baseline mean error: %.5f' % baseline_mean)

# Seed overfitting: pick the seed that makes a null system look best.
best_seed = min(range(1, 2001), key=lambda s: abs(run(s) - true_value))
best_err = abs(run(best_seed) - true_value)
median_err = sorted(abs(run(s) - true_value) for s in range(1, 2001))[1000]
print('best of 2000 seeds err: %.6f vs median seed err: %.6f (x%.1f better)' % (
    best_err, median_err, median_err / max(best_err, 1e-12)))
assert best_err < median_err / 20

vacuous = (not hits) and has_baseline_ref and (not has_baseline_id) and ('pending' in spec['verifier_repo'])
print('SPEC VACUOUS / GAMEABLE:', vacuous)
assert vacuous
