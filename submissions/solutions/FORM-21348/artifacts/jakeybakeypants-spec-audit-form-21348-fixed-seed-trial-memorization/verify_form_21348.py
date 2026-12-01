from random import Random


def make_trials(seed, first_id):
    rng = Random(seed)
    labels = [0, 1] * 128
    rng.shuffle(labels)
    flipped = set(rng.sample(range(len(labels)), 64))
    return [(first_id + i, label ^ int(i in flipped), label)
            for i, label in enumerate(labels)]


def correct_count(trials, policy):
    return sum(policy(trial_id, cue) == label for trial_id, cue, label in trials)


def main():
    public = make_trials(21348, 0)
    held_out = make_trials(21349, 256)
    answers = {trial_id: label for trial_id, _, label in public}
    assert answers.keys().isdisjoint(trial_id for trial_id, _, _ in held_out)

    def cue_baseline(trial_id, cue):
        return cue

    def memorizer(trial_id, cue):
        return answers.get(trial_id, 0)

    public_scores = tuple(correct_count(public, policy) for policy in (cue_baseline, memorizer))
    held_out_scores = tuple(correct_count(held_out, policy) for policy in (cue_baseline, memorizer))
    assert public_scores == (192, 256)
    assert held_out_scores == (192, 128)
    for name, trials, scores in [('public fixed seed', public, public_scores),
                                  ('disjoint held-out seed', held_out, held_out_scores)]:
        baseline, lookup = scores
        n = len(trials)
        print(f'{name}: cue baseline {baseline}/{n} ({baseline/n:.1%}), '
              f'ID lookup {lookup}/{n} ({lookup/n:.1%}), '
              f'gap {100*(lookup-baseline)/n:+.1f} percentage points')


if __name__ == '__main__':
    main()
