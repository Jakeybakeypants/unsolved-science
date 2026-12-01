from itertools import product


def burdens(action_a, action_b, coupling):
    interaction = coupling * action_a * action_b
    return (10 - 2 * action_a + interaction,
            10 - 2 * action_b + interaction)


def mixed_difference(coupling):
    baseline = burdens(0, 0, coupling)
    only_a = burdens(1, 0, coupling)
    only_b = burdens(0, 1, coupling)
    joint = burdens(1, 1, coupling)
    return tuple(j - a - b + z for j, a, b, z in zip(joint, only_a, only_b, baseline))


def main():
    actions = tuple(product((0, 1), repeat=2))
    isolated_cases = {(0, 0): (10, 10), (1, 0): (8, 10), (0, 1): (10, 8)}
    score = lambda action, coupling: sum(burdens(*action, coupling))
    for coupling in (-3, 3):
        assert all(burdens(*action, coupling) == expected for action, expected in isolated_cases.items())
        assert mixed_difference(coupling) == (coupling, coupling)
        scores = {action: score(action, coupling) for action in actions}
        joint = (1, 1)
        if coupling < 0:
            assert scores[joint] < min(scores[action] for action in isolated_cases)
        else:
            assert scores[joint] > max(scores[action] for action in isolated_cases)
        print(f'Coupling {coupling:+d}, isolated error 0, mixed difference {mixed_difference(coupling)}, scores {scores}')
    print('Action order (0,0), (0,1), (1,0), (1,1). Lower burden is better.')
    print('Both models have nonzero coupling and agree on every isolated case. The joint action moves from uniquely best to uniquely worst.')


if __name__ == '__main__':
    main()
