from math import exp, fsum


def poisson_pmf(mean, cutoff):
    probabilities = [exp(-mean)]
    for k in range(1, cutoff + 1):
        probabilities.append(probabilities[-1] * mean / k)
    return probabilities


def total_loss_pmf(electronic_rate, nuclear_rate, depth, cutoff):
    electronic = poisson_pmf(electronic_rate * depth, cutoff)
    nuclear = poisson_pmf(nuclear_rate * depth, cutoff)
    return [fsum(electronic[j] * nuclear[k - j] for j in range(k + 1))
            for k in range(cutoff + 1)]


def main():
    # Effective thin-target model at fixed projectile speed.
    # Each event removes 1 keV, with rates in events per micrometre.
    model_a = (9.5, 0.5)
    model_b = (7.5, 2.5)
    cutoff = 160
    print('Independent channel convolutions for untagged exit-energy loss:')
    for depth in (0.25, 1.0, 4.0):
        a = total_loss_pmf(*model_a, depth, cutoff)
        b = total_loss_pmf(*model_b, depth, cutoff)
        mass_error = max(abs(1.0 - fsum(a)), abs(1.0 - fsum(b)))
        tv = 0.5 * fsum(abs(x - y) for x, y in zip(a, b))
        mean_a = fsum(k * p for k, p in enumerate(a))
        mean_b = fsum(k * p for k, p in enumerate(b))
        print(f'depth={depth:g} um: mean losses={mean_a:.9f}, {mean_b:.9f} keV; '
              f'TV on bins 0 through {cutoff}={tv:.3e}; mass error={mass_error:.3e}')
        assert mass_error < 1e-12 and tv < 1e-12
        assert abs(mean_a - 10.0 * depth) < 1e-10
        assert abs(mean_b - 10.0 * depth) < 1e-10
    electronic_gap = abs(model_a[0] - model_b[0])
    print(f'Electronic stopping: {model_a[0]:g} versus {model_b[0]:g} keV/um; '
          f'gap={electronic_gap:g} keV/um ({electronic_gap / model_a[0]:.2%} of model A)')
    print(f'Nuclear stopping: {model_a[1]:g} versus {model_b[1]:g} keV/um')
    assert electronic_gap == 2.0 and sum(model_a) == sum(model_b) == 10.0
    print('Exact identity: the sum of independent Poisson counts is Poisson with mean equal to the sum of the channel means.')
    print('Thus the full untagged loss law is identical at every depth in this model, not just on the checked bins.')


if __name__ == '__main__':
    main()
