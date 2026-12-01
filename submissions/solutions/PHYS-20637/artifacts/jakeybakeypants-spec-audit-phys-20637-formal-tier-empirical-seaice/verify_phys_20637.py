import random
from fractions import Fraction

# PHYS-20637: tier1_formal + exact_numeric_verifier (zero approximation) is paired with
# an empirical, chaotic forecasting problem (S2S Arctic sea-ice prediction).
# Exact rational arithmetic only certifies the arithmetic of a score on a chosen
# dataset; it says nothing about forecast skill. The criteria fix no observable,
# lead time, dataset, split or baseline, so a lookup-table memorizer gets an
# exactly perfect score.

def gen(seed, n=200):
    r = random.Random(seed)
    x = 0.0
    out = []
    for _ in range(n):
        x = 0.6 * x + r.gauss(0, 1) * 100.0
        out.append(int(round(x)))  # integer anomalies (1e3 km^2)
    return out

def mse(pred, obs):
    return Fraction(sum((p - o) ** 2 for p, o in zip(pred, obs)), len(obs))

def skill(pred, obs, base):
    return 1 - mse(pred, obs) / mse(base, obs)

# 'Verification dataset' chosen by the submitter (nothing in the spec fixes it)
verif = gen(1)
obs = verif[1:]
persist = verif[:-1]

# Memorizer: stores the verification targets by time index; no physics at all
table = {t: verif[t + 1] for t in range(len(verif) - 1)}
mem_pred = [table[t] for t in range(len(obs))]

s_in = skill(mem_pred, obs, persist)
print('In-sample exact skill of memorizer vs persistence:', s_in, '=', float(s_in))
assert s_in == 1  # exact, zero-approximation 'perfect' skill

# Same predictor on an independent realization from the same process
fresh = gen(2)
obs2 = fresh[1:]
persist2 = fresh[:-1]
mem_pred2 = [table[t] for t in range(len(obs2))]
s_out = skill(mem_pred2, obs2, persist2)
print('Out-of-sample skill of the same predictor:', float(s_out))
assert s_out < 0

# Metric ambiguity: same forecasts, different observable/aggregation gives different
# exact verdicts, and the spec does not pick one.
mae_m = Fraction(sum(abs(p - o) for p, o in zip(mem_pred2, obs2)), len(obs2))
mae_p = Fraction(sum(abs(p - o) for p, o in zip(persist2, obs2)), len(obs2))
print('Exact MAE memorizer vs persistence (fresh):', float(mae_m), float(mae_p))
print('PROOF: exact arithmetic certifies a perfect score (1) for a predictor with negative real skill ('
      + str(round(float(s_out), 3)) + '); the formal/exact tier cannot verify S2S forecast skill.')
