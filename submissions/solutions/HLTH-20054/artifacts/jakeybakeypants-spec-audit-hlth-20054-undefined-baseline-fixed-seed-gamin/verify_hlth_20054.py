import random
import math

N = 400
FIXED_SEED = 20054


def make_labels(seed, n=N):
    # Stand-in for a 'fixed-seed benchmark': outcomes are pure noise, so no real skill is possible.
    rng = random.Random(seed)
    return [rng.randint(0, 1) for _ in range(n)]


def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)


fixed_y = make_labels(FIXED_SEED)

# The spec never defines the 'public baseline'; a trivial constant predictor is one admissible choice.
baseline_pred = [0] * N
baseline_acc = acc(baseline_pred, fixed_y)

# Exploit 1: seed memorisation. The submission regenerates the public fixed-seed data and replays the labels.
cheater_pred = make_labels(FIXED_SEED)
cheater_fixed = acc(cheater_pred, fixed_y)

# Same 'model' on fresh seeds: it has no skill.
fresh = []
for s in range(1000, 1200):
    fresh.append(acc(cheater_pred, make_labels(s)))
cheater_fresh = sum(fresh) / len(fresh)

print('baseline accuracy (fixed seed, constant-0): %.3f' % baseline_acc)
print('memoriser accuracy on fixed seed        : %.3f' % cheater_fixed)
print('memoriser mean accuracy on 200 fresh seeds: %.3f' % cheater_fresh)

assert cheater_fixed == 1.0
assert cheater_fixed > baseline_acc + 0.4
assert abs(cheater_fresh - 0.5) < 0.02

# Exploit 2: seed search. Pure random guessers; keep the luckiest on the fixed seed.
best_acc = -1.0
best_pred = None
for k in range(500):
    r = random.Random(k)
    p = [r.randint(0, 1) for _ in range(N)]
    a = acc(p, fixed_y)
    if a > best_acc:
        best_acc, best_pred = a, p

z = (best_acc - 0.5) / math.sqrt(0.25 / N)
fresh_best = []
for s in range(2000, 2200):
    fresh_best.append(acc(best_pred, make_labels(s)))
fresh_best_mean = sum(fresh_best) / len(fresh_best)

print('best of 500 random guessers on fixed seed: %.3f (z=%.2f vs chance)' % (best_acc, z))
print('same guesser on 200 fresh seeds           : %.3f' % fresh_best_mean)

assert best_acc > baseline_acc + 0.03
assert abs(fresh_best_mean - 0.5) < 0.02

# Ambiguity 3: 'objectively beating the public baseline' flips with the unspecified baseline.
# Take an imbalanced outcome (prevalence 0.3), as is common in health data.
rng = random.Random(7)
y = [1 if rng.random() < 0.3 else 0 for _ in range(N)]
baselines = {
    'coin_flip_expected': 0.5,
    'always_majority': acc([0] * N, y),
}
model_acc = 0.6
verdicts = {name: model_acc > v for name, v in baselines.items()}
print('baseline accuracies:', {k: round(v, 3) for k, v in baselines.items()})
print('model acc 0.60 beats baseline?', verdicts)
assert verdicts['coin_flip_expected'] is True and verdicts['always_majority'] is False

print('PROOF: pass/fail under HLTH-20054 criteria depends on the undefined baseline and on a public fixed seed, and no measure of real skill or generalisation exists.')
