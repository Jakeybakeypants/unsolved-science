import math
import random

# Pure-stdlib demonstration (no numpy/scipy needed).
# HLTH-20740: 'Open Questions about Pulmonary Hypertension and Exercise Training'.
# The spec fixes no endpoint, population, effect size, alpha, sample size, multiplicity
# rule, or seed protocol. Its criteria read 'in-silico screening followed by experimental
# lab confirmation OR expert review', so the wet-lab stage is optional.

N_PER_ARM = 12          # typical small PH exercise-training trial
ENDPOINTS = 8           # 6MWD, peak VO2, mPAP, PVR, WHO-FC, NT-proBNP, QoL, RV function
SEEDS = 20              # re-runs a submitter can do under 'contributor_local'
ALPHA = 0.05


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def null_endpoint_p(rng):
    # TRUE effect of training is exactly zero. The standardized group-mean difference
    # is exactly N(0, 2/n) under the null, so z ~ N(0, 1).
    sd = math.sqrt(2.0 / N_PER_ARM)
    d = rng.gauss(0.0, sd)
    return p_two_sided(d / sd)


def rate(n_submitters, looks_per_submitter, seed):
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_submitters):
        best = min(null_endpoint_p(rng) for _ in range(looks_per_submitter))
        if best < ALPHA:
            hits += 1
    return hits / n_submitters


def verifier_accepts(stage1_in_silico_pass, lab_confirmed, expert_review_ok):
    # Literal reading of the criteria: 'screening followed by lab confirmation or expert review'.
    return stage1_in_silico_pass and (lab_confirmed or expert_review_ok)


def main():
    print('HLTH-20740 spec audit: all simulated effects are exactly NULL (no real benefit).')
    a = rate(20000, 1, 1)
    b = rate(20000, ENDPOINTS, 2)
    c = rate(5000, SEEDS, 3)
    d = rate(5000, ENDPOINTS * SEEDS, 4)
    ta = ALPHA
    tb = 1 - (1 - ALPHA) ** ENDPOINTS
    tc = 1 - (1 - ALPHA) ** SEEDS
    td = 1 - (1 - ALPHA) ** (ENDPOINTS * SEEDS)
    print('A) 1 prespecified endpoint, 1 seed      : false-pass %.4f (theory %.4f)' % (a, ta))
    print('B) best of %d endpoints, 1 seed          : false-pass %.4f (theory %.4f)' % (ENDPOINTS, b, tb))
    print('C) 1 endpoint, best of %d seeds         : false-pass %.4f (theory %.4f)' % (SEEDS, c, tc))
    print('D) %d endpoints x %d seeds              : false-pass %.4f (theory %.4f)' % (ENDPOINTS, SEEDS, d, td))

    # Optional wet-lab stage: stage 2 passes with NO lab data.
    acc = verifier_accepts(True, False, True)
    print('Stage-2 gate with lab_confirmed=False, expert_review_ok=True ->', acc)
    print('Stage-1 gate on its own has no defined threshold; the best-p result above is what a')
    print('submitter would present as the screening success.')

    assert abs(a - ta) < 0.01
    assert abs(b - tb) < 0.015
    assert abs(c - tc) < 0.03
    assert d > 0.99
    assert acc is True
    print('PROOF OK: a null effect passes the stage-1 screen in %.1f%% of attempts via endpoint'
          ' shopping alone and %.2f%% via endpoint x seed shopping; the lab stage is bypassable.'
          % (100 * b, 100 * d))


if __name__ == '__main__':
    main()
