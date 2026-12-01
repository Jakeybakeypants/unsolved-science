from fractions import Fraction


def main():
    # Illustrative boreal surface energy budget, with all fluxes in W/m^2.
    net_radiation = 100
    ground_heat = 20
    available_energy = net_radiation - ground_heat
    partitions = [
        (sensible, available_energy - sensible)
        for sensible in range(1, available_energy)
    ]
    assert all(net_radiation - ground_heat - sensible - latent == 0
               for sensible, latent in partitions)
    print(f'Positive integer partitions with exact closure: {len(partitions)}')

    for sensible, latent in (partitions[0], partitions[-1]):
        residual = net_radiation - ground_heat - sensible - latent
        fraction = Fraction(latent, available_energy)
        dominant = 'latent' if latent > sensible else 'sensible'
        print(f'R={net_radiation}, G={ground_heat}, H={sensible}, LE={latent}, '
              f'residual={residual}, latent fraction={fraction}, dominant={dominant}')

    fraction_gap = Fraction(partitions[0][1] - partitions[-1][1], available_energy)
    assert len(partitions) == 79
    assert fraction_gap == Fraction(39, 40)
    print(f'Latent-fraction gap at identical observed inputs and zero residual: '
          f'{fraction_gap} (97.5 percentage points)')


if __name__ == '__main__':
    main()
