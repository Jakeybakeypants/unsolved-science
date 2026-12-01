from fractions import Fraction


def main():
    print('Exact finite-section certificates for the inclusion l1 into c0')
    for dimension in (1, 8, 64, 512, 4096):
        # Each coordinate is bounded by the sup norm, so summing gives
        # the upper bound dimension. This vector attains that bound.
        vector = (Fraction(1, dimension),) * dimension
        l1_norm = sum(map(abs, vector))
        sup_norm = max(map(abs, vector))
        inverse_bound = l1_norm / sup_norm
        assert l1_norm == 1 and inverse_bound == dimension
        print(f'n={dimension:4d}  l1={l1_norm}  sup={sup_norm}  optimal inverse bound={inverse_bound}')

    # For any proposed nonnegative rational bound C, n=floor(C)+1
    # gives the same vector with l1 norm 1 and sup norm 1/n.
    for bound in (Fraction(1), Fraction(1001, 3), Fraction(10**12)):
        dimension = bound.numerator // bound.denominator + 1
        sup_norm = Fraction(1, dimension)
        assert bound * sup_norm < 1
        print(f'C={bound} fails at n={dimension}: C * sup={bound * sup_norm} < l1=1')
    print('For every n, the vector has l1 norm 1 and sup norm 1/n.')
    print('The inverse on the full image is discontinuous at zero.')


if __name__ == '__main__':
    main()
