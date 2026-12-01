from fractions import Fraction


def unlabeled_density(task):
    diagonal = [Fraction(0), Fraction(0)]
    for basis_state, label, probability in task:
        diagonal[basis_state] += probability
    return tuple(diagonal)


def classification_risk(task, predictions):
    return sum(probability for state, label, probability in task
               if predictions[state] != label)


def main():
    half = Fraction(1, 2)
    task_a = [(0, 0, half), (1, 1, half)]
    task_b = [(0, 1, half), (1, 0, half)]
    tasks = (task_a, task_b)
    density_a, density_b = map(unlabeled_density, tasks)
    assert density_a == density_b == (half, half)
    print(f'Common unlabeled density diagonal: {density_a}')
    for predictions in ((0, 1), (1, 0)):
        risks = tuple(classification_risk(task, predictions) for task in tasks)
        assert set(risks) == {0, 1}
        print(f'Predictions {predictions}: exact risks A={risks[0]}, B={risks[1]}')
    # Randomized classifiers are mixtures of these four prediction rules.
    for predictions in ((0, 0), (0, 1), (1, 0), (1, 1)):
        assert sum(classification_risk(task, predictions) for task in tasks) == 1
    minimax_risk = max(classification_risk(task, (0, 0)) for task in tasks)
    assert minimax_risk == half
    print(f'Exact minimax risk over the two possible targets: {minimax_risk}')


if __name__ == '__main__':
    main()
