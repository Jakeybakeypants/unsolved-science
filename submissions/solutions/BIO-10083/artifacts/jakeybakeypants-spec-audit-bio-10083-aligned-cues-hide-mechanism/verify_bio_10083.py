from fractions import Fraction
from math import log


def p_right(cue):
    return Fraction(9 if cue == 1 else 1, 10)


def likelihood(probabilities, choices):
    result = Fraction(1)
    for probability, choice in zip(probabilities, choices):
        result *= probability if choice == 1 else 1 - probability
    return result


def main():
    # Cue A is the homeward sign from path integration; cue B is the landmark sign.
    # Each tuple contains the two cue signs and the observed initial heading sign.
    aligned = [(1, 1, 1)] * 18 + [(1, 1, -1)] * 2
    aligned += [(-1, -1, -1)] * 18 + [(-1, -1, 1)] * 2
    predictions_a = [p_right(a) for a, b, choice in aligned]
    predictions_b = [p_right(b) for a, b, choice in aligned]
    choices = [choice for a, b, choice in aligned]
    assert predictions_a == predictions_b
    fit_a = likelihood(predictions_a, choices)
    fit_b = likelihood(predictions_b, choices)
    assert fit_a == fit_b > 0
    correct = sum(a == choice for a, b, choice in aligned)
    print(f'Aligned trials: both models predict the observed heading on {correct}/{len(aligned)} trials by choosing their most probable direction.')
    print(f'Aligned trials: both mean negative log likelihoods are {-log(float(fit_a)) / len(aligned):.6f} nats per trial.')
    print('Aligned trials: full joint total variation = 0 under independent trial noise, for any number of trials.')
    conflict_a, conflict_b = 1, -1
    pa, pb = p_right(conflict_a), p_right(conflict_b)
    tv = abs(pa - pb)
    assert tv == Fraction(4, 5)
    print(f'Conflict trial: P(right) is {float(pa):.2f} for path integration and {float(pb):.2f} for landmark following; total variation = {float(tv):.2f}.')
    assert p_right(-conflict_a) == 1 - pa and p_right(-conflict_b) == 1 - pb


if __name__ == '__main__':
    main()
