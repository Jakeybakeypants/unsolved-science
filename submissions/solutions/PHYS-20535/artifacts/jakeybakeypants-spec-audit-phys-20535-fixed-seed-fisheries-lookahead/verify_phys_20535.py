from random import Random


def make_cases(first_id, seed):
    # Each survey points to the threatened reach in 75% of cases.
    outcomes = ([(0, 0)] * 96 + [(0, 1)] * 32
                + [(1, 0)] * 32 + [(1, 1)] * 96)
    Random(seed).shuffle(outcomes)
    return [(first_id + index, survey, threatened)
            for index, (survey, threatened) in enumerate(outcomes)]


def mean_survivors(cases, policy):
    # Allocate one protection action per episode before scoring any outcomes.
    actions = [policy(episode_id, survey) for episode_id, survey, _ in cases]
    assert all(action in (0, 1) for action in actions)
    # Each reach starts with 100 adults. Only the threatened reach can lose fish.
    return sum(100 + 100 * (action == threatened)
               for action, (_, _, threatened) in zip(actions, cases)) / len(cases)


def survey_policy(episode_id, survey):
    return survey


def main():
    public_cases = make_cases(0, 20535)
    held_out_cases = make_cases(len(public_cases), 420535)
    public_outcomes = {episode_id: threatened
                       for episode_id, _, threatened in public_cases}

    def lookup_policy(episode_id, survey):
        return public_outcomes.get(episode_id, survey)

    # Enumerate all deterministic policies based solely on the binary survey.
    # Randomizing between actions cannot improve their maximum expected score.
    survey_only_max = max(
        mean_survivors(public_cases, lambda _, survey: actions[survey])
        for actions in ((0, 0), (0, 1), (1, 0), (1, 1))
    )
    assert survey_only_max == 175
    print(f'Best survey-only mean: {survey_only_max:.1f} adult survivors')

    gaps = []
    for label, cases in (('Public fixed seed', public_cases),
                         ('Held-out seed with fresh IDs', held_out_cases)):
        baseline = mean_survivors(cases, survey_policy)
        lookup = mean_survivors(cases, lookup_policy)
        gap = lookup - baseline
        gaps.append(gap)
        print(f'{label} ({len(cases)} episodes): baseline={baseline:.1f}, '
              f'lookup={lookup:.1f}, gain={gap:+.1f} adult survivors per episode')
    assert gaps == [25, 0]


if __name__ == '__main__':
    main()
