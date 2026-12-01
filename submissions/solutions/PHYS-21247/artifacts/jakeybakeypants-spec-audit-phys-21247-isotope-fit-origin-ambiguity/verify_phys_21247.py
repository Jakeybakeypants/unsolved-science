from fractions import Fraction as F

# Illustrative fixture, not measurements from the Molasse Basin.
# Delta values are in per mil. Mix methane by carbon atom count.
STANDARD_RATIO = F(1118, 100000)


def atom_fraction(delta):
    ratio = STANDARD_RATIO * (1 + F(delta, 1000))
    return ratio / (1 + ratio)


def isotope_delta(amount_13, total):
    ratio = amount_13 / (total - amount_13)
    return 1000 * (ratio / STANDARD_RATIO - 1)


def simulate(samples, microbial_delta, thermogenic_delta):
    microbial = atom_fraction(microbial_delta)
    thermogenic = atom_fraction(thermogenic_delta)
    outputs = []
    shares = []
    for total, delta in samples:
        share = (thermogenic - atom_fraction(delta)) / (thermogenic - microbial)
        assert 0 < share < 1
        m = total * share
        t = total * (1 - share)
        outputs.append((m + t, isotope_delta(m * microbial + t * thermogenic, m + t)))
        shares.append(share)
    return outputs, shares


def mse(outputs, samples):
    assert [total for total, _ in outputs] == [total for total, _ in samples]
    return sum((pred - obs) ** 2 for (_, pred), (_, obs) in zip(outputs, samples)) / len(samples)


def main():
    samples = [(100, -61), (120, -60), (140, -59)]
    a_obs, a_share = simulate(samples, -80, -55)
    b_obs, b_share = simulate(samples, -65, -40)
    baseline = [(total, F(-58)) for total, _ in samples]
    a_loss, b_loss, baseline_loss = (mse(out, samples) for out in (a_obs, b_obs, baseline))
    assert a_obs == b_obs == samples
    assert a_loss == b_loss == 0 < baseline_loss
    assert max(a_share) < F(1, 2) < min(b_share)
    min_gap = min(b - a for a, b in zip(a_share, b_share))
    assert min_gap > F(59, 100)
    print('Illustrative benchmark: methane amount is exact for all three models')
    print(f'Isotope MSE (per mil squared): baseline={baseline_loss}, A={a_loss}, B={b_loss}')
    for (_, delta), a, b in zip(samples, a_share, b_share):
        print(f'Observed delta={delta}: microbial methane A={100*float(a):.2f}%, B={100*float(b):.2f}%')
    print(f'Minimum source-share separation: {100*float(min_gap):.2f} percentage points')
    print(f'At each sample, any common source estimate errs by at least {50*float(min_gap):.2f} points in one world')


if __name__ == '__main__':
    main()
