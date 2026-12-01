from fractions import Fraction as Q


def diagnostics(radius, rate, filling):
    speed = 1 - Q(1, 2) / radius
    mean_density = rate / (radius**2 * speed)
    clump_density = mean_density / filling
    return filling * clump_density**2, mean_density


def main():
    models = ((Q(1), Q(1, 16)), (Q(4), Q(1)))
    # Rates are in units of 10^-6 solar masses per year.
    # Density units absorb the common geometric factor in mass continuity.
    # In the optically thin model, the exact emission coefficient is rate^2/f.
    coefficients = [rate**2 / filling for rate, filling in models]
    assert coefficients[0] == coefficients[1] == 16
    assert models[1][0] / models[0][0] == 4
    print('Exact density-squared emission coefficient in both models:', coefficients[0])
    print('Equal coefficients imply equal emissivity at every radius for the shared velocity law.')
    residuals = []
    linear_ratios = []
    for n in range(1, 101):
        radius = Q(n, 7) + 1
        a, b = [diagnostics(radius, *model) for model in models]
        residuals.append(abs(a[0] - b[0]))
        linear_ratios.append(b[1] / a[1])
    assert max(residuals) == 0
    assert set(linear_ratios) == {Q(4)}
    print('Maximum exact emissivity residual across 100 radii:', max(residuals))
    print('Mass-loss rates (solar masses per year):', *(rate / 10**6 for rate, _ in models))
    print('Ratio of density-linear diagnostics at every sampled radius:', linear_ratios[0])
    print('Thus exact emissivity agreement cannot certify a unique mass-loss rate.')


if __name__ == '__main__':
    main()
