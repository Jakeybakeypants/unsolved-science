import math
import random


def smooth_field(n, w, rng):
    # Spatially autocorrelated field: moving average of white noise (window w).
    white = [rng.gauss(0.0, 1.0) for _ in range(n + w - 1)]
    cs = [0.0]
    for v in white:
        cs.append(cs[-1] + v)
    s = math.sqrt(w)
    return [(cs[i + w] - cs[i]) / s for i in range(n)]


def pearson(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    sab = saa = sbb = 0.0
    for x, y in zip(a, b):
        dx = x - ma
        dy = y - mb
        sab += dx * dy
        saa += dx * dx
        sbb += dy * dy
    return sab / math.sqrt(saa * sbb)


def roll(a, k):
    k %= len(a)
    return a[k:] + a[:k]


def run(n, w, trials, rng, shifts):
    plain = 0
    best = 0
    for _ in range(trials):
        # Two modalities that are statistically INDEPENDENT (zero true co-localization).
        a = smooth_field(n, w, rng)
        b = smooth_field(n, w, rng)
        if abs(pearson(a, b)) > 0.5:
            plain += 1
        m = max(abs(pearson(a, roll(b, k))) for k in shifts)
        if m > 0.5:
            best += 1
    return plain / trials, best / trials


def main():
    rng = random.Random(20492)
    n = 400
    trials = 200
    shifts = list(range(-10, 11))

    ctrl_plain, ctrl_best = run(n, 1, trials, rng, shifts)
    sm_plain, sm_best = run(n, 100, trials, rng, shifts)

    print('PHYS-20492 correlated-imaging acceptance-rule demo (stdlib only)')
    print('Two INDEPENDENT synthetic modalities, n=%d pixels, %d trials' % (n, trials))
    print('Naive pass rule: |Pearson r| > 0.5 (no N_eff, no null model, no pre-registered metric)')
    print('white-noise control   : pass fraction (aligned)=%.3f, (best of 21 shifts)=%.3f' % (ctrl_plain, ctrl_best))
    print('autocorrelated (w=100): pass fraction (aligned)=%.3f, (best of 21 shifts)=%.3f' % (sm_plain, sm_best))
    print('Effective independent samples ~ n/w = %.1f vs nominal %d' % (n / 100.0, n))

    assert ctrl_plain < 0.02
    assert sm_plain > 0.15
    assert sm_best > sm_plain
    print('PROOF: with zero true cross-modal relationship, an unconstrained correlation criterion')
    print('is passed by a large fraction of null pairs, and registration freedom inflates it further.')
    print('The spec defines no metric, threshold, null model or registration protocol to prevent this.')


main()
