def graded_dimension(degree, x_power, y_power):
    # A monomial survives exactly when the defining monomial does not divide it.
    return sum(
        x_degree < x_power or degree - x_degree < y_power
        for x_degree in range(degree + 1)
    )


def component_lengths(x_power, y_power):
    # At (x), y is a unit, so the local relation is x raised to x_power.
    # The successive powers of x give x_power residue-field factors.
    # At (y), the same calculation uses successive powers of y.
    return len(range(x_power)), len(range(y_power))


def main():
    left = (2, 1)
    right = (1, 2)
    left_profile = [graded_dimension(d, *left) for d in range(64)]
    right_profile = [graded_dimension(d, *right) for d in range(64)]
    # Both defining monomials have degree 3. In every degree d, the
    # excluded monomials are in bijection with monomials of degree d-3.
    assert left_profile == right_profile == [1, 2] + [3] * 62
    left_cycle = component_lengths(*left)
    right_cycle = component_lengths(*right)
    assert sum(left_cycle) == sum(right_cycle) == 3
    assert left_cycle != right_cycle
    absolute_error = sum(abs(a - b) for a, b in zip(left_cycle, right_cycle))
    assert absolute_error == 2
    print('Matched exact graded dimensions in 64 degrees. Both Hilbert series are (1-T^3)/(1-T)^2.')
    print(f'Equal total multiplicity: {sum(left_cycle)}')
    print(f'Cycle coefficients in fixed component order (x), (y): {left_cycle} versus {right_cycle}')
    print(f'Sum of absolute coefficient differences: {absolute_error}')


if __name__ == '__main__':
    main()
