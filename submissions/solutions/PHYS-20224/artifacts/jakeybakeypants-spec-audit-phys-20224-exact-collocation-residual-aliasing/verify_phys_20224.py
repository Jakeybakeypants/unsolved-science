from fractions import Fraction as Q


def forcing(x):
    return (x - Q(1, 3)) * (x - Q(2, 3))


def collocation_solution(x):
    return Q(0)


def negative_second_derivative(x):
    return Q(0)


def exact_solution(x):
    return -x**4 / 12 + x**3 / 6 - x**2 / 9 + x / 36


def exact_solution_negative_second_derivative(x):
    return x**2 - x + Q(2, 9)


def main():
    # One cubic spline element with open knots. The two interior
    # Greville points are the means of the corresponding knot triples.
    knots = (0, 0, 0, 0, 1, 1, 1, 1)
    nodes = tuple(Q(sum(knots[i + 1:i + 4]), 3) for i in (1, 2))
    boundary = (Q(0), Q(1))
    # A cubic has an affine second derivative. Two distinct nodes with
    # zero forcing imply zero second derivative, and the two Dirichlet
    # values then force the cubic collocation solution to be zero.
    nodal_residuals = tuple(negative_second_derivative(x) - forcing(x) for x in nodes)
    boundary_residuals = tuple(collocation_solution(x) for x in boundary)
    midpoint = Q(1, 2)
    midpoint_residual = negative_second_derivative(midpoint) - forcing(midpoint)
    midpoint_error = abs(exact_solution(midpoint) - collocation_solution(midpoint))
    assert nodes == (Q(1, 3), Q(2, 3))
    assert nodal_residuals == boundary_residuals == (0, 0)
    assert all(exact_solution(x) == 0 for x in boundary)
    # Both forcing polynomials have degree two, so equality at three
    # distinct points verifies their polynomial identity exactly.
    assert all(exact_solution_negative_second_derivative(x) == forcing(x) for x in (Q(0), midpoint, Q(1)))
    assert midpoint_residual == Q(1, 36)
    assert midpoint_error == Q(1, 576)
    print('Interior Greville points:', ', '.join(map(str, nodes)))
    print('Exact nodal residuals:', ', '.join(map(str, nodal_residuals)))
    print('Exact Dirichlet residuals:', ', '.join(map(str, boundary_residuals)))
    print('Exact midpoint PDE residual:', midpoint_residual)
    print('Exact midpoint solution error:', midpoint_error)


if __name__ == '__main__':
    main()
