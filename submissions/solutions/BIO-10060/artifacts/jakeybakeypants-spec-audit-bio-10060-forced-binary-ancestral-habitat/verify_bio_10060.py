from fractions import Fraction


def main():
    # Synthetic likelihoods, not measurements from fossils or living snakes.
    # Assume independent diagnostic observations and a uniform joint prior.
    states = {
        'burrowing only': (1, 0),
        'aquatic only': (0, 1),
        'both': (1, 1),
        'neither': (0, 0),
    }
    weights = {
        label: Fraction(1, 1 if b else 1000) * Fraction(1, 1 if a else 50)
        for label, (b, a) in states.items()
    }
    binary_total = weights['burrowing only'] + weights['aquatic only']
    full_total = sum(weights.values())
    binary_b = weights['burrowing only'] / binary_total
    full_b = weights['burrowing only'] / full_total
    full_both = weights['both'] / full_total
    assert binary_b > Fraction(95, 100)
    assert full_b < Fraction(2, 100)
    assert full_both > Fraction(97, 100)
    print(f'Restricted model: P(burrowing only | evidence, exactly one trait) = {float(binary_b):.4%}')
    print('Full model, with the same likelihoods and unchanged prior odds between the two exclusive states:')
    for label, weight in weights.items():
        print(f'  P({label} | evidence) = {float(weight / full_total):.4%}')
    print('The restricted result exceeds 95% because it conditions away the most-supported state.')


if __name__ == '__main__':
    main()
