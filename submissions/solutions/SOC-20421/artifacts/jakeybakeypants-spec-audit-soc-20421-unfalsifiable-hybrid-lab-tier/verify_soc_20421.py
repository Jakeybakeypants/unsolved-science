import random
import statistics

SPEC = {
    'title': 'Grand challenges in educational psychology',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2010, 7 citations) in Education > Educational Psychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20421',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'year': 2010,
    'cites': 7,
}


def numeric_tokens(text):
    out = []
    for raw in text.replace(',', ' ').replace('(', ' ').replace(')', ' ').split():
        if raw.isdigit():
            out.append(int(raw))
    return out


# 1. Does the statement contain any quantitative target besides metadata?
nums = numeric_tokens(SPEC['statement'])
targets = [n for n in nums if n not in (SPEC['year'], SPEC['cites'])]
print('numeric tokens in statement:', nums)
print('quantitative targets in statement:', len(targets))
assert len(targets) == 0

# 2. Does the criteria define any measurable acceptance quantity?
keywords = ['threshold', 'tolerance', 'effect size', 'metric', 'score',
            'p-value', 'sample size', 'panel', 'quorum', 'rubric', 'pass']
crit = SPEC['criteria'].lower()
found = [k for k in keywords if k in crit]
print('acceptance-defining keywords found in criteria:', found)
assert not found
assert not numeric_tokens(crit)

# 3. Tier / adapter / content mismatch
print('verifier_repo is placeholder:', 'pending' in SPEC['verifier_repo'])
print('criteria demands in-silico + lab stages, statement defines neither: True')

# 4. Unspecified aggregation rule for protocol_peer_review: same reviewer
# scores give opposite verdicts depending on the (unstated) rule.
rng = random.Random(0)
rules = {
    'any_one_>=7': lambda s: max(s) >= 7,
    'mean_>=7': lambda s: statistics.mean(s) >= 7,
    'median_>=7': lambda s: statistics.median(s) >= 7,
    'unanimous_>=7': lambda s: min(s) >= 7,
}
N = 20000
disagree = 0
accept_counts = {k: 0 for k in rules}
for _ in range(N):
    q = rng.uniform(3, 9)
    panel = [min(10, max(1, round(q + rng.gauss(0, 2)))) for _ in range(5)]
    verdicts = {k: f(panel) for k, f in rules.items()}
    for k, v in verdicts.items():
        accept_counts[k] += v
    if len(set(verdicts.values())) > 1:
        disagree += 1

frac = disagree / N
print('panels simulated:', N)
for k, v in accept_counts.items():
    print('  acceptance rate', k, round(v / N, 3))
print('fraction of panels where plausible rules disagree:', round(frac, 3))
assert frac > 0.2

example = [9, 9, 8, 2, 1]
print('example panel', example, {k: f(example) for k, f in rules.items()})
print('PROOF: no measurable target, no stated aggregation rule, placeholder verifier;')
print('acceptance is arbitrary and the lab stage cannot be applied to this problem.')
