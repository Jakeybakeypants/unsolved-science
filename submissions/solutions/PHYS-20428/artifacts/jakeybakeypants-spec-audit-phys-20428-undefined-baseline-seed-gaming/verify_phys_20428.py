import math
import random

# PHYS-20428 spec-audit repro (stdlib only).
# Criteria under audit: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' No baseline, observable, metric, seed
# policy or held-out data is defined, and verifier_repo is still 'pending'.
# Toy stand-in: a microplastic dose-response benchmark with an immune endpoint and
# a reproductive endpoint.

N = 40
DOSES = [i / (N - 1) for i in range(N)]

def truth_imm(d):
    return 1.0 - 0.6 * d

def truth_rep(d):
    return 1.0 - 0.05 * d

def bench(seed):
    rng = random.Random(seed)
    yi = [truth_imm(d) + rng.gauss(0, 0.15) for d in DOSES]
    yr = [truth_rep(d) + rng.gauss(0, 0.05) for d in DOSES]
    return yi, yr

def rmse(pred, y):
    return math.sqrt(sum((p - t) ** 2 for p, t in zip(pred, y)) / len(y))

def linfit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    return [a + b * x for x in xs]

# Candidate that contains no science: it memorizes the fixed-seed benchmark output.
FIXED_SEED = 12345
MEMORIZED_IMM, MEMORIZED_REP = bench(FIXED_SEED)

def memorizer_imm(_data):
    return list(MEMORIZED_IMM)

baselines = {
    'zero_effect_baseline': lambda y: [1.0] * N,
    'linear_refit_baseline': lambda y: linfit(DOSES, y),
    'true_curve_baseline': lambda y: [truth_imm(d) for d in DOSES],
}

print('=== Part 1: fixed-seed overfitting (memorizer, zero science) ===')
yi, _ = bench(FIXED_SEED)
cand_fixed = rmse(memorizer_imm(yi), yi)
fixed_wins = 0
for name, f in baselines.items():
    b = rmse(f(yi), yi)
    win = cand_fixed < b
    fixed_wins += win
    print(f'fixed seed {FIXED_SEED}: memorizer RMSE={cand_fixed:.4f} vs {name} RMSE={b:.4f} -> beats baseline: {win}')
assert fixed_wins == len(baselines), 'memorizer should beat every baseline on the fixed seed'

print('\n--- same candidate on 300 fresh seeds ---')
fresh = range(1000, 1300)
wins = {k: 0 for k in baselines}
cand_sum = 0.0
base_sum = {k: 0.0 for k in baselines}
for s in fresh:
    y, _ = bench(s)
    c = rmse(memorizer_imm(y), y)
    cand_sum += c
    for k, f in baselines.items():
        b = rmse(f(y), y)
        base_sum[k] += b
        wins[k] += c < b
for k in baselines:
    print(f'{k}: mean baseline RMSE={base_sum[k]/300:.4f}, memorizer mean RMSE={cand_sum/300:.4f}, memorizer win-rate={wins[k]/300:.2%}')
assert wins['linear_refit_baseline'] / 300 < 0.05
assert wins['true_curve_baseline'] / 300 < 0.05
print('=> Memorizer wins 100% on the fixed seed against every baseline, but loses to sensible baselines on fresh seeds.')
print('=> Whether it beats the zero-effect baseline depends on which baseline is chosen: the spec leaves this undefined.')

print('\n=== Part 2: endpoint cherry-picking (immune vs reproductive) ===')
cand_imm_wins = 0
cand_rep_wins = 0
imm_c = imm_b = rep_c = rep_b = 0.0
for s in fresh:
    yi2, yr2 = bench(s)
    ci = rmse([truth_imm(d) for d in DOSES], yi2)
    bi = rmse([1.0] * N, yi2)
    cr = rmse([0.5] * N, yr2)
    br = rmse([1.0] * N, yr2)
    imm_c += ci
    imm_b += bi
    rep_c += cr
    rep_b += br
    cand_imm_wins += ci < bi
    cand_rep_wins += cr < br
print(f'immune endpoint: candidate RMSE={imm_c/300:.3f} vs baseline {imm_b/300:.3f}, win-rate={cand_imm_wins/300:.2%}')
print(f'reproductive endpoint: candidate RMSE={rep_c/300:.3f} vs baseline {rep_b/300:.3f}, win-rate={cand_rep_wins/300:.2%}')
assert cand_imm_wins / 300 > 0.95 and cand_rep_wins / 300 < 0.05
print('=> The same candidate decisively beats and decisively loses to the same baseline, depending on which endpoint is reported.')
print('=> The criteria never fix the observable, so a submitter can report only the favourable one.')
print('\nPROOF COMPLETE: criteria are gameable via fixed seed, undefined baseline, and undefined endpoint.')
