from fractions import Fraction as F
from math import comb

SEGMENTS = 40
INITIAL_ENERGY_EV = 10_000
TRANSFER_EV = 100
RECOIL_THRESHOLD_EV = 25
TRANSFER_PROBABILITY = F(1, 4)


def binomial_distribution(trials, probability):
    return [
        comb(trials, count) * probability**count * (1 - probability)**(trials - count)
        for count in range(trials + 1)
    ]


def transport(nuclear_fraction):
    spectrum = {}
    recoil_counts = [F(0)] * (SEGMENTS + 1)
    for transfers, probability in enumerate(binomial_distribution(SEGMENTS, TRANSFER_PROBABILITY)):
        exit_energy = INITIAL_ENERGY_EV - transfers * TRANSFER_EV
        spectrum[exit_energy] = probability
        for count, conditional in enumerate(binomial_distribution(transfers, nuclear_fraction)):
            recoil_counts[count] += probability * conditional
    return spectrum, recoil_counts


def total_variation(first, second):
    return sum(abs(a - b) for a, b in zip(first, second, strict=True)) / 2


def expectation(distribution):
    return sum(value * probability for value, probability in enumerate(distribution))


def main():
    # Check that a 100 eV elastic recoil is kinematically allowed for a
    # proton on a stationary silicon nucleus throughout the toy model.
    minimum_energy = INITIAL_ENERGY_EV - SEGMENTS * TRANSFER_EV
    maximum_recoil = F(4 * 28, (1 + 28)**2) * minimum_energy
    assert RECOIL_THRESHOLD_EV < TRANSFER_EV <= maximum_recoil

    spectrum_a, counts_a = transport(F(9, 10))
    spectrum_b, counts_b = transport(F(1, 10))
    assert sum(spectrum_a.values()) == sum(spectrum_b.values()) == 1
    assert sum(counts_a) == sum(counts_b) == 1
    energy_tv = total_variation(spectrum_a.values(), spectrum_b.values())
    mean_exit_energy = sum(energy * probability for energy, probability in spectrum_a.items())
    mean_a, mean_b = expectation(counts_a), expectation(counts_b)
    assert energy_tv == 0 and mean_exit_energy == 9000
    assert (mean_a, mean_b) == (9, 1)
    print(f'Exit-energy spectrum: {len(spectrum_a)} bins, exact total variation = {energy_tv}')
    print(f'Mean exit energy in both models: {mean_exit_energy} eV')
    print(f'Mean recoils above {RECOIL_THRESHOLD_EV} eV per projectile: {mean_a} versus {mean_b}')
    print(f'Mean energy transferred to nuclei: {mean_a * TRANSFER_EV} versus {mean_b * TRANSFER_EV} eV')
    print(f'Recoil-count total variation: {float(total_variation(counts_a, counts_b)):.6f}')


if __name__ == '__main__':
    main()
