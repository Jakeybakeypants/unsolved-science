import math
import random

# Stdlib-only demonstration (no numpy needed).
# PHYS-20984 is an author response to evaluations of a meta-analysis of meat-reduction
# interventions. Its verification block says tier2_simulation / docker_benchmark:
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the
# public baseline.' No simulator, metric, baseline, seed policy or held-out data is defined.
# Below is a stand-in meta-analysis benchmark (publication-selected effect sizes).

K = 40


def make(seed, k=K):
    r = random.Random(seed)
    mu = r.uniform(-0.1, 0.3)
    tau = 0.15
    ys, ses = [], []
    while len(ys) < k:
        se = r.uniform(0.05, 0.35)
        th = r.gauss(mu, tau)
        y = r.gauss(th, se)
        if y / se > 1.64 or r.random() < 0.3:  # publication selection
            ys.append(y)
            ses.append(se)
    return ys, ses, mu


def dl(ys, ses):
    w = [1.0 / (s * s) for s in ses]
    sw = sum(w)
    fe = sum(wi * yi for wi, yi in zip(w, ys)) / sw
    q = sum(wi * (yi - fe) ** 2 for wi, yi in zip(w, ys))
    c = sw - sum(wi * wi for wi in w) / sw
    tau2 = max(0.0, (q - (len(ys) - 1)) / c)
    ws = [1.0 / (s * s + tau2) for s in ses]
    return sum(wi * yi for wi, yi in zip(ws, ys)) / sum(ws)


def rmse(errs):
    return math.sqrt(sum(e * e for e in errs) / len(errs))


# ---- Exploit 1: fixed-seed memorisation beats any baseline ----
FIXED_SEED = 20984
ys0, ses0, mu0 = make(FIXED_SEED)
MEMO = {tuple(round(v, 12) for v in ys0): mu0}


def memorizer(ys, ses):
    return MEMO.get(tuple(round(v, 12) for v in ys), -1.0)  # absurd fallback


base_fixed_err = abs(dl(ys0, ses0) - mu0)
memo_fixed_err = abs(memorizer(ys0, ses0) - mu0)
print('FIXED SEED %d: baseline(DL) abs err = %.4f | memorizer abs err = %.4f'
      % (FIXED_SEED, base_fixed_err, memo_fixed_err))
assert memo_fixed_err == 0.0 and memo_fixed_err < base_fixed_err

fresh = range(1, 401)
base_errs, memo_errs = [], []
for s in fresh:
    ys, ses, mu = make(s)
    base_errs.append(dl(ys, ses) - mu)
    memo_errs.append(memorizer(ys, ses) - mu)
print('FRESH SEEDS (400): baseline RMSE = %.4f | memorizer RMSE = %.4f'
      % (rmse(base_errs), rmse(memo_errs)))
assert rmse(memo_errs) > 5 * rmse(base_errs)
print('=> memorizer is a perfect fixed-seed "winner" but a useless estimator on fresh seeds.')

# ---- Exploit 2: seed cherry-picking lets a strictly worse method beat the baseline ----
# Candidate = baseline + independent noise (worse in expectation by construction).
wins, losses = [], []
cand_errs, base_errs2 = [], []
for s in fresh:
    ys, ses, mu = make(s)
    b = dl(ys, ses)
    cand = b + random.Random(s + 10 ** 6).gauss(0, 0.1)
    eb, ec = abs(b - mu), abs(cand - mu)
    base_errs2.append(b - mu)
    cand_errs.append(cand - mu)
    (wins if ec < eb else losses).append(s)
print('Noisy candidate: aggregate RMSE %.4f vs baseline %.4f (candidate is worse)'
      % (rmse(cand_errs), rmse(base_errs2)))
print('Seeds where worse candidate "objectively beats" baseline: %d / 400 (e.g. seeds %s)'
      % (len(wins), wins[:5]))
print('Seeds where it loses: %d / 400' % len(losses))
assert rmse(cand_errs) > rmse(base_errs2)
assert len(wins) > 0 and len(losses) > 0
print('=> with a single unspecified fixed seed, the pass/fail verdict is chosen by the submitter, not by merit.')

# ---- Exploit 3: the unspecified observable flips the verdict ----
# Same estimator, two plausible 'public baseline' metrics: signed bias vs RMSE.
bias_base = sum(base_errs2) / len(base_errs2)
bias_cand = sum(cand_errs) / len(cand_errs)
zero_errs = []
for s in fresh:
    ys, ses, mu = make(s)
    zero_errs.append(0.0 - mu)  # trivial 'no effect' predictor
print('Mean signed bias: DL baseline %.4f, noisy cand %.4f, zero-predictor %.4f'
      % (bias_base, bias_cand, sum(zero_errs) / len(zero_errs)))
print('RMSE: DL baseline %.4f, zero-predictor %.4f' % (rmse(base_errs2), rmse(zero_errs)))
print('PROOF COMPLETE: no baseline/metric/seed policy is specified, so "beating the public baseline" is gameable.')
