import random
import statistics

# SOC-20653 criteria: 'Reproducible simulation or fixed-seed benchmark
# container objectively beating the public baseline.'
# The statement names no model, no metric, no baseline, no seed and no
# threshold. We show that, under this criteria, a submitter can pick the
# seed and the 'baseline' freely, so 'beating the baseline' is always
# achievable by a null (zero-information) simulator.

def make_baseline(seed, n=200):
    # arbitrary 'public baseline': mean-protest-participation predictor
    r = random.Random(seed)
    return [r.random() for _ in range(n)]

def null_model_score(seed, n=200):
    # a null 'social movement model' with no economic content:
    # random participation draws, scored by MSE vs. a fixed target
    r = random.Random(seed)
    target = [0.5] * n
    pred = [r.random() for _ in range(n)]
    return statistics.fmean((p - t) ** 2 for p, t in zip(pred, target))

def baseline_score(seed, n=200):
    target = [0.5] * n
    pred = make_baseline(seed + 1, n)
    return statistics.fmean((p - t) ** 2 for p, t in zip(pred, target))

# Honest evaluation: across many seeds the null model ties the baseline.
seeds = range(2000)
wins = sum(null_model_score(s) < baseline_score(s) for s in seeds)
print(f'honest: null model beats baseline in {wins}/{len(seeds)} seeds ({wins/len(seeds):.1%})')

# Gaming: with a free fixed seed, search for one where the null wins.
best = max(seeds, key=lambda s: baseline_score(s) - null_model_score(s))
b, m = baseline_score(best), null_model_score(best)
print(f'cherry-picked seed={best}: baseline MSE={b:.5f}, null MSE={m:.5f}, improvement={(b-m)/b:.1%}')
assert m < b

# Metric choice is also free: pick the metric that favours the null model.
def mae_gap(seed, n=200):
    r = random.Random(seed); p = [r.random() for _ in range(n)]
    r2 = random.Random(seed + 1); q = [r2.random() for _ in range(n)]
    return statistics.fmean(abs(x - .5) for x in q) - statistics.fmean(abs(x - .5) for x in p)
print('seeds where MAE also favours null:', sum(mae_gap(s) > 0 for s in seeds), 'of', len(seeds))
print('PROOF: a zero-content null simulator "objectively beats the baseline" by seed/metric selection; criteria are unfalsifiable as written.')
