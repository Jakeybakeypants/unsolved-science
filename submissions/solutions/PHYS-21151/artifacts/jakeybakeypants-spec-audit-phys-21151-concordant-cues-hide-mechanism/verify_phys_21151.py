from random import Random
from statistics import mean


def angular_error(predicted, target):
    return abs((predicted - target + 180) % 360 - 180)


def controller_a(cue_a, cue_b):
    return cue_a


def controller_b(cue_a, cue_b):
    return cue_b


def run(seed, conflict, n=2048):
    rng = Random(seed)
    predictions_a, predictions_b = [], []
    errors_a, errors_b, errors_baseline = [], [], []
    for _ in range(n):
        home = rng.randrange(360)
        shared_offset = rng.randint(-5, 5)
        incoming = (home + rng.choice((-1, 1)) * rng.randint(30, 60)) % 360
        cue_a = (home + shared_offset) % 360
        cue_b = (home + shared_offset + conflict) % 360
        a = controller_a(cue_a, cue_b)
        b = controller_b(cue_a, cue_b)
        predictions_a.append(a)
        predictions_b.append(b)
        errors_a.append(angular_error(a, home))
        errors_b.append(angular_error(b, home))
        errors_baseline.append(angular_error(incoming, home))
    disagreements = [angular_error(a, b) for a, b in zip(predictions_a, predictions_b)]
    if conflict == 0:
        assert predictions_a == predictions_b
        assert max(errors_a) <= 5 < min(errors_baseline)
    else:
        assert min(disagreements) == max(disagreements) == 90
        assert max(errors_a) <= 5 < max(errors_baseline) < min(errors_b)
    print(f'Seed {seed}, cue B rotation {conflict} deg, n={n}')
    print(f'  Mean absolute home-bearing error: A={mean(errors_a):.3f}, B={mean(errors_b):.3f}, persistence={mean(errors_baseline):.3f} deg')
    print(f'  Identical predictions: {disagreements.count(0)}/{n}; mean heading disagreement: {mean(disagreements):.3f} deg')


if __name__ == '__main__':
    print('Synthetic benchmark allowed by the written criterion, not a test of the pending adapter.')
    run(21151, 0)
    run(917, 0)
    run(917, 90)
