from fractions import Fraction as F

# Toy single-input / single-output DEA data (exact rationals, stdlib only).
DMUS = {'A': (F(1), F(1)), 'B': (F(2), F(3)), 'C': (F(4), F(4)), 'D': (F(3), F(2))}


def ccr_input(o):
    xo, yo = DMUS[o]
    best = max(y / x for x, y in DMUS.values())
    return (yo / xo) / best


def bcc_input(o):
    # min theta s.t. theta*xo >= sum l_j x_j, sum l_j y_j >= yo, sum l = 1, l >= 0.
    # LP vertices have at most 2 nonzero lambdas, so enumerate them exactly.
    xo, yo = DMUS[o]
    cands = []
    pts = list(DMUS.values())
    for x, y in pts:
        if y >= yo:
            cands.append(x)
    for xi, yi in pts:
        for xj, yj in pts:
            if yi < yo < yj:
                lam = (yj - yo) / (yj - yi)
                cands.append(lam * xi + (1 - lam) * xj)
    return min(cands) / xo


def bcc_output(o):
    # max phi s.t. sum l_j y_j >= phi*yo, sum l_j x_j <= xo, sum l = 1, l >= 0.
    xo, yo = DMUS[o]
    cands = []
    pts = list(DMUS.values())
    for x, y in pts:
        if x <= xo:
            cands.append(y)
    for xi, yi in pts:
        for xj, yj in pts:
            if xi < xo < xj:
                lam = (xj - xo) / (xj - xi)
                cands.append(lam * yi + (1 - lam) * yj)
    return max(cands) / yo


if __name__ == '__main__':
    o = 'D'
    s_ccr = ccr_input(o)
    s_bcc_in = bcc_input(o)
    phi = bcc_output(o)
    s_bcc_out = 1 / phi
    print('DMU D efficiency, exact rational arithmetic (zero approximation):')
    print('  CCR  (CRS) input/output :', s_ccr)
    print('  BCC  (VRS) input-oriented:', s_bcc_in)
    print('  BCC  (VRS) output-oriented (1/phi):', s_bcc_out, ' phi =', phi)
    vals = {s_ccr, s_bcc_in, s_bcc_out}
    print('Distinct exact answers for the SAME data and the SAME word efficiency:', len(vals))
    assert s_ccr == F(4, 9)
    assert s_bcc_in == F(1, 2)
    assert s_bcc_out == F(4, 7)
    assert len(vals) == 3
    print('Each value is exactly verifiable, yet they are mutually inconsistent.')
    print('An exact_numeric_verifier with no declared model (RTS, orientation,')
    print('slack handling, weight normalization) accepts any of them as correct.')
    print('PROOF: specification is not identifiable; verifier cannot be loophole-free.')
