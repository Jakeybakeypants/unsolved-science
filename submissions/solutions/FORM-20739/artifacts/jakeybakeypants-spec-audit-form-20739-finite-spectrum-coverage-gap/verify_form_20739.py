from math import prod


def characteristic_value(diagonal, point):
    return prod(point - eigenvalue for eigenvalue in diagonal)


def main():
    reported = (2, 3, 5, 7)
    complete_spectrum = reported
    incomplete_spectrum = reported + (11,)

    complete_values = tuple(characteristic_value(complete_spectrum, point) for point in reported)
    incomplete_values = tuple(characteristic_value(incomplete_spectrum, point) for point in reported)
    membership_pass = all(value == 0 for value in incomplete_values)
    omitted = set(incomplete_spectrum) - set(reported)

    assert complete_values == incomplete_values == (0, 0, 0, 0)
    assert membership_pass
    assert omitted == {11}
    assert characteristic_value(incomplete_spectrum, 11) == 0
    assert characteristic_value(complete_spectrum, 11) == 1728

    print(f'Complete spectrum: exact membership residuals {complete_values}')
    print(f'Incomplete report: exact membership residuals {incomplete_values}')
    print(f'Incomplete report passes exact membership: {membership_pass}')
    print(f'Distinct spectral coverage: {len(reported)}/{len(incomplete_spectrum)}')
    print(f'Omitted eigenvalue: {min(omitted)}')
    print('All characteristic polynomial evaluations used integer arithmetic.')


if __name__ == '__main__':
    main()
