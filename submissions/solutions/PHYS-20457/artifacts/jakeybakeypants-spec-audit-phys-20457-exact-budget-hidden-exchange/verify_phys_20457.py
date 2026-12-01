from fractions import Fraction as F


def check_budget(exchange):
    # Two equal-volume, well-mixed boxes. Each has unit external inflow
    # and outflow. Internal water exchange is symmetric. A conservative
    # tracer enters the first box at unit rate and the second at zero.
    c1 = (1 + exchange) / (1 + 2 * exchange)
    c2 = exchange / (1 + 2 * exchange)
    water_residual = 1 + exchange - 1 - exchange
    tracer_residuals = (
        1 + exchange * c2 - (1 + exchange) * c1,
        exchange * c1 - (1 + exchange) * c2,
    )
    assert water_residual == 0
    assert tracer_residuals == (0, 0)
    # Outlet rates are one, so concentrations are also tracer fluxes.
    aggregate = (F(2), F(2), F(1), c1 + c2)
    assert aggregate == (2, 2, 1, 1)
    return aggregate, c2


def main():
    slow, fast = F(1, 8), F(9, 2)
    budget_a, outlet_a = check_budget(slow)
    budget_b, outlet_b = check_budget(fast)
    assert budget_a == budget_b
    difference = outlet_b - outlet_a
    ratio = outlet_b / outlet_a
    assert difference == F(7, 20)
    assert ratio == F(9, 2)
    for exchange, outlet in ((slow, outlet_a), (fast, outlet_b)):
        assert outlet / (1 - 2 * outlet) == exchange
    print('Both models have exactly zero local water and tracer balance residuals.')
    print('Identical aggregate water inflow/outflow and tracer inflow/outflow:', *budget_a)
    print(f'Exchange rates: {slow} vs {fast}; second-outlet tracer fluxes: {outlet_a} vs {outlet_b}')
    print(f'Second-outlet flux differs by {difference} of the total input, a factor of {ratio}.')
    print('An exact second-outlet observation identifies exchange in this model; the exact aggregate budget does not.')


if __name__ == '__main__':
    main()
