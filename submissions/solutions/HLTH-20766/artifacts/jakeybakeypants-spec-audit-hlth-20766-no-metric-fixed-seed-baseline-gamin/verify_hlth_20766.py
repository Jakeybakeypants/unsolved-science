import math
import random

# HLTH-20766 spec audit: stdlib-only repro (no numpy needed).
# The spec says: 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.' It defines no model, no outcome metric, no baseline
# value, no mandate-effect parameters, and no seed/replicate protocol.
# The source item is a news-style JAMA Health Forum piece on whether mandates should be
# widely used, which is a policy question and not a simulation target.


# ---------- Part A: unidentified mandate-effect parameter flips the verdict ----------
def attack_rate_det(uptake, eff=0.9, R0=2.5, gamma=0.2, i0=1e-4, dt=0.1, days=400):
    beta = R0 * gamma
    imm = uptake * eff
    s = 1.0 - imm - i0
    i = i0
    cum = i0
    for _ in range(int(days / dt)):
        new = beta * s * i * dt
        rec = gamma * i * dt
        s -= new
        i += new - rec
        cum += new
    return cum


def mandate_uptake(h, base=0.55, covered=0.30, comply=0.80):
    # covered group: mandate raises uptake; uncovered group: backlash h cuts voluntary uptake.
    cov = covered * (base + (1 - base) * comply)
    unc = (1 - covered) * base * (1 - h)
    return cov + unc


base_attack = attack_rate_det(0.55)
print('PART A: deterministic SIR, baseline voluntary uptake 0.55 -> attack rate %.4f' % base_attack)
verdicts = {}
for h in (0.0, 0.1, 0.2, 0.4, 0.6):
    u = mandate_uptake(h)
    a = attack_rate_det(u)
    verdicts[h] = a < base_attack
    print('  backlash h=%.1f  uptake=%.3f  attack=%.4f  beats_baseline=%s' % (h, u, a, a < base_attack))
assert verdicts[0.0] is True and verdicts[0.6] is False
print('  => the same mandate policy both beats and loses to the baseline depending on the')
print('     backlash parameter, which the spec never fixes or identifies.')


# ---------- Part B: fixed-seed benchmark gamed by a null policy ----------
def pois(rng, mean):
    if mean <= 0:
        return 0
    if mean < 30:
        L = math.exp(-mean)
        k = 0
        p = 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1
    return max(0, int(round(rng.gauss(mean, math.sqrt(mean)))))


def stoch_attack(seed, N=20000, uptake=0.55, eff=0.9, R0=2.5, gamma=0.2, i0=3, days=250):
    rng = random.Random(seed)
    imm = int(round(N * uptake * eff))
    s = N - imm - i0
    i = i0
    cum = i0
    beta = R0 * gamma
    for _ in range(days):
        if i == 0:
            break
        p = 1.0 - math.exp(-beta * i / N)
        new = min(s, pois(rng, s * p))
        rec = min(i, pois(rng, i * gamma))
        s -= new
        i += new - rec
        cum += new
    return cum / N


# 'Public baseline': one fixed-seed run (first seed with a major outbreak).
base_seed = next(sd for sd in range(1, 50) if stoch_attack(sd) > 0.2)
baseline = stoch_attack(base_seed)
print()
print('PART B: stochastic SIR, public baseline fixed seed=%d attack=%.4f' % (base_seed, baseline))

# Null candidate: IDENTICAL policy and parameters; only the seed is chosen by the contributor.
K = 300
cands = [stoch_attack(1000 + k) for k in range(K)]
best = min(cands)
wins = sum(1 for c in cands if c < baseline)
mean_c = sum(cands) / K
print('  null candidate (identical policy), best-of-%d seeds attack=%.4f' % (K, best))
print('  claimed improvement over baseline = %.1f%%' % (100 * (baseline - best) / baseline))
print('  fraction of random seeds that numerically beat baseline = %.2f' % (wins / K))
print('  true mean attack of candidate across seeds = %.4f (zero real effect)' % mean_c)
assert best < 0.1 * baseline
assert wins / K > 0.3
print()
print('RESULT: no-effect policy "objectively beats" the fixed-seed baseline by >90%% via seed')
print('selection, and the verdict on a mandate flips with an unspecified parameter.')
print('LOOPHOLE CONFIRMED')
