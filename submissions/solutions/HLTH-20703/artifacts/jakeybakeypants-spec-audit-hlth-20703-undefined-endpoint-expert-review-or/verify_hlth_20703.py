import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20703: verification.criteria = 'in-silico/analytical screening followed by
# experimental lab confirmation OR expert review'. The statement names no endpoint,
# effect size, population, sample size, alpha or direction, and the title bundles
# several distinct observables (airway volume, nasal resistance/breathing mode,
# VO2peak, relative VO2, ventilatory threshold, peak power, ...).

ALPHA = 0.05


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def simulate(seed, reps, n_endpoints, n_per_arm, rho):
    """Pure-null trial: RME vs control, true effect = 0 on every endpoint.
    Endpoint z-scores share a common factor with correlation rho.
    Returns (fixed-endpoint FPR, best-of-K endpoint FPR)."""
    rng = random.Random(seed)
    se = math.sqrt(2.0 / n_per_arm)  # known unit variance, exact null z-test
    fixed_hits = 0
    best_hits = 0
    for _ in range(reps):
        common = rng.gauss(0.0, 1.0)
        pvals = []
        for _j in range(n_endpoints):
            e = rng.gauss(0.0, 1.0)
            z_true = math.sqrt(rho) * common + math.sqrt(1.0 - rho) * e
            diff = z_true * se  # observed mean difference under the null
            pvals.append(p_two_sided(diff / se))
        if pvals[0] < ALPHA:
            fixed_hits += 1
        if min(pvals) < ALPHA:
            best_hits += 1
    return fixed_hits / reps, best_hits / reps


def literal_criteria_pass(sub):
    """Literal reading of the catalog criteria: stage 1 AND (lab OR expert review).
    Nothing checks endpoint, effect size, direction, power, or data."""
    stage1 = bool(sub.get('in_silico_screen'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2


def main():
    reps = 20000
    n = 30
    K = 10  # plausible endpoints implied by the title

    print('=== Part 1: endpoint-forking on a TRUE-NULL trial (n=%d/arm, alpha=%.2f) ===' % (n, ALPHA))
    fixed, best = simulate(seed=1, reps=reps, n_endpoints=K, n_per_arm=n, rho=0.0)
    analytic = 1.0 - (1.0 - ALPHA) ** K
    print('independent endpoints K=%d: pre-specified FPR=%.4f, best-endpoint FPR=%.4f, analytic=%.4f'
          % (K, fixed, best, analytic))
    assert abs(fixed - ALPHA) < 0.01
    assert abs(best - analytic) < 0.015
    assert best > 0.35

    fixed_c, best_c = simulate(seed=2, reps=reps, n_endpoints=K, n_per_arm=n, rho=0.5)
    print('correlated endpoints (rho=0.5): pre-specified FPR=%.4f, best-endpoint FPR=%.4f'
          % (fixed_c, best_c))
    assert best_c > 2 * ALPHA

    # Robustness across seeds (not a single fixed-seed artifact)
    rates = [simulate(seed=s, reps=4000, n_endpoints=K, n_per_arm=n, rho=0.0)[1] for s in range(10, 15)]
    print('best-endpoint FPR across 5 seeds:', ['%.3f' % r for r in rates])
    assert min(rates) > 0.33

    bonf = simulate(seed=3, reps=reps, n_endpoints=K, n_per_arm=n, rho=0.0)
    print('Without a declared primary endpoint, a %.0f%% nominal false-positive claim is made %.0f%% of the time'
          % (ALPHA * 100, bonf[1] * 100))

    print()
    print('=== Part 2: literal criteria accept contradictory, data-free submissions ===')
    claim_a = {'claim': 'RME raises VO2peak', 'in_silico_screen': True,
               'lab_confirmation': False, 'expert_review': True}
    claim_b = {'claim': 'RME has no effect on aerobic development', 'in_silico_screen': True,
               'lab_confirmation': False, 'expert_review': True}
    claim_c = {'claim': 'RME lowers VO2peak', 'in_silico_screen': True,
               'lab_confirmation': False, 'expert_review': True}
    results = [literal_criteria_pass(c) for c in (claim_a, claim_b, claim_c)]
    for c, r in zip((claim_a, claim_b, claim_c), results):
        print('%-45s -> passes criteria: %s (no lab data)' % (c['claim'], r))
    assert all(results)
    print('Mutually exclusive claims all pass; the lab stage is optional because of the OR.')

    print()
    print('RESULT: criteria are not discriminating. Endpoint choice alone inflates the false-positive rate from 5%% to ~%.0f%%.' % (best * 100))


main()
