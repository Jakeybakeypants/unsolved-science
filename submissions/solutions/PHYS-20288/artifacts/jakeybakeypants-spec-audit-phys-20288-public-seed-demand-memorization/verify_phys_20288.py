"""Reproduce fixed-seed score inflation in a synthetic district heating benchmark."""
from random import Random
from statistics import mean


TEMPERATURES = [step / 8 for step in range(-64, 64)]
LOAD_SHOCK_KW = 8
PUBLIC_SEED = 20288


def weather_baseline(temperature):
    return 12 * (18 - temperature)


def simulated_loads(seed):
    rng = Random(seed)
    return [
        weather_baseline(temperature) + rng.choice((-LOAD_SHOCK_KW, LOAD_SHOCK_KW))
        for temperature in TEMPERATURES
    ]


def mse(predictions, loads):
    return mean((prediction - load) ** 2 for prediction, load in zip(predictions, loads, strict=True))


def main():
    baseline = [weather_baseline(temperature) for temperature in TEMPERATURES]
    public_loads = simulated_loads(PUBLIC_SEED)
    lookup = dict(zip(TEMPERATURES, public_loads, strict=True))
    predictions = [lookup[temperature] for temperature in TEMPERATURES]

    # Both load outcomes are equally likely at every temperature on a fresh draw.
    fresh_low = [load - LOAD_SHOCK_KW for load in baseline]
    fresh_high = [load + LOAD_SHOCK_KW for load in baseline]
    baseline_expected = mean((mse(baseline, fresh_low), mse(baseline, fresh_high)))
    lookup_expected = mean((mse(predictions, fresh_low), mse(predictions, fresh_high)))

    baseline_public = mse(baseline, public_loads)
    lookup_public = mse(predictions, public_loads)
    fresh_scores = [mse(predictions, simulated_loads(seed)) for seed in range(1, 129)]
    print(f'Public-seed MSE in kW^2: baseline={baseline_public:.0f}, lookup={lookup_public:.0f}')
    print(f'Exact fresh-draw expected MSE in kW^2: baseline={baseline_expected:.0f}, lookup={lookup_expected:.0f}')
    print(f'Lookup mean MSE over 128 fresh seeds in kW^2: {mean(fresh_scores):.2f}')
    print(f'Fresh-draw penalty: {lookup_expected / baseline_expected:.1f}x baseline MSE')
    assert lookup_public == 0 < baseline_public == 64
    assert lookup_expected == 128 == 2 * baseline_expected


if __name__ == '__main__':
    main()
