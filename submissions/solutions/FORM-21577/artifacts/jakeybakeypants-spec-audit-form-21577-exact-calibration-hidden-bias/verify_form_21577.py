from fractions import Fraction
from math import prod


def main():
    # External standards have no matrix interference.
    spikes = (0, 1, 3, 7)
    standards = (5, 7, 11, 19)
    intercept = standards[0]
    slope = (standards[1] - intercept) / Fraction(spikes[1])
    assert tuple(intercept + slope * x for x in spikes) == standards

    # Each world specifies true analyte concentration and matrix interference.
    # The same sample matrix is retained across standard additions.
    worlds = ((2, 14), (8, 2))
    measured = (23, 25, 29, 37)

    def response(x, concentration, interference):
        return intercept + slope * (x + concentration) + interference

    residual_sums = tuple(
        sum((y - response(x, *world)) ** 2 for x, y in zip(spikes, measured))
        for world in worlds
    )
    assert residual_sums == (0, 0)
    assert len({slope * c + b for c, b in worlds}) == 1

    # Independent readout noise with a rational probability mass function.
    noise = {-1: Fraction(1, 4), 0: Fraction(1, 2), 1: Fraction(1, 4)}
    likelihoods = tuple(
        prod(noise.get(y - response(x, *world), 0) for x, y in zip(spikes, measured))
        for world in worlds
    )
    assert likelihoods == (Fraction(1, 16), Fraction(1, 16))

    def posterior_mean(prior):
        weights = tuple(p * l for p, l in zip(prior, likelihoods))
        return sum(w * world[0] for w, world in zip(weights, worlds)) / sum(weights)

    prior = (Fraction(99, 100), Fraction(1, 100))
    means = (posterior_mean(prior), posterior_mean(prior[::-1]))
    assert means == (Fraction(103, 50), Fraction(397, 50))

    low, high = (world[0] for world in worlds)
    midpoint = Fraction(low + high, 2)
    # Triangle inequality gives the lower bound; the midpoint attains it.
    bound = Fraction(high - low, 2)
    assert max(abs(midpoint - low), abs(midpoint - high)) == bound == 3
    print('Exact external calibration: intercept', intercept, 'slope', slope)
    print('Exact sample residual sums of squares:', *(str(r) for r in residual_sums))
    print('Indistinguishable true concentrations:', low, high)
    print('Exact sample likelihoods:', *(str(l) for l in likelihoods))
    print('Posterior means under reversed priors:', *(str(m) for m in means))
    print('Minimum worst-case absolute error of any common point estimate:', bound)


if __name__ == '__main__':
    main()
