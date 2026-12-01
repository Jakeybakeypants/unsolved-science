from fractions import Fraction
from itertools import product


def accuracy(predictions, labels):
    return Fraction(sum(prediction == label for prediction, label in zip(predictions, labels, strict=True)), len(labels))


def rule_a(x, regime):
    return x % 2


def rule_b(x, regime):
    return (x % 2) ^ regime


def predictions(rule, inputs):
    return tuple(rule(x, regime) for x, regime in inputs)


def main():
    observed_inputs = tuple((x, 0) for x in range(8))
    evaluation_inputs = tuple((x, 1) for x in range(8))
    observed_labels = predictions(rule_a, observed_inputs)
    assert observed_labels == predictions(rule_b, observed_inputs)
    assert sum(observed_labels) == 4
    observed_scores = tuple(accuracy(predictions(rule, observed_inputs), observed_labels) for rule in (rule_a, rule_b))
    assert observed_scores == (Fraction(1), Fraction(1))

    world_a = predictions(rule_a, evaluation_inputs)
    world_b = predictions(rule_b, evaluation_inputs)
    assert sum(world_a) == sum(world_b) == 4
    assert all(a != b for a, b in zip(world_a, world_b, strict=True))
    score_a = accuracy(world_a, world_a)
    score_b = accuracy(world_a, world_b)
    assert (score_a, score_b) == (Fraction(1), Fraction(0))

    best_guarantee = max(
        min(accuracy(candidate, world_a), accuracy(candidate, world_b))
        for candidate in product((0, 1), repeat=len(evaluation_inputs))
    )
    assert best_guarantee == Fraction(1, 2)
    print(f'Exact observed accuracy for both rules: {observed_scores[0]} (8/8 each)')
    print(f'Rule A evaluation accuracy: {score_a} in world A, {score_b} in world B')
    print(f'Evaluation class balance: {sum(world_a)}/8 positives in both worlds')
    print(f'Best worst-case evaluation accuracy across all 256 prediction vectors: {best_guarantee}')


if __name__ == '__main__':
    main()
