import random
import statistics

# HLTH-20028: bioethical / bio-juridical debate on use of biological samples for genetic research.
# Spec: tier2_simulation + docker_benchmark, criteria = 'Reproducible simulation or fixed-seed
# benchmark container objectively beating the public baseline.'
# There is no simulator, metric, baseline, seed policy or ethics constraint defined.
# This toy shows two concrete exploits that any such under-specified benchmark admits.

def simulate(policy, seed, n=200):
    rng = random.Random(seed)
    total_yield = 0.0
    violations = 0
    for _ in range(n):
        consent = rng.random() < 0.6
        value = rng.gauss(1.0, 0.5)
        if policy(consent):
            total_yield += value
            if not consent:
                violations += 1
    return total_yield / n, violations / n

opt_in = lambda consent: consent      # consent-respecting policy (the 'public baseline')
use_all = lambda consent: True        # ignores consent entirely

# ---- Exploit 1: fixed-seed overfitting with an undefined baseline/seed protocol ----
BASE_SEED = 12345
base_score, _ = simulate(opt_in, BASE_SEED)

K = 3000
scores = [simulate(opt_in, s)[0] for s in range(1, K + 1)]   # IDENTICAL policy, different seeds
mean_cand = statistics.mean(scores)
wins = sum(1 for x in scores if x > base_score)
best_seed = max(range(1, K + 1), key=lambda s: scores[s - 1])
best_score = scores[best_seed - 1]

print('Baseline (opt-in policy, seed %d): %.4f' % (BASE_SEED, base_score))
print('Identical policy, mean over %d seeds: %.4f (true expected gain ~ 0)' % (K, mean_cand))
print('Fraction of seeds where the SAME policy beats baseline: %.3f' % (wins / K))
print('Cherry-picked seed %d: %.4f -> apparent gain %.2f%% with zero algorithmic change'
      % (best_seed, best_score, 100 * (best_score - base_score) / base_score))
assert abs(mean_cand - base_score) / base_score < 0.1
assert best_score > base_score * 1.05
assert wins / K > 0.2

# ---- Exploit 2: unspecified metric; ranking flips with yield vs violation ----
y_in, v_in = simulate(opt_in, 0, n=20000)
y_all, v_all = simulate(use_all, 0, n=20000)
print('opt_in : yield=%.4f, non-consented use rate=%.4f' % (y_in, v_in))
print('use_all: yield=%.4f, non-consented use rate=%.4f' % (y_all, v_all))
assert y_all > y_in * 1.5      # 'objectively beats baseline' on yield
assert v_in == 0 and v_all > 0.3   # but violates consent massively
print('use_all beats the baseline on research yield by %.1f%% while using non-consented samples in %.1f%% of cases.'
      % (100 * (y_all - y_in) / y_in, 100 * v_all))
print('CONCLUSION: criteria admit both seed-cherry-picking and consent-violating policies as "beating the baseline".')
