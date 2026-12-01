from math import exp, isclose


def observables(gaps, temperature, strain_coupling):
    # Set k_B = 1 and express energies and temperatures in kelvin.
    # Each independent defect has levels 0 and gap + strain_coupling * strain.
    heat_capacity = 0.0
    strain_response = 0.0
    for gap in gaps:
        ratio = gap / temperature
        weight = exp(-ratio) / (1.0 + exp(-ratio)) ** 2
        heat_capacity += ratio ** 2 * weight
        strain_response += strain_coupling ** 2 * weight / temperature
    count = len(gaps)
    return heat_capacity / count, strain_response / count


def main():
    gaps = tuple((index + 0.5) / 1000 for index in range(1000))
    print('Independent two-level defects with identical gaps and two strain couplings')
    print('T [K]    Heat A       Heat B       Strain A     Strain B     B/A')
    for temperature in (0.02, 0.04, 0.08):
        heat_a, response_a = observables(gaps, temperature, 0.01)
        heat_b, response_b = observables(gaps, temperature, 0.10)
        assert heat_a == heat_b and heat_a > 0.0
        assert response_a > 0.0
        ratio = response_b / response_a
        assert isclose(ratio, 100.0, rel_tol=1e-12)
        print(f'{temperature:5.2f}    {heat_a:.6e}  {heat_b:.6e}  '
              f'{response_a:.6e}  {response_b:.6e}  {ratio:.2f}')
    print('The zero-strain partition functions are identical at every temperature.')
    print('Strain response is the negative strain curvature of the defect free energy.')


if __name__ == '__main__':
    main()
