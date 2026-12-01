def derivative_step(polynomial, cutoff=None):
    return {degree + 1: degree * coefficient
            for degree, coefficient in polynomial.items()
            if degree > 0 and (cutoff is None or degree + 1 < cutoff)}


def nilpotency_index(cutoff):
    basis_images = [{degree: 1} for degree in range(cutoff)]
    for exponent in range(1, cutoff):
        basis_images = [derivative_step(image, cutoff) for image in basis_images]
        if not any(basis_images):
            return exponent
    raise AssertionError('Expected the quotient operator to vanish')


def main():
    for cutoff in (4, 8, 16, 32, 64):
        index = nilpotency_index(cutoff)
        assert index == cutoff - 1
        orbit_element = {1: 1}
        for exponent in range(1, index + 1):
            orbit_element = derivative_step(orbit_element)
        from math import factorial
        assert orbit_element == {cutoff: factorial(index)}
        print(f'Q[x]/(x^{cutoff}): whole operator vanishes at power {index}. '
              f'Q[x]: the same power sends x to {orbit_element[cutoff]} * x^{cutoff}.')
    print('For every k >= 0, D^k(x) = k! * x^(k+1) by induction. '
          'All iterates are nonzero and their distinct degrees make them linearly independent.')


if __name__ == '__main__':
    main()
