from fractions import Fraction


def positive_return(k, time_in_units_of_two_pi):
    # On the unit sphere, the flow rotates both complex coordinates by t/k.
    # Every point is nonzero, so a return requires a positive integer turn count.
    turns = Fraction(time_in_units_of_two_pi) / k
    return turns > 0 and turns.denominator == 1


def main():
    bound = 1000
    for k in range(1, bound + 1):
        assert positive_return(k, k)
        assert not positive_return(k, Fraction(k, 2))

    k = bound + 1
    # For H_k = (norm_squared - 1)/(2*k), the radial Liouville field
    # has dH_k(Y) = norm_squared/(2*k), positive everywhere on H_k = 0.
    liouville_derivative_on_level = Fraction(1, 2 * k)
    assert liouville_derivative_on_level > 0
    max_turns = Fraction(bound, k)
    assert 0 < max_turns < 1
    assert positive_return(k, k)

    print(f'Exact positive orbit certificates with period at most {bound} units of 2*pi: {bound}/{bound} tested levels')
    print(f'Admissible counterexample to the universal bounded-period claim: k = {k}')
    print(f'Liouville transversality on the entire level: {liouville_derivative_on_level}')
    print(f'Turns throughout the proposed positive time window lie in (0, {max_turns}], which contains no integer')
    print(f'Exact least period on the counterexample level: {k} units of 2*pi')


if __name__ == '__main__':
    main()
