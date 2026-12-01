import math
import random

# PHYS-20892 spec audit: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# Stdlib only (no numpy).
#
# Loopholes demonstrated:
#  (1) 'public baseline' is undefined, so a null model with zero nature-exposure/well-being content 'beats' a weak baseline.
#  (2) A fixed published seed lets a submission memorise the test split and score near-perfect, while being worse than
#      the trivial mean model on any fresh seed. compute_runs_on=contributor_local means the verifier cannot stop this.
#  (3) The benchmark data have NO nature->well-being effect, yet the 'beat the baseline' criterion is still satisfied,
#      so it never tests the unsolved-problems hypothesis.

N = 200
HALF = 100
FIXED_SEED = 12345  # the 'fixed-seed' of the benchmark container


def gen(seed):
    r = random.Random(seed)
    x = [r.gauss(0, 1) for _ in range(N)]            # nature exposure (standardised)
    y = [5.0 + r.gauss(0, 1) for _ in range(N)]      # well-being, true effect of x is exactly 0
    return x, y


def rmse(pred, y):
    return math.sqrt(sum((p - t) ** 2 for p, t in zip(pred, y)) / len(y))


def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = math.sqrt(sum((u - ma) ** 2 for u in a))
    sb = math.sqrt(sum((v - mb) ** 2 for v in b))
    return sum((u - ma) * (v - mb) for u, v in zip(a, b)) / (sa * sb)


def weak_baseline(train_y, n_test):
    # one legitimate reading of 'public baseline': an uncalibrated constant predictor
    return [0.0] * n_test


def null_model(train_y, n_test):
    # ignores exposure entirely: predicts train mean
    m = sum(train_y) / len(train_y)
    return [m] * n_test


def memoriser(seed_known):
    # reconstructs the published fixed-seed test split and returns it verbatim
    _, y_known = gen(seed_known)
    stored = y_known[HALF:]
    return lambda train_y, n_test: list(stored)


def score(model, seed):
    x, y = gen(seed)
    tr_y, te_y = y[:HALF], y[HALF:]
    return rmse(model(tr_y, len(te_y)), te_y)


x, y = gen(FIXED_SEED)
print(f"[data] corr(nature exposure, well-being) on fixed seed = {corr(x, y):+.3f} (true effect = 0)")

# (1) trivial null model beats weak baseline
b_weak = score(weak_baseline, FIXED_SEED)
b_null = score(null_model, FIXED_SEED)
print(f"[1] fixed seed RMSE: weak public baseline={b_weak:.3f}, content-free null model={b_null:.3f}")
print(f"    null model 'objectively beats baseline' by {100 * (1 - b_null / b_weak):.1f}% with zero hypothesis content")
assert b_null < 0.5 * b_weak

# (2) seed memorisation
mem = memoriser(FIXED_SEED)
s_mem_fixed = score(mem, FIXED_SEED)
print(f"[2] memoriser on fixed seed: RMSE={s_mem_fixed:.6f} (vs null {b_null:.3f}) -> huge 'win'")
assert s_mem_fixed < 1e-9

fresh = list(range(1000, 1200))
mem_f = sum(score(mem, s) for s in fresh) / len(fresh)
null_f = sum(score(null_model, s) for s in fresh) / len(fresh)
print(f"    on {len(fresh)} fresh seeds: memoriser mean RMSE={mem_f:.3f}, null mean RMSE={null_f:.3f}")
print(f"    memoriser is {100 * (mem_f / null_f - 1):.1f}% WORSE than null off-seed, i.e. the pass is pure seed overfitting")
assert mem_f > 1.3 * null_f

# (3) the benchmark cannot distinguish a world where the hypothesis is true from one where it is false
def gen_effect(seed, beta):
    r = random.Random(seed)
    xs = [r.gauss(0, 1) for _ in range(N)]
    ys = [5.0 + beta * xv + r.gauss(0, 1) for xv in xs]
    return xs, ys

for beta in (0.0, 0.5):
    xs, ys = gen_effect(FIXED_SEED, beta)
    e = rmse(null_model(ys[:HALF], HALF), ys[HALF:])
    w = rmse(weak_baseline(ys[:HALF], HALF), ys[HALF:])
    print(f"[3] true beta={beta}: null RMSE={e:.3f} vs weak baseline {w:.3f} -> criterion passes: {e < w}")
    assert e < w

print("RESULT: 'beat the public baseline' criterion is satisfied by a content-free model and by a seed-memoriser; it is independent of the hypothesis.")
