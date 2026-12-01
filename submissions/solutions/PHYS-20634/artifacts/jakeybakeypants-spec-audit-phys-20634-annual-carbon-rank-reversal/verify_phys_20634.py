from fractions import Fraction as F


def main():
    # Two equal-duration periods with equal reference grid generation.
    grid_factors = (F(5, 100), F(90, 100))
    heat = (F(1), F(9))
    cop = F(3)
    boiler_efficiency = F(9, 10)
    gas_factor = F(1, 5)
    annual_grid_factor = sum(grid_factors) / len(grid_factors)
    gas_fuel = tuple(q / boiler_efficiency for q in heat)
    baseline = sum(gas_fuel) * gas_factor

    def score(load):
        electricity = tuple(q / cop for q in load)
        assert all(e * cop == q for e, q in zip(electricity, load))
        annual = sum(electricity) * annual_grid_factor
        matched = sum(e * g for e, g in zip(electricity, grid_factors))
        return sum(electricity), annual, matched

    assert all(f * boiler_efficiency == q for f, q in zip(gas_fuel, heat))
    electricity, annual, matched = score(heat)
    swapped_electricity, swapped_annual, swapped_matched = score(heat[::-1])
    assert electricity == swapped_electricity
    assert annual == swapped_annual < baseline < matched
    assert swapped_matched < baseline

    def show(label, emissions):
        change = 100 * (emissions / baseline - 1)
        decision = 'beats baseline' if emissions < baseline else 'loses to baseline'
        print(f'{label}: {float(emissions):.6f} kg CO2, {float(change):+.2f}% vs boiler, {decision}')

    print('Published-criteria ambiguity witness, not a run of the pending verifier')
    print(f'Gas boiler baseline: {float(baseline):.6f} kg CO2')
    show('Same heat pump, annual-average score', annual)
    show('Same heat pump, time-matched score', matched)
    show('Swapped heat loads, annual-average score', swapped_annual)
    show('Swapped heat loads, time-matched score', swapped_matched)
    print('Swapping the heat loads preserves annual heat, electricity, and the annual-average score.')


if __name__ == '__main__':
    main()
