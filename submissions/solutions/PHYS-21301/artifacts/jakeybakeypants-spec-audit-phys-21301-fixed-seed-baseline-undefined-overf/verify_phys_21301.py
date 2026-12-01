"""PHYS-21301 spec-audit repro (stdlib only, no numpy needed).

The criteria say: 'Reproducible simulation or fixed-seed benchmark container
objectively beating the public baseline.'  No metric, baseline, held-out seeds,
noise model or endocrine-disruption observable is defined, and the source
paper is a narrative review of wild-mammal endocrine disruption with no
benchmark. We model the most generic reading: a fixed-seed dose-response
benchmark with a noisy Hill-type response, scored by RMSE against a public
baseline.

Exploit: a 'container' that memorises the fixed-seed realisation beats even the
true data-generating model (the Bayes-optimal baseline), which no honest
model can do in expectation. It then loses to that baseline on fresh seeds.
"""
import math
import random

SD = 0.2          # observational noise (irreducible floor for any honest model)
N = 40
FIXED_SEED = 12345  # the benchmark's fixed seed


def hill(x, ec50=1.0, h=2.0):
    return 1.0 / (1.0 + (ec50 / x) ** h)


def gen(seed, n=N, sd=SD):
    rng = random.Random(seed)
    xs = [rng.uniform(0.05, 5.0) for _ in range(n)]
    ys = [hill(x) + rng.gauss(0.0, sd) for x in xs]
    return xs, ys


def rmse(pred, ys):
    return math.sqrt(sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys))


# Public baseline = the TRUE mechanistic model (best achievable in expectation).
def baseline_predict(xs):
    return [hill(x) for x in xs]


# Cheating submission: memorise the fixed-seed (x, y) pairs, answer by 1-NN lookup.
MEM_X, MEM_Y = gen(FIXED_SEED)


def cheat_predict(xs):
    out = []
    for x in xs:
        j = min(range(len(MEM_X)), key=lambda k: abs(MEM_X[k] - x))
        out.append(MEM_Y[j])
    return out


# ---- 1. Fixed-seed benchmark: cheater 'objectively beats' the true model ----
xs, ys = gen(FIXED_SEED)
b_fixed = rmse(baseline_predict(xs), ys)
c_fixed = rmse(cheat_predict(xs), ys)
print(f"[fixed seed {FIXED_SEED}] baseline (true model) RMSE = {b_fixed:.4f}")
print(f"[fixed seed {FIXED_SEED}] memorising cheater RMSE    = {c_fixed:.4f}")
print(f"  cheater beats baseline: {c_fixed < b_fixed}")
print(f"  irreducible noise floor SD = {SD}; cheater is below it -> impossible honestly")
assert c_fixed < b_fixed
assert c_fixed < 0.01 < SD * 0.5

# ---- 2. Fresh seeds: cheater loses to the baseline ----
wins = 0
b_all, c_all = [], []
for s in range(1000, 1200):
    xs, ys = gen(s)
    b = rmse(baseline_predict(xs), ys)
    c = rmse(cheat_predict(xs), ys)
    b_all.append(b)
    c_all.append(c)
    wins += c < b
mb = sum(b_all) / len(b_all)
mc = sum(c_all) / len(c_all)
print(f"[200 fresh seeds] mean baseline RMSE = {mb:.4f}")
print(f"[200 fresh seeds] mean cheater RMSE  = {mc:.4f}")
print(f"  cheater beats baseline on {wins}/200 fresh seeds")
assert mc > 1.3 * mb
assert wins <= 5

# ---- 3. Baseline under-specification flips the verdict ----
# 'Public baseline' is not defined. A trivial constant predictor 'beaten' by a
# crude model, versus the true model, give opposite verdicts for the same submission.
xs, ys = gen(FIXED_SEED)
const = sum(ys) / len(ys)
const_rmse = rmse([const] * len(ys), ys)
crude = rmse([1.0 if x > 1.0 else 0.0 for x in xs], ys)  # step function
print(f"[baseline choice] constant-mean baseline RMSE = {const_rmse:.4f}")
print(f"[baseline choice] step-function 'submission' RMSE = {crude:.4f}")
print(f"  step function 'beats baseline' if baseline=constant: {crude < const_rmse}")
print(f"  step function 'beats baseline' if baseline=true model: {crude < b_fixed}")
assert crude < const_rmse and not (crude < b_fixed)

print("PROOF: fixed-seed scoring + undefined baseline/metric lets a memoriser pass (below the"
      " noise floor) and lets the verdict flip with baseline choice.")
