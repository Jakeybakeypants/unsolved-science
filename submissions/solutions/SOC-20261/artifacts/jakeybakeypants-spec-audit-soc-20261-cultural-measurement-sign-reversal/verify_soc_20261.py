from math import erf, sqrt

# Four observable channels: two symptom scores, a lab readout, and a repeat.
# All channels have independent standard-normal errors conditional on severity.
LOADINGS = (1.0, 0.75, 1.25, 0.5)


def observed_moments(group, world):
    latent_mean = world * 0.75 * group
    offsets = tuple(0.0 if world == 1 else 1.5 * group * a for a in LOADINGS)
    mean = tuple(a * latent_mean + b for a, b in zip(LOADINGS, offsets))
    covariance = tuple(
        tuple(a * b + (i == j) for j, b in enumerate(LOADINGS))
        for i, a in enumerate(LOADINGS)
    )
    return mean, covariance


def prevalence(group, world):
    # Latent severity has unit variance; the common target threshold is zero.
    return 0.5 * (1.0 + erf(world * 0.75 * group / sqrt(2.0)))


def main():
    for group in (0, 1):
        pos_mean, pos_cov = observed_moments(group, 1)
        neg_mean, neg_cov = observed_moments(group, -1)
        assert pos_mean == neg_mean and pos_cov == neg_cov
        mean_gap = max(abs(a - b) for a, b in zip(pos_mean, neg_mean))
        cov_gap = max(abs(a - b) for row_a, row_b in zip(pos_cov, neg_cov) for a, b in zip(row_a, row_b))
        print(f'Group {group}: maximum observed mean gap = {mean_gap:.1f}; maximum covariance gap = {cov_gap:.1f}')
    print('The joint laws are Gaussian, so equal means and covariances imply identical observable distributions.')
    effects = []
    for world in (1, -1):
        p0, p1 = (prevalence(group, world) for group in (0, 1))
        effects.append(p1 - p0)
        print(f'World {world:+d}: P(severity > 0) = {p0:.6f} vs {p1:.6f}; group contrast = {100 * (p1 - p0):+.3f} percentage points')
    assert effects[0] > 0.27 and effects[1] < -0.27
    print(f'Identical observable laws conceal a {100 * abs(effects[0] - effects[1]):.3f}-percentage-point difference in the target contrast.')


if __name__ == '__main__':
    main()
