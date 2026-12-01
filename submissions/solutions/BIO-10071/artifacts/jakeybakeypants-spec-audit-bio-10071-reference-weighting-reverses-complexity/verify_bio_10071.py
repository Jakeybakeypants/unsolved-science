from fractions import Fraction
from statistics import mean


def main():
    # Synthetic scores, not measurements of real annelids.
    focal = [9, 10, 11]
    reference = {
        'A': [3, 4, 5, 5, 6, 7] * 2,
        'B': [4, 5, 6] * 4,
        'C': [13, 15],
        'D': [14, 16],
        'E': [14, 16],
        'F': [15, 17],
    }
    score = Fraction(mean(focal))
    pooled = mean(Fraction(x) for values in reference.values() for x in values)
    species = mean(mean(map(Fraction, values)) for values in reference.values())
    assert (score, pooled, species) == (10, Fraction(15, 2), Fraction(35, 3))
    assert pooled < score < species
    print(f'Fixed synthetic dataset: focal mean = {score}; {len(reference)} reference species; {sum(map(len, reference.values()))} reference specimens')
    for label, baseline in [('Equal weight per specimen', pooled), ('Equal weight per species', species)]:
        delta = score - baseline
        print(f'{label}: baseline={float(baseline):.4f}, focal-minus-baseline={float(delta):+.4f}, relative difference={float(100 * delta / baseline):+.2f}%')
    print('Changing only the reference weighting reverses the sign of the contrast.')


if __name__ == '__main__':
    main()
