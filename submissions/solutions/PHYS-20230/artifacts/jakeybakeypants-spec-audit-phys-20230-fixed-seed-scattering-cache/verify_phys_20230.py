from math import fsum, sqrt
from random import Random


def cases(seed):
    rng = Random(seed)
    return [rng.uniform(0.005, 0.05) for _ in range(64)]


# Midpoints in cos(theta), equally weighted in solid angle.
MU = tuple(-1 + (2 * j + 1) / 128 for j in range(128))
EPS = 2.25
CONTRAST = (EPS - 1) / (EPS + 2)
ZERO = (0.0,) * len(MU)


def reference(x):
    # Unpolarized Rayleigh limit for a lossless dielectric sphere.
    # The output is k squared times differential scattering cross section.
    scale = x ** 6 * CONTRAST ** 2
    return tuple(scale * (1 + mu * mu) / 2 for mu in MU)


def baseline(x):
    # Isotropic approximation with the same angle-integrated cross section.
    return (x ** 6 * CONTRAST ** 2 * (2 / 3),) * len(MU)


def score(inputs, predictor):
    errors = []
    for x in inputs:
        truth = reference(x)
        prediction = predictor(x)
        numerator = fsum((p - t) ** 2 for p, t in zip(prediction, truth))
        denominator = fsum(t * t for t in truth)
        errors.append(numerator / denominator)
    return sqrt(fsum(errors) / len(errors))


def main():
    fixed = cases(20230)
    fresh = cases(20231)
    assert set(fixed).isdisjoint(fresh)

    # Build the table offline. The submitted predictor never calls the oracle.
    table = {x: reference(x) for x in fixed}

    def replay(x):
        return table.get(x, ZERO)

    fixed_base = score(fixed, baseline)
    fixed_replay = score(fixed, replay)
    fresh_base = score(fresh, baseline)
    fresh_replay = score(fresh, replay)
    print(f'Fixed seed: baseline RMS relative L2 = {fixed_base:.6f}; replay = {fixed_replay:.6f}')
    print(f'Fresh seed: baseline RMS relative L2 = {fresh_base:.6f}; replay = {fresh_replay:.6f}')
    print(f'Fresh cases predicted to scatter no light: {sum(replay(x) == ZERO for x in fresh)}/{len(fresh)}')
    assert fixed_replay == 0.0 and fixed_replay < fixed_base
    assert fresh_replay == 1.0 and fresh_replay > fresh_base
    print('Strict baseline comparison accepts replay on fixed cases and rejects it on fresh cases.')


if __name__ == '__main__':
    main()
