from itertools import product


def independent_review(disclosed, imbalance):
    return imbalance


def disclosure_cures(disclosed, imbalance):
    return imbalance * (1 - disclosed)


def accuracy(rule, cases):
    return sum(rule(d, s) == label for d, s, label in cases) / len(cases)


def main():
    # D is compliant pre-contractual disclosure; S is a substantive
    # imbalance indicator, not an adjudicated finding of unfairness.
    # Synthetic labels on the review slice are shared by both hypotheses.
    review = [(d, s, s) for d, s in product((0, 1), repeat=2)
              if (d, s) != (1, 1) for _ in range(100)]
    reviewed_cells = {(d, s) for d, s, _ in review}
    target = list(product((0, 1), repeat=2))
    missing = [cell for cell in target if cell not in reviewed_cells]
    scores = [accuracy(rule, review) for rule in (independent_review, disclosure_cures)]
    disagreements = [cell for cell in target if independent_review(*cell) != disclosure_cures(*cell)]
    rates = [sum(rule(*cell) for cell in target) / len(target)
             for rule in (independent_review, disclosure_cures)]
    assert scores == [1.0, 1.0]
    assert missing == disagreements == [(1, 1)]
    assert rates == [0.5, 0.25]
    print(f'Synthetic review: {len(review)} cases, {len(reviewed_cells)}/{len(target)} fact cells covered')
    print(f'Review accuracy: independent review {scores[0]:.0%}; disclosure cures {scores[1]:.0%}')
    print(f'Disclosed imbalance: opposite classifications; disagreement {len(disagreements) / len(missing):.0%}')
    print(f'Uniform four-cell target: disagreement {len(disagreements) / len(target):.0%}; unfairness rates {rates[0]:.0%} versus {rates[1]:.0%}')


if __name__ == '__main__':
    main()
