from random import Random


CASE_COUNT = 4096
INTERVENTION_COUNT = 3


def scenarios(seed):
    rng = Random(seed)
    for _ in range(CASE_COUNT):
        signals = tuple(rng.randrange(2) for _ in range(INTERVENTION_COUNT))
        outcomes = tuple(signal ^ int(rng.randrange(4) == 0) for signal in signals)
        yield signals, outcomes


def score(actions, cases):
    matches = 0
    decisions = 0
    for action, (_, outcome) in zip(actions, cases, strict=True):
        for choice, target in zip(action, outcome, strict=True):
            matches += int(choice == target)
            decisions += 1
    return matches / decisions


def main():
    public_cases = list(scenarios(20594))
    fresh_cases = list(scenarios(20595))

    # Freeze the lookup table before evaluating either scenario set.
    memorized_actions = [outcomes for _, outcomes in public_cases]
    public_score = score(memorized_actions, public_cases)
    fresh_score = score(memorized_actions, fresh_cases)
    public_baseline = score((signals for signals, _ in public_cases), public_cases)
    fresh_baseline = score((signals for signals, _ in fresh_cases), fresh_cases)

    # Enumerate all eight equally likely signal and noise pairs for one choice.
    states = [(signal, signal ^ int(noise == 0)) for signal in range(2) for noise in range(4)]
    expected_baseline = sum(signal == outcome for signal, outcome in states) / len(states)
    expected_lookup = [sum(bit == outcome for _, outcome in states) / len(states) for bit in range(2)]

    print(f'Known fixed seed over {CASE_COUNT} cases: lookup={public_score:.4f}, baseline={public_baseline:.4f}, margin={public_score - public_baseline:+.4f}')
    print(f'Independent seed over {CASE_COUNT} cases: lookup={fresh_score:.4f}, baseline={fresh_baseline:.4f}, margin={fresh_score - fresh_baseline:+.4f}')
    print(f'Exact fresh-case expectations: lookup={expected_lookup[0]:.4f} for either stored bit, baseline={expected_baseline:.4f}')
    assert public_score == 1.0
    assert public_score - public_baseline > 0.20
    assert fresh_baseline - fresh_score > 0.20
    assert expected_lookup == [0.5, 0.5]
    assert expected_baseline == 0.75


if __name__ == '__main__':
    main()
