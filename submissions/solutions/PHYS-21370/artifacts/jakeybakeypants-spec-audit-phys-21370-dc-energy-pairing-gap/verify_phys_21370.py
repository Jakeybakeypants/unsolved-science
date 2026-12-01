from fractions import Fraction


def integrated_input_energy(volts, amps, seconds):
    return sum(v * i * dt for v, i, dt in zip(volts, amps, seconds, strict=True))


def main():
    # Two one-second intervals with constant values and current into the drive.
    volts = (400, 200)
    seconds = (1, 1)
    first_amps = (100, 0)
    second_amps = (0, 100)
    assert sorted(first_amps) == sorted(second_amps)

    duration = sum(seconds)
    mean_volts = Fraction(sum(volts), duration)
    mean_amps = Fraction(sum(first_amps), duration)
    assert mean_amps == Fraction(sum(second_amps), duration)
    marginal_estimate = duration * mean_volts * mean_amps

    first_energy = integrated_input_energy(volts, first_amps, seconds)
    second_energy = integrated_input_energy(volts, second_amps, seconds)
    assert (first_energy, second_energy, marginal_estimate) == (40000, 20000, 30000)
    first_bias = (marginal_estimate - first_energy) / first_energy
    second_bias = (marginal_estimate - second_energy) / second_energy
    assert (first_bias, second_bias) == (Fraction(-1, 4), Fraction(1, 2))

    print(f'Both runs have mean voltage {mean_volts} V and mean current {mean_amps} A.')
    print('Both runs also have identical separate voltage and current histograms.')
    print(f'Exact product-of-means estimate for both runs = {marginal_estimate} J')
    print(f'Exact time-paired input energies = {first_energy} J and {second_energy} J')
    print(f'Relative errors from using the marginal estimate = {100 * first_bias}% and +{100 * second_bias}%')
    print(f'Ratio of the two true energies = {Fraction(first_energy, second_energy)}')


if __name__ == '__main__':
    main()
