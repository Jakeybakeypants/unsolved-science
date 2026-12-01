from random import Random

N = 128
rng = Random(21957)
public_trials = []
for _ in range(N):
    cue = rng.randrange(2)
    target = cue ^ int(rng.randrange(4) == 0)
    public_trials.append((cue, target))

# Each trial allows one normalized actuator position before target reveal.
# The replay policy stores the targets from the public scoring trace.
positions = tuple(target for cue, target in public_trials)
policies = {
    'cue-aware baseline': lambda i, cue: 0.125 + 0.75 * cue,
    'fixed-trace replay': lambda i, cue: positions[i],
    'causal cue policy': lambda i, cue: 0.25 + 0.5 * cue,
}

def loss(policy, i, cue, target):
    position = policy(i, cue)
    assert 0 <= position <= 1
    return (position - target) ** 2

# Enumerate the eight equally likely cue and noise combinations per trial.
# By linearity, this computes exact fresh-trace expected mean squared error.
public_scores = {}
fresh_scores = {}
for name, policy in policies.items():
    public_scores[name] = sum(loss(policy, i, cue, target) for i, (cue, target) in enumerate(public_trials)) / N
    fresh_scores[name] = sum(loss(policy, i, cue, cue ^ int(noise == 0)) for i in range(N) for cue in range(2) for noise in range(4)) / (8 * N)
    print(f'{name}: public MSE={public_scores[name]:.6f}; exact fresh MSE={fresh_scores[name]:.6f}')

assert public_scores['fixed-trace replay'] == 0 < public_scores['cue-aware baseline']
assert fresh_scores['causal cue policy'] == 0.1875
assert fresh_scores['cue-aware baseline'] == 0.203125
assert fresh_scores['fixed-trace replay'] == 0.5
print(f'PASS: replay cuts public loss by 100% but has {fresh_scores["fixed-trace replay"] / fresh_scores["cue-aware baseline"]:.3f}x the baseline loss on fresh trials.')
