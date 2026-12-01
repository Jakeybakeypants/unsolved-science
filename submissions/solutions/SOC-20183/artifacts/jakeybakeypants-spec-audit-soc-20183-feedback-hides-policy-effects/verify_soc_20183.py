from fractions import Fraction


def simulate(initial_state, persistence, policy_effect, policy, steps):
    state = initial_state
    records = []
    for _ in range(steps):
        action = policy(state)
        next_state = persistence * state + policy_effect * action
        records.append((state, action, next_state))
        state = next_state
    return records


def main():
    models = ((Fraction(1, 4), Fraction(1, 4)),
              (Fraction(3, 4), Fraction(-1, 4)))
    max_error = Fraction(0)
    observations = 0
    for initial in map(Fraction, (-2, -1, 0, 1, 2)):
        first, second = (simulate(initial, *model, lambda state: state, 12)
                         for model in models)
        for observed, predicted in zip(first, second, strict=True):
            max_error = max(max_error, *(abs(a - b) for a, b in zip(observed, predicted, strict=True)))
            observations += 1
    assert max_error == 0
    print(f'Historical feedback: {observations} transitions, maximum error across state, action and next state = {max_error}')

    effects = []
    for persistence, policy_effect in models:
        enabled = simulate(Fraction(0), persistence, policy_effect, lambda state: Fraction(1), 12)
        baseline = simulate(Fraction(0), persistence, policy_effect, lambda state: Fraction(0), 12)
        effects.append((enabled[0][2] - baseline[0][2], enabled[-1][2] - baseline[-1][2]))
    assert effects[0][0] == Fraction(1, 4)
    assert effects[1][0] == Fraction(-1, 4)
    assert effects[0][1] > 0 > effects[1][1]
    for label, (one_step, twelve_steps) in zip(('A', 'B'), effects, strict=True):
        print(f'Model {label}, intervention contrast (action fixed at 1 versus 0): step 1 = {one_step}, step 12 = {float(twelve_steps):+.6f}')
    print(f'Disagreement at step 12 = {float(effects[0][1] - effects[1][1]):.6f}')


if __name__ == '__main__':
    main()
