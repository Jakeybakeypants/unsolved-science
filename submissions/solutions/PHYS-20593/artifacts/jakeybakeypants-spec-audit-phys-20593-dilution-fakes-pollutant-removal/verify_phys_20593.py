from fractions import Fraction


def simulate(feed_flow, feed_concentration, removal_fraction, added_water):
    inlet_load = feed_flow * feed_concentration
    captured_load = inlet_load * removal_fraction
    outlet_load = inlet_load - captured_load
    outlet_flow = feed_flow + added_water
    outlet_concentration = outlet_load / outlet_flow
    assert outlet_flow * outlet_concentration + captured_load == inlet_load
    return outlet_concentration, outlet_load, captured_load, added_water


def main():
    feed_flow = Fraction(1000)
    feed_concentration = Fraction(100)
    baseline = simulate(feed_flow, feed_concentration, Fraction(9, 10), Fraction(0))
    dilution = simulate(feed_flow, feed_concentration, Fraction(0), Fraction(19000))
    improved = simulate(feed_flow, feed_concentration, Fraction(19, 20), Fraction(0))

    for name, result in [('Baseline', baseline), ('Dilution only', dilution), ('Improved capture', improved)]:
        concentration, load, captured, water = result
        print(f'{name}: {float(concentration):g} mg/L effluent, {float(load / 1000):g} g/h discharged, {float(captured / 1000):g} g/h captured, {float(water):g} L/h added water')

    assert dilution[0] == improved[0] == baseline[0] / 2
    assert dilution[1] == 10 * baseline[1] == 20 * improved[1]
    print('Concentration-only baseline check: both candidates pass with a 50% reduction.')
    print('Discharge-load baseline check: dilution fails at 10x baseline; improved capture passes at 0.5x baseline.')
    print('This is a counterexample to the written criterion, not a test of a deployed adapter.')


if __name__ == '__main__':
    main()
