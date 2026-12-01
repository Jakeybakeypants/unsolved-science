from fractions import Fraction


def photostationary_budget(concentrations, photolysis_rate, reaction_coefficient):
    no, no2, o3 = concentrations
    photolysis_flux = photolysis_rate * no2
    titration_flux = reaction_coefficient * no * o3
    net = photolysis_flux - titration_flux
    return (net, -net, net), photolysis_flux, titration_flux


def main():
    # Normalized units. Net photolysis produces one NO and one O3 per NO2 consumed.
    concentrations = (2, 3, 5)
    low = photostationary_budget(concentrations, Fraction(10, 3), Fraction(1))
    high = photostationary_budget(concentrations, Fraction(100, 3), Fraction(10))
    assert low == ((0, 0, 0), 10, 10)
    assert high == ((0, 0, 0), 100, 100)
    ratio = high[1] / low[1]
    assert ratio == 10
    print(f'Exact shared (NO, NO2, O3) concentrations: {concentrations}')
    print(f'Exact shared concentration derivatives: {low[0]}')
    print(f'Photolysis and titration fluxes: {low[1]}, {low[2]} versus {high[1]}, {high[2]}')
    print(f'Gross photochemical turnover differs by a factor of {ratio} at zero residual.')


if __name__ == '__main__':
    main()
