from random import Random


def make_storms(seed):
    rng = Random(seed)
    return [tuple(rng.randint(1, 100) for _ in range(16)) for _ in range(64)]


def route(rainfall, runoff_coefficient):
    flow = 0.0
    hydrograph = []
    for rain in rainfall:
        flow = 0.5 * flow + runoff_coefficient * rain
        hydrograph.append(flow)
    return tuple(hydrograph)


def mse(storms, predict):
    squared_errors = []
    for storm in storms:
        truth = route(storm, 0.5)
        prediction = predict(storm)
        assert len(prediction) == len(truth)
        squared_errors.extend((observed - predicted) ** 2 for observed, predicted in zip(truth, prediction))
    return sum(squared_errors) / len(squared_errors)


def main():
    public_storms = make_storms(20512)
    unseen_storms = make_storms(20513)
    assert len(set(public_storms)) == len(public_storms)
    assert len(set(unseen_storms)) == len(unseen_storms)
    assert set(public_storms).isdisjoint(unseen_storms)

    cached_outputs = {storm: route(storm, 0.5) for storm in public_storms}

    def memorizer(storm):
        return cached_outputs.get(storm, (0.0,) * len(storm))

    def baseline(storm):
        return route(storm, 0.375)

    public_baseline = mse(public_storms, baseline)
    public_candidate = mse(public_storms, memorizer)
    unseen_baseline = mse(unseen_storms, baseline)
    unseen_candidate = mse(unseen_storms, memorizer)
    assert public_candidate == 0.0 < public_baseline
    assert unseen_baseline > 0.0
    ratio = unseen_candidate / unseen_baseline
    assert abs(ratio - 16.0) < 1e-12

    print('Illustrative rainfall-runoff benchmark using 64 storms per split')
    print(f'Public seed MSE: baseline={public_baseline:.6f}, lookup={public_candidate:.6f}')
    print(f'Unseen seed MSE: baseline={unseen_baseline:.6f}, lookup={unseen_candidate:.6f}')
    print(f'Lookup reduces public MSE by 100% and has {ratio:.2f} times the baseline MSE on unseen storms.')


main()
