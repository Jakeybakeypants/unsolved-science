from collections import Counter
from cmath import exp
from itertools import product
from math import cos, sin, tau

PERIOD = 41
REFERENCE = (0, 1, 4, 10, 12, 17)
CANDIDATE = (0, 1, 8, 11, 13, 17)


def autocorrelation(sites):
    return Counter((b - a) % PERIOD for a in sites for b in sites)


def cyclic_gaps(sites):
    successors = sites[1:] + (sites[0] + PERIOD,)
    return sorted(b - a for a, b in zip(sites, successors))


def triplets(sites):
    occupied = set(sites)
    return sum((a + 1) % PERIOD in occupied and (a + 4) % PERIOD in occupied for a in sites)


def stacking_intensity(sites, h):
    amplitude = sum(exp(1j * tau * ((h * a) % PERIOD) / PERIOD) for a in sites)
    return abs(amplitude) ** 2


def molecular_intensity(k, l):
    # Idealized benzene in the yz plane; transverse cell edges are 9 and 11 angstroms.
    amplitude = 0j
    for radius, weight in ((1.40, 6), (2.48, 1)):
        for j in range(6):
            angle = tau * j / 6
            phase = tau * radius * (k * cos(angle) / 9 + l * sin(angle) / 11)
            amplitude += weight * exp(1j * phase)
    return abs(amplitude) ** 2


def main():
    ref_corr, cand_corr = map(autocorrelation, (REFERENCE, CANDIDATE))
    mismatch = sum(ref_corr[d] != cand_corr[d] for d in range(PERIOD))
    ref_gaps, cand_gaps = map(cyclic_gaps, (REFERENCE, CANDIDATE))
    ref_triplets, cand_triplets = map(triplets, (REFERENCE, CANDIDATE))
    assert mismatch == 0
    assert ref_gaps != cand_gaps
    assert (ref_triplets, cand_triplets) == (1, 0)

    max_difference = 0.0
    max_reference = 0.0
    count = 0
    for h, k, l in product(range(-20, 21), range(-2, 3), range(-2, 3)):
        if (h, k, l) == (0, 0, 0):
            continue
        motif = molecular_intensity(k, l)
        ref = motif * stacking_intensity(REFERENCE, h)
        cand = motif * stacking_intensity(CANDIDATE, h)
        max_difference = max(max_difference, abs(ref - cand))
        max_reference = max(max_reference, ref)
        count += 1
    normalized_error = max_difference / max_reference
    assert normalized_error < 1e-12
    print(f'Exact periodic pair-autocorrelation mismatches: {mismatch}/{PERIOD}')
    print(f'Nonzero reciprocal indices sampled: {count}; peak-normalized max intensity error: {normalized_error:.3e}')
    print(f'Reference and candidate cyclic gap multisets: {ref_gaps} versus {cand_gaps}')
    print(f'Occupied triplets at offsets 0, 1, 4 per cell: {ref_triplets} versus {cand_triplets}')


if __name__ == '__main__':
    main()
