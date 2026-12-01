from fractions import Fraction as F


def steady_column(conductivities, surface, base):
    thickness = F(1, 2)
    resistance = sum(thickness / k for k in conductivities)
    flux = (surface - base) / resistance
    temperatures = [surface]
    thaw_depth = F(0)
    for k in conductivities:
        upper = temperatures[-1]
        lower = upper - flux * thickness / k
        assert k * (upper - lower) / thickness == flux
        temperatures.append(lower)
        if lower >= 0 and upper > 0:
            thaw_depth += thickness
        elif upper > 0 > lower:
            crossing = k * upper / flux
            assert 0 < crossing < thickness
            assert upper - flux * crossing / k == 0
            thaw_depth += crossing
    assert temperatures[-1] == base
    return resistance, flux, temperatures, thaw_depth


def main():
    orders = [(F(1), F(3)), (F(3), F(1))]
    results = []
    for order in orders:
        cold = steady_column(order, F(-1), F(-1))
        warm = steady_column(order, F(1), F(-1))
        assert cold[1:] == (F(0), [F(-1)] * 3, F(0))
        assert warm[:2] == (F(2, 3), F(3))
        settlement_cm = 100 * F(3, 100) * (warm[3] - cold[3])
        results.append((warm[3], settlement_cm))
        print(f'Top-to-bottom conductivity: {order[0]}, {order[1]} W/(m K)')
        print(f'  Exact warm-state flux: {warm[1]} W/m^2; midpoint temperature: {warm[2][1]} C')
        print(f'  Thaw depth: {warm[3]} m; model settlement: {settlement_cm} cm')
    assert results == [(F(1, 3), F(1)), (F(2, 3), F(2))]
    print('Same 2 K surface warming, basal temperature, bulk resistance, and boundary flux in both states.')
    print('Reversing the layer order doubles thaw depth and model settlement with zero rounding.')


if __name__ == '__main__':
    main()
