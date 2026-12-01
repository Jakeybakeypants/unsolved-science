from statistics import mean


def front(step, direction, steps_per_patch):
    return {direction * distance for distance in range(step // steps_per_patch + 1)}


def arrival(trajectory, patch):
    return next((step for step, occupied in enumerate(trajectory) if patch in occupied), None)


def main():
    horizon = 12
    reference = [front(step, 1, 1) for step in range(horizon + 1)]
    baseline = [front(step, 1, 2) for step in range(horizon + 1)]
    reversed_front = [front(step, -1, 1) for step in range(horizon + 1)]
    scores = {}
    for label, candidate in [('baseline', baseline), ('reversed front', reversed_front)]:
        pairs = list(zip(reference[1:], candidate[1:], strict=True))
        count_mae = mean(abs(len(expected) - len(predicted)) for expected, predicted in pairs)
        spatial_error = mean(len(expected ^ predicted) for expected, predicted in pairs)
        scores[label] = count_mae, spatial_error
        print(f'{label}: occupied-count MAE = {count_mae:.1f}, mean mislabeled patches = {spatial_error:.1f}')

    target = 6
    arrivals = tuple(arrival(trajectory, target) for trajectory in (reference, baseline, reversed_front))
    print(f'First arrival at patch +{target} for reference, baseline, and reversed front: {arrivals}')
    print(f'None means no arrival by step {horizon}.')
    assert scores['baseline'] == (3.5, 3.5)
    assert scores['reversed front'] == (0.0, 13.0)
    assert arrivals == (6, 12, None)
    assert scores['reversed front'][0] < scores['baseline'][0]
    assert scores['reversed front'][1] > scores['baseline'][1]


if __name__ == '__main__':
    main()
