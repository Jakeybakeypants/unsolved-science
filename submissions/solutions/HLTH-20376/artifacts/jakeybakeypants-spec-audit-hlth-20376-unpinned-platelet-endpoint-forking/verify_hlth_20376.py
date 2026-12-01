import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20376 asks about desaggregant (antiplatelet) therapy in ischemic heart disease, but its
# verification block (tier3_hybrid_lab / protocol_peer_review / pending verifier repo) pins NO
# endpoint: no assay (VASP-PRI, VerifyNow PRU, LTA, Multiplate), no HPR cutoff, no population,
# no primary-endpoint definition, no alpha, no multiplicity rule.
# We simulate a therapy with ZERO true effect and show that a submitter free to choose the
# endpoint after seeing the data reports a 'significant' effect far more often than 5%.

SEED = 20376
N_PER_ARM = 60
N_ASSAYS = 4          # e.g. VASP, PRU, LTA, Multiplate (correlated readouts of the same biology)
RHO = 0.5             # inter-assay correlation
CUTOFFS = (0.0, 0.5)  # two arbitrary high-on-treatment-reactivity dichotomizations
N_SIMS = 1500
ALPHA = 0.05


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def mean_var(x):
    n = len(x)
    m = sum(x) / n
    v = sum((t - m) ** 2 for t in x) / (n - 1)
    return m, v


def cont_p(a, b):
    ma, va = mean_var(a)
    mb, vb = mean_var(b)
    se = math.sqrt(va / len(a) + vb / len(b))
    return p_two_sided((ma - mb) / se)


def prop_p(a, b, cut):
    n = len(a)
    x1 = sum(1 for t in a if t > cut)
    x2 = sum(1 for t in b if t > cut)
    p = (x1 + x2) / (2.0 * n)
    if p <= 0.0 or p >= 1.0:
        return 1.0
    se = math.sqrt(p * (1 - p) * 2.0 / n)
    return p_two_sided(((x1 - x2) / n) / se)


def make_arm(rng):
    arm = [[] for _ in range(N_ASSAYS)]
    a = math.sqrt(RHO)
    c = math.sqrt(1 - RHO)
    for _ in range(N_PER_ARM):
        latent = rng.gauss(0, 1)
        for k in range(N_ASSAYS):
            arm[k].append(a * latent + c * rng.gauss(0, 1))
    return arm


def main():
    rng = random.Random(SEED)
    prespecified_hits = 0
    forked_hits = 0
    n_endpoints = N_ASSAYS * (1 + len(CUTOFFS))
    for _ in range(N_SIMS):
        treat = make_arm(rng)
        ctrl = make_arm(rng)   # null: identical distribution, no drug effect
        pvals = []
        for k in range(N_ASSAYS):
            pvals.append(cont_p(treat[k], ctrl[k]))
            for cut in CUTOFFS:
                pvals.append(prop_p(treat[k], ctrl[k], cut))
        if pvals[0] < ALPHA:
            prespecified_hits += 1
        if min(pvals) < ALPHA:
            forked_hits += 1
    fpr_pre = prespecified_hits / N_SIMS
    fpr_fork = forked_hits / N_SIMS
    print('Null therapy (true effect = 0), %d simulated trials, %d pts/arm' % (N_SIMS, N_PER_ARM))
    print('Candidate endpoints a submitter may pick post hoc: %d' % n_endpoints)
    print('False-positive rate, single pre-specified endpoint : %.3f' % fpr_pre)
    print('False-positive rate, best-of-%d endpoint selection  : %.3f' % (n_endpoints, fpr_fork))
    print('Inflation factor: %.1fx nominal alpha=%.2f' % (fpr_fork / ALPHA, ALPHA))
    assert 0.02 <= fpr_pre <= 0.09, 'pre-specified endpoint should be near nominal'
    assert fpr_fork > 0.15, 'endpoint forking should inflate type I error'
    print('PROOF: the spec pins no endpoint, so a null antiplatelet effect can be reported as significant in >15% of trials.')


main()
