def derivative(poly, axis):
    result = {}
    for powers, coefficient in poly.items():
        power = powers[axis]
        if power:
            reduced = list(powers)
            reduced[axis] -= 1
            result[tuple(reduced)] = coefficient * power
    return result


def chart(poly, axis):
    result = {}
    for powers, coefficient in poly.items():
        reduced = powers[:axis] + powers[axis + 1:]
        result[reduced] = result.get(reduced, 0) + coefficient
    return {powers: coefficient for powers, coefficient in result.items() if coefficient}


def value(poly, point):
    total = 0
    for powers, coefficient in poly.items():
        term = coefficient
        for coordinate, power in zip(point, powers):
            term *= coordinate ** power
        total += term
    return total


def main():
    point_at_infinity = (0, 1, 0)
    for degree in (3, 7, 31):
        curve = {(0, 1, degree - 1): 1, (degree, 0, 0): -1}
        gradient = [derivative(curve, axis) for axis in range(3)]
        affine_certificate = chart(gradient[1], 2)
        assert affine_certificate == {(0, 0): 1}
        # A unit partial on Z=1 excludes every affine singularity over C.
        value_at_point = value(curve, point_at_infinity)
        gradient_at_point = tuple(value(partial, point_at_infinity) for partial in gradient)
        assert value_at_point == 0 and gradient_at_point == (0, 0, 0)
        local_equation = chart(curve, 1)
        multiplicity = min(sum(powers) for powers in local_equation)
        assert multiplicity == degree - 1
        print(f'degree={degree}: dF/dY on Z=1 is exactly 1; affine singularities=0')
        print(f'  at [0:1:0]: F={value_at_point}, gradient={gradient_at_point}, multiplicity={multiplicity}')
    print('Exact result: smooth on the affine chart, singular as a projective curve. No sampling or rounding was used.')


if __name__ == '__main__':
    main()
