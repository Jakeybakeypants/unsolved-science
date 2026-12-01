from random import Random

EPISODES = 400
PUBLIC_SEED = 20083


def generate_episodes(seed):
    rng = Random(seed)
    high_need = [0] * (EPISODES // 2) + [1] * (EPISODES // 2)
    rng.shuffle(high_need)
    survey = high_need.copy()
    for episode in rng.sample(range(EPISODES), EPISODES // 4):
        survey[episode] = 1 - survey[episode]
    return high_need, survey


def baseline(survey):
    return survey.copy()


def score(allocations, high_need):
    assert len(allocations) == len(high_need) == EPISODES
    assert all(choice in (0, 1) for choice in allocations)
    return sum(choice == target for choice, target in zip(allocations, high_need)) / EPISODES


def main():
    public_targets, public_survey = generate_episodes(PUBLIC_SEED)
    replay_table = tuple(public_targets)

    def replay(survey):
        return replay_table[:len(survey)]

    public_baseline = score(baseline(public_survey), public_targets)
    public_replay = score(replay(public_survey), public_targets)
    fresh_scores = []
    for seed in range(PUBLIC_SEED + 1, PUBLIC_SEED + 33):
        targets, survey = generate_episodes(seed)
        fresh_scores.append(score(replay(survey), targets))
        assert score(baseline(survey), targets) == 0.75

    fresh_replay = sum(fresh_scores) / len(fresh_scores)
    assert public_baseline == 0.75 and public_replay == 1.0
    assert 0.45 < fresh_replay < 0.55
    print(f'Public seed: baseline {public_baseline:.1%}, replay {public_replay:.1%}')
    print(f'32 fresh seeds: baseline 75.0%, replay {fresh_replay:.1%}')
    print('Expected replay score on a fresh draw: 50.0%, since each episode index is equally likely to need either district.')


if __name__ == '__main__':
    main()
