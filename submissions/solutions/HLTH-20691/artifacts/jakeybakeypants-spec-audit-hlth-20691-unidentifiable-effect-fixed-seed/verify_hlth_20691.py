import random
import math
from fractions import Fraction as F

# HLTH-20691: 'Do concerns about long-term safety impact weight-loss medication
# initiation by adolescents/young adults?'  verification: tier2_simulation /
# docker_benchmark / 'fixed-seed benchmark container objectively beating the public baseline'.
# Pure-stdlib reproduction (no numpy needed).

# ---------------- Part 1: exact non-identifiability ----------------
# C = safety concern (binary), I = initiation (binary).
# Model B: C causes lower initiation, no confounding.
P_C1 = F(4, 10)
B_I_given_C = {1: F(1, 10), 0: F(3, 10)}

def joint_B():
    j = {}
    for c in (0, 1):
        pc = P_C1 if c == 1 else 1 - P_C1
        for i in (0, 1):
            pi = B_I_given_C[c] if i == 1 else 1 - B_I_given_C[c]
            j[(c, i)] = pc * pi
    return j

# Model A: ZERO causal effect of C on I; a hidden confounder U (e.g. health literacy,
# parental attitudes, access) drives both.
A_PU = {1: F(1, 2), 0: F(1, 2)}
A_C = {1: F(7, 10), 0: F(1, 10)}
A_I = {1: F(6, 100), 0: F(38, 100)}

def joint_A():
    j = {(c, i): F(0) for c in (0, 1) for i in (0, 1)}
    for u in (0, 1):
        for c in (0, 1):
            pc = A_C[u] if c == 1 else 1 - A_C[u]
            for i in (0, 1):
                pi = A_I[u] if i == 1 else 1 - A_I[u]
                j[(c, i)] += A_PU[u] * pc * pi
    return j

JA, JB = joint_A(), joint_B()
print('Exact observational joint P(C,I):')
for k in sorted(JA):
    print('  ', k, 'A =', float(JA[k]), ' B =', float(JB[k]))
assert JA == JB, 'joints must be identical'

# interventional effect do(C=1) vs do(C=0)
ate_B = B_I_given_C[1] - B_I_given_C[0]
p_i_A = sum(A_PU[u] * A_I[u] for u in (0, 1))  # I independent of C in A
ate_A = p_i_A - p_i_A
print('Causal effect of concern on initiation: model A =', float(ate_A),
      ' model B =', float(ate_B))
assert ate_A == 0 and ate_B == F(-1, 5)
print('=> two models with identical data distribution but causal effect 0 vs -0.20.')
print('   Any simulation/benchmark scoring only observational fit cannot identify the answer.')

# ---------------- Part 2: empirical samples cannot separate them ----------------
def sample_A(rng, n):
    out = []
    for _ in range(n):
        u = 1 if rng.random() < 0.5 else 0
        c = 1 if rng.random() < float(A_C[u]) else 0
        i = 1 if rng.random() < float(A_I[u]) else 0
        out.append((c, i))
    return out

def sample_B(rng, n):
    out = []
    for _ in range(n):
        c = 1 if rng.random() < 0.4 else 0
        i = 1 if rng.random() < float(B_I_given_C[c]) else 0
        out.append((c, i))
    return out

def naive_rd(data):
    a = [i for c, i in data if c == 1]
    b = [i for c, i in data if c == 0]
    return sum(a) / len(a) - sum(b) / len(b)

N = 40000
dA = sample_A(random.Random(1), N)
dB = sample_B(random.Random(2), N)
print('Naive risk difference from simulated cohorts: A = %.4f  B = %.4f' % (naive_rd(dA), naive_rd(dB)))
assert abs(naive_rd(dA) - naive_rd(dB)) < 0.02

# ---------------- Part 3: fixed-seed benchmark overfitting ----------------
# A 'fixed-seed benchmark beating the public baseline' with an unspecified generator.
# We model it as: seed 20691, n=2000 cohort, task = predict initiation I; baseline =
# majority-class predictor.  A memorizer that only stores the seed's labels 'beats' it.
SEED = 20691
n = 2000

def bench_cohort(seed):
    return sample_B(random.Random(seed), n)

def accuracy(preds, data):
    return sum(1 for p, (c, i) in zip(preds, data) if p == i) / len(data)

ref = bench_cohort(SEED)
majority = 1 if sum(i for _, i in ref) * 2 > n else 0
baseline_preds = [majority] * n
memorized_table = [i for _, i in ref]   # hard-coded labels from the public fixed seed

acc_base = accuracy(baseline_preds, ref)
acc_mem = accuracy(memorized_table, ref)
print('Fixed seed %d: baseline acc = %.4f, memorizer acc = %.4f' % (SEED, acc_base, acc_mem))
assert acc_mem == 1.0 and acc_mem > acc_base

fresh_base, fresh_mem = [], []
for s in range(100, 120):
    d = bench_cohort(s)
    fresh_base.append(accuracy([majority] * n, d))
    fresh_mem.append(accuracy(memorized_table, d))
mb = sum(fresh_base) / len(fresh_base)
mm = sum(fresh_mem) / len(fresh_mem)
print('Fresh seeds (mean of 20): baseline acc = %.4f, memorizer acc = %.4f' % (mb, mm))
assert mm < mb

print('\nRESULT: criteria give no metric, no baseline, no data-generating process and no')
print('identifying assumptions; a fixed-seed memorizer passes, and observationally')
print('equivalent models with causal effect 0 vs -0.2 cannot be distinguished.')
