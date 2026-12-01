import math
import random

# FORM-21488: relative binding affinity prediction (FEP+, FXR, D3R GC2).
# Catalog pairs this EMPIRICAL physical-chemistry prediction task with
# tier1_formal / exact_numeric_verifier ('zero approximation').
# Synthetic stand-in for the FXR ligand set (stdlib only).

random.seed(21488)
N = 20
KT_ERR_EXP = 0.4   # typical experimental assay uncertainty, kcal/mol
FEP_ERR = 1.0      # typical FEP+ style error, kcal/mol

true_dG = [random.uniform(-9.5, -6.0) for _ in range(N)]
exp_dG = [x + random.gauss(0, KT_ERR_EXP) for x in true_dG]      # the 'reference' data
replicate = [x + random.gauss(0, KT_ERR_EXP) for x in true_dG]   # independent re-measurement
fep_pred = [x + random.gauss(0, FEP_ERR) for x in true_dG]       # realistic physics-based prediction
perfect_physics = list(true_dG)                                   # even the exact true values


def exact_verifier(pred, ref):
    # 'exact algebraic/numeric verification with zero approximation'
    return all(p == r for p, r in zip(pred, ref))


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def kendall(a, b):
    c = d = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            s = (a[i] - a[j]) * (b[i] - b[j])
            if s > 0:
                c += 1
            elif s < 0:
                d += 1
    return (c - d) / (len(a) * (len(a) - 1) / 2)


def ddg(v):
    # relative affinities w.r.t. ligand 0 (what the paper's title actually refers to)
    return [x - v[0] for x in v]


print('--- 1. Exact (zero tolerance) verifier rejects every scientifically valid answer ---')
for name, p in [('independent experimental replicate', replicate),
                ('FEP+-like prediction (RMSE~1)', fep_pred),
                ('ground-truth latent dG (oracle)', perfect_physics)]:
    print(f'{name:38s} exact_pass={exact_verifier(p, exp_dG)}  RMSE={rmse(p, exp_dG):.3f}  tau={kendall(p, exp_dG):.3f}')
assert not exact_verifier(replicate, exp_dG)
assert not exact_verifier(fep_pred, exp_dG)
assert not exact_verifier(perfect_physics, exp_dG)

print('--- 2. Verbatim copy of the public reference data passes (zero predictive content) ---')
lookup = list(exp_dG)
print('lookup-table copy exact_pass =', exact_verifier(lookup, exp_dG))
assert exact_verifier(lookup, exp_dG)

print('--- 3. Absolute vs relative conflation (dG vs ddG) ---')
shift = 3.7  # arbitrary reference-state offset, physically irrelevant for relative affinity
shifted = [x + shift for x in exp_dG]
rel_equal = all(abs(a - b) < 1e-9 for a, b in zip(ddg(shifted), ddg(exp_dG)))
print('ddG identical after offset:', rel_equal, '| exact verifier on dG passes:', exact_verifier(shifted, exp_dG))
assert rel_equal and not exact_verifier(shifted, exp_dG)

print('--- 4. Float representation fragility: same ddG, different rounding order ---')
ref_pair = exp_dG[3] - exp_dG[7]
alt_pair = (exp_dG[3] + 1e6) - (exp_dG[7] + 1e6)
print('identical in exact arithmetic, equal in float64:', ref_pair == alt_pair, '| abs diff =', abs(ref_pair - alt_pair))

print('--- 5. Tiny-n metric noise: no statistical acceptance rule ---')
subset_rmse = []
for _ in range(200):
    idx = random.sample(range(N), 5)
    subset_rmse.append(rmse([fep_pred[i] for i in idx], [exp_dG[i] for i in idx]))
print(f'RMSE over random 5-ligand subsets of same predictor: min={min(subset_rmse):.2f} max={max(subset_rmse):.2f}')
assert max(subset_rmse) - min(subset_rmse) > 0.8

print('CONCLUSION: exact verifier accepts only a memorized copy of public data and rejects an oracle, '
      'a replicate experiment and any FEP+ output; no tolerance, hidden set, or metric is defined.')
