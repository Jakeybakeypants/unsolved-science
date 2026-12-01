from math import prod

P = 7
SOURCE = (1, 1, 1)
TARGET = (1, 2, 4)


def torsion_denominator(weights, automorphism):
    # Represent a polynomial at a primitive seventh root by cyclic coefficients.
    out = [1] + [0] * (P - 1)
    for weight in weights:
        shift = automorphism * pow(weight, -1, P) % P
        out = [out[k] - out[(k - shift) % P] for k in range(P)]
    return out


def main():
    # The normalized coordinate-power map is equivariant and has degree 8.
    powers = tuple(b * pow(a, -1, P) % P for a, b in zip(SOURCE, TARGET))
    assert all(a * k % P == b for a, b, k in zip(SOURCE, TARGET, powers))
    degree = prod(powers)
    # A local modification by a sphere map changes the degree by a multiple of 7.
    assert (1 - degree) % P == 0
    correction = (1 - degree) // P
    assert degree + P * correction == 1

    target = torsion_denominator(TARGET, 1)
    trials = 0
    matches = 0
    minimum = None
    for automorphism in range(1, P):
        source = torsion_denominator(SOURCE, automorphism)
        for shift in range(P):
            for sign in (-1, 1):
                diff = [target[k] - sign * source[(k - shift) % P] for k in range(P)]
                # Remove the coefficient of x^6 using 1+x+...+x^6 = 0.
                distance = sum(abs(c - diff[-1]) for c in diff[:-1])
                trials += 1
                matches += int(distance == 0)
                minimum = distance if minimum is None else min(minimum, distance)
    assert trials == 84 and matches == 0 and minimum > 0
    print(f'Closed 5-manifolds with pi_1 = C7: weights {SOURCE} and {TARGET}')
    print(f'Equivariant map degree {degree}; corrected degree {degree + P * correction}; induced pi_1 map is the identity')
    print(f'Exact torsion comparisons: {matches}/{trials} matches; minimum coefficient L1 difference {minimum}')
    print('The pair is homotopy equivalent but not homeomorphic. Both universal covers are S^5, so neither manifold is aspherical.')


if __name__ == '__main__':
    main()
