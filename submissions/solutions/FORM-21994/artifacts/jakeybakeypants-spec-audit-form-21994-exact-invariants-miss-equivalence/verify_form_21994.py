from fractions import Fraction


def multiply(left, right):
    a, b = left
    c, d = right
    return a * c, a * d + b * c


def reduce_to_field(element):
    return element[0]


def main():
    zero = (Fraction(0), Fraction(0))
    unit = (Fraction(1), Fraction(0))
    epsilon = (Fraction(0), Fraction(1))
    basis = (unit, epsilon)
    assert epsilon != zero and multiply(epsilon, epsilon) == zero
    assert all(reduce_to_field(multiply(x, y)) == reduce_to_field(x) * reduce_to_field(y) for x in basis for y in basis)

    # Base change takes the free rank-one generator to the free rank-one generator.
    # Both rings are local, so projective rank identifies both perfect K0 groups with Z.
    k0_matrix = ((1,),)
    assert abs(k0_matrix[0][0]) == 1

    # Endomorphisms of the free rank-one generator are multiplications by ring elements.
    # Reduce each source basis element to get the columns of the induced Hom map.
    hom_columns = tuple(map(reduce_to_field, basis))
    hom_rank = int(any(hom_columns))
    kernel_dimension = len(basis) - hom_rank
    assert hom_columns == (1, 0) and kernel_dimension == 1
    print('Exact K0 map:', k0_matrix, 'with determinant 1')
    print('Generator endomorphism dimensions: source 2, target 1')
    print('Endomorphism map columns:', hom_columns, 'with kernel dimension', kernel_dimension)
    print('Multiplication by epsilon is a nonzero morphism killed by base change.')
    print('The induced K0 map is an exact isomorphism, but the functor is not faithful.')


if __name__ == '__main__':
    main()
