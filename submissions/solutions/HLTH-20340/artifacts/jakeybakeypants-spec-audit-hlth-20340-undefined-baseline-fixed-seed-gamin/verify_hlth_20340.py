import math
import random

# HLTH-20340 spec audit repro. Standard library only (random, math).
# The catalog criteria say: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' No simulator, dataset, metric, prevalence,
# operating point, baseline or held-out seed is specified. We build a generic
# simulated screening benchmark that satisfies this wording and show two exploits.

N = 5000
PREV = 0.03          # assumed SCD (HbSS) prevalence; the spec fixes no value
FIXED_SEED = 12345   # the fixed seed of the benchmark container


def make_data(seed, n=N, prev=PREV):
    ry = random.Random(seed)
    rx = random.Random(seed + 1)
    y = [1 if ry.random() < prev else 0 for _ in range(n)]
    x = [1.5 * yi + rx.gauss(0.0, 1.0) for yi in y]
    return x, y


def metrics(pred, y):
    tp = sum(1 for p, t in zip(pred, y) if p == 1 and t == 1)
    tn = sum(1 for p, t in zip(pred, y) if p == 0 and t == 0)
    fp = sum(1 for p, t in zip(pred, y) if p == 1 and t == 0)
    fn = sum(1 for p, t in zip(pred, y) if p == 0 and t == 1)
    acc = (tp + tn) / len(y)
    sens = tp / (tp + fn) if (tp + fn) else float('nan')
    spec = tn / (tn + fp) if (tn + fp) else float('nan')
    return acc, sens, spec


# Submissions
def honest(x, thr=0.75):
    return [1 if v > thr else 0 for v in x]


def always_negative(x):
    return [0] * len(x)


def seed_memorizer(x):
    # Ignores the features; regenerates the label stream of the known fixed seed.
    ry = random.Random(FIXED_SEED)
    return [1 if ry.random() < PREV else 0 for _ in range(len(x))]


print('=== Exploit 1: accuracy-style score vs. undefined baseline/metric ===')
x, y = make_data(FIXED_SEED)
b_acc, b_sens, b_spec = metrics(honest(x), y)
n_acc, n_sens, n_spec = metrics(always_negative(x), y)
print('honest screen  : acc=%.3f sens=%.3f spec=%.3f' % (b_acc, b_sens, b_spec))
print('always-negative: acc=%.3f sens=%.3f spec=%.3f' % (n_acc, n_sens, n_spec))
assert n_acc > b_acc + 0.15 and n_sens == 0.0
print('A classifier that diagnoses NO ONE (sensitivity 0) beats a real screen on accuracy;')
print('the spec never says which metric or which baseline counts as the public baseline.')

# Baseline ambiguity: same submission wins or loses depending on the unstated baseline.
baselines = {
    'always_negative_accuracy': n_acc,
    'coin_flip_accuracy': 0.5,
    'balanced_accuracy_of_always_negative': 0.5,
}
sub_acc = b_acc
sub_bal = (b_sens + b_spec) / 2
verdicts = {
    'vs always_negative accuracy': sub_acc > baselines['always_negative_accuracy'],
    'vs coin_flip accuracy': sub_acc > baselines['coin_flip_accuracy'],
    'vs balanced-acc 0.5': sub_bal > baselines['balanced_accuracy_of_always_negative'],
}
for k, v in verdicts.items():
    print('honest screen beats baseline %s: %s' % (k, v))
assert len(set(verdicts.values())) == 2
print('Verdict flips with the unstated baseline/metric -> not an objective criterion.')

print()
print('=== Exploit 2: fixed-seed overfitting (feature-blind seed memorizer) ===')
m_acc, m_sens, m_spec = metrics(seed_memorizer(x), y)
print('fixed seed %d: memorizer acc=%.3f sens=%.3f spec=%.3f (honest sens=%.3f spec=%.3f)'
      % (FIXED_SEED, m_acc, m_sens, m_spec, b_sens, b_spec))
assert m_acc == 1.0 and m_sens == 1.0 and m_spec == 1.0

sens_m, spec_m, sens_h, spec_h = [], [], [], []
for s in range(1, 21):
    xs, ys = make_data(s)
    _, a, b = metrics(seed_memorizer(xs), ys)
    sens_m.append(a)
    spec_m.append(b)
    _, a, b = metrics(honest(xs), ys)
    sens_h.append(a)
    spec_h.append(b)


def mean(v):
    return sum(v) / len(v)


print('fresh seeds 1..20: memorizer mean sens=%.3f spec=%.3f' % (mean(sens_m), mean(spec_m)))
print('fresh seeds 1..20: honest    mean sens=%.3f spec=%.3f' % (mean(sens_h), mean(spec_h)))
assert mean(sens_m) < 0.15 and mean(sens_h) > 0.6
print('Memorizer is perfect (1.000/1.000) on the fixed seed but detects almost no cases')
print('on any other seed. A fixed-seed container cannot tell skill from seed memorization,')
print('and nothing in the criteria requires held-out seeds or real patient data.')
print()
print('LOOPHOLE CONFIRMED: no defined simulator, metric, baseline or held-out evaluation;')
print('a perfect fixed-seed score is achievable with zero diagnostic capability.')
