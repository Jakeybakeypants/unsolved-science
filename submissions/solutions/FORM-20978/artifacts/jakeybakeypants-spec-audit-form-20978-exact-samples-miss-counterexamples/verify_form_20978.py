from fractions import Fraction


def quadratic_factor_product(nodes):
    coefficients = [Fraction(1)]
    for node in nodes:
        expanded = [Fraction(0)] * (len(coefficients) + 1)
        for degree, coefficient in enumerate(coefficients):
            expanded[degree] -= node * coefficient
            expanded[degree + 1] += coefficient
        coefficients = expanded
    return coefficients


def polynomial_value(coefficients, x):
    value = Fraction(0)
    for coefficient in reversed(coefficients):
        value = value * x + coefficient
    return value


def normalized_half_integral(coefficients):
    # I^(1/2)(t^k)(x) / I^(1/2)(1)(x) = r_k * x^k.
    # The beta integral gives r_0 = 1 and r_k = r_(k-1) * 2k/(2k+1).
    ratio = Fraction(1)
    result = []
    for degree, coefficient in enumerate(coefficients):
        if degree:
            ratio *= Fraction(2 * degree, 2 * degree + 1)
        result.append(coefficient * ratio)
    return result


def main():
    nodes = tuple(Fraction(k, 9) for k in range(1, 9))
    witness = Fraction(1)
    residual = quadratic_factor_product(nodes)
    scale = polynomial_value(residual, witness)
    assert scale != 0
    ratios = normalized_half_integral([Fraction(1)] * len(residual))
    # Invert the diagonal monomial multipliers to construct the input p.
    perturbation = [coefficient / (scale * ratio)
                    for coefficient, ratio in zip(residual, ratios, strict=True)]
    candidate_input = perturbation.copy()
    candidate_input[0] += 1
    normalized_output = normalized_half_integral(candidate_input)
    samples = [polynomial_value(normalized_output, x) for x in nodes]
    held_out = polynomial_value(normalized_output, witness)
    assert samples == [Fraction(1)] * len(nodes)
    assert held_out == 2
    print(f'Exact checkpoint matches: {len(nodes)}/{len(nodes)}')
    print(f'Polynomial input degree: {len(candidate_input) - 1}')
    print(f'Held-out x={witness}: normalized reference=1, candidate={held_out}')
    print(f'Exact relative error at held-out point: {held_out - 1} (100%)')


if __name__ == '__main__':
    main()
