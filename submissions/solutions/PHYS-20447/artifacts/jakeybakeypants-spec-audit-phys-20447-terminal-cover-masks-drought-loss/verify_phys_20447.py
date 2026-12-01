from random import Random

# Synthetic rangeland benchmark: perennial cover in percentage points.
# A drought has two annual observations, followed by a recovery observation.
# The same severity draw is used for all policies in each trial.

def trajectories(severity):
    terminal = 78 - severity // 2
    return (
        (60, 48 - severity, 47 - severity, terminal),
        (60, 41 - severity, 40 - severity, terminal + 10),
        (60, 55 - severity, 53 - severity, terminal + 10),
    )


def sustained_low_cover(path):
    return path[1] < 30 and path[2] < 30


def compare(label, severities):
    trials = [trajectories(s) for s in severities]
    assert all(0 <= x <= 100 for trial in trials for path in trial for x in path)
    assert all(fragile[-1] == buffered[-1] for _, fragile, buffered in trials)
    n = len(trials)
    names = ('public baseline', 'fragile policy', 'buffered policy')
    totals = [sum(trial[i][-1] for trial in trials) for i in range(3)]
    losses = [sum(sustained_low_cover(trial[i]) for trial in trials) for i in range(3)]
    print(f'{label}: {n} paired trials')
    for i, name in enumerate(names):
        print(f'  {name}: mean final cover={totals[i] / n:.2f}%, sustained low cover={losses[i]}/{n} ({losses[i] / n:.2%})')
    assert totals[1] - totals[0] == totals[2] - totals[0] == 10 * n
    assert losses[1] > losses[0] > losses[2]
    print('  Both policies beat baseline by 10 cover points on every trial.')
    print('  The fragile policy loses to baseline on sustained low cover.')
    return losses


assert compare('Exact uniform severity distribution', range(20)) == [1, 8, 0]
rng = Random(20447)
compare('Fixed-seed sample', [rng.randrange(20) for _ in range(4096)])
print('Exact excess sustained-low-cover risk for fragile policy: 35 percentage points (8-fold baseline risk).')