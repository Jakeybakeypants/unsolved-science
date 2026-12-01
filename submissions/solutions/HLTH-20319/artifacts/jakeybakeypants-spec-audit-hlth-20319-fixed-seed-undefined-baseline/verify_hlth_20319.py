import random
import statistics

# HLTH-20319: tier2_simulation / docker_benchmark, criteria = 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline.'
# The source is a clinical case-series style paper on two-stage revision of infected
# total elbow arthroplasty. The spec defines no simulator, dataset, metric, baseline,
# seed policy, sample size or margin. This script shows two consequences.

N = 20          # small case-series-sized cohort
P = 0.80        # identical eradication probability in both arms (true effect = 0)
THR = 0.20      # 'objectively beating' margin that anyone could pick


def diff(seed, n=N, p_new=P, p_base=P):
    r = random.Random(seed)
    a = sum(r.random() < p_new for _ in range(n))
    b = sum(r.random() < p_base for _ in range(n))
    return (a - b) / n


# Part A: fixed-seed overfitting. The 'new method' is IDENTICAL to the baseline.
dev = [diff(s) for s in range(5000)]
wins = [s for s, d in enumerate(dev) if d >= THR]
assert wins, 'no winning seed found'
first = wins[0]
print('Part A: null effect (new == baseline), n=%d, margin >= %.2f' % (N, THR))
print('  seeds in 0..4999 where null method beats baseline: %d (%.1f%%)' % (len(wins), 100.0 * len(wins) / 5000))
print('  first winning seed = %d, diff = %.2f  -> fixed-seed container reports a win' % (first, dev[first]))

held = [diff(s) for s in range(100000, 120000)]
held_mean = statistics.fmean(held)
held_win = sum(d >= THR for d in held) / len(held)
print('  held-out seeds: mean diff = %+.4f, win rate = %.1f%%' % (held_mean, 100.0 * held_win))
assert abs(held_mean) < 0.01          # no real effect
assert held_win < 0.15                # win is a seed artifact
assert dev[first] >= THR

# Part B: undefined 'public baseline'. Same candidate result, same seed.
n = 200
r = random.Random(1)
cand_rate = sum(r.random() < 0.80 for _ in range(n)) / n
baselines = {
    'baseline_def_1 (e.g. one-stage/debridement-style, 0.70)': 0.70,
    'baseline_def_2 (e.g. best published two-stage series, 0.90)': 0.90,
}
print('Part B: candidate observed eradication rate = %.3f (n=%d, seed=1)' % (cand_rate, n))
verdicts = {}
for name, b in baselines.items():
    verdicts[name] = cand_rate > b
    print('  vs %s -> beats baseline: %s' % (name, verdicts[name]))
assert len(set(verdicts.values())) == 2   # verdict flips with baseline choice

print('PROOF: with no defined simulator/baseline/seed policy, a null method passes via seed search, and the verdict flips with the baseline definition.')
