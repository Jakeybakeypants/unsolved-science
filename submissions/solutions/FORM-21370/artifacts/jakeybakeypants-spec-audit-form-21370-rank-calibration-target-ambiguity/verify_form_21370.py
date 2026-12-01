from fractions import Fraction
from itertools import combinations


def kendall_tau_without_ties(observed, predicted):
    pairs = list(combinations(range(len(observed)), 2))
    products = [(observed[i] - observed[j]) * (predicted[i] - predicted[j])
                for i, j in pairs]
    assert products and all(product != 0 for product in products)
    concordant = sum(product > 0 for product in products)
    discordant = len(pairs) - concordant
    return Fraction(concordant - discordant, len(pairs))


def mean_absolute_error(observed, predicted):
    total_error = sum(abs(reference - prediction)
                      for reference, prediction in zip(observed, predicted, strict=True))
    return Fraction(total_error, len(observed))


def main():
    observed = tuple(range(1, 9))
    reference_predictions = observed
    offset = 1000
    shifted_predictions = tuple(value + offset for value in reference_predictions)

    print('Synthetic affinity scores with eight distinct reference values')
    for label, predictions in [('Reference', reference_predictions),
                               ('Shifted', shifted_predictions)]:
        tau = kendall_tau_without_ties(observed, predictions)
        error = mean_absolute_error(observed, predictions)
        print(f'{label} predictions: exact Kendall tau = {tau}, exact MAE = {error}')

    assert kendall_tau_without_ties(observed, reference_predictions) == 1
    assert kendall_tau_without_ties(observed, shifted_predictions) == 1
    assert mean_absolute_error(observed, reference_predictions) == 0
    assert mean_absolute_error(observed, shifted_predictions) == offset
    print('All 28 pairwise orderings are preserved while every prediction is wrong by 1000 score units.')
    print('The same construction works for any positive integer offset.')


if __name__ == '__main__':
    main()
