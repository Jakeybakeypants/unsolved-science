import math


SURVIVAL = 1023 / 1024
COMPENSATION = 1 / 128
DENSITY_THRESHOLD = 0.5
COLLAPSE_THRESHOLD = 0.125
BENCHMARK_HORIZON = 512
FOLLOWUP_HORIZON = 10000


def declining_population(population):
    return SURVIVAL * population


def compensating_population(population):
    low_density_growth = COMPENSATION * max(0.0, 1 - population / DENSITY_THRESHOLD)
    return declining_population(population) + population * low_density_growth


def trajectory(update, initial_population, steps):
    values = [initial_population]
    for _ in range(steps):
        values.append(update(values[-1]))
    return values


def rmse(predicted, observed):
    return math.sqrt(math.fsum((p - y) ** 2 for p, y in zip(predicted, observed)) / len(observed))


def first_collapse(values):
    return next((step for step, value in enumerate(values) if value < COLLAPSE_THRESHOLD), None)


def main():
    declining = trajectory(declining_population, 1.0, FOLLOWUP_HORIZON)
    compensating = trajectory(compensating_population, 1.0, FOLLOWUP_HORIZON)
    prefix_gap = max(abs(declining[t] - compensating[t]) for t in range(BENCHMARK_HORIZON + 1))
    assert prefix_gap == 0
    assert min(declining[:BENCHMARK_HORIZON + 1]) > DENSITY_THRESHOLD

    # Fit a decline-only model from two calibration observations, then score the held-out prefix.
    fitted_survival = compensating[1] / compensating[0]
    forecast = trajectory(lambda population: fitted_survival * population, compensating[1], BENCHMARK_HORIZON - 1)[1:]
    observed = compensating[2:BENCHMARK_HORIZON + 1]
    baseline = [compensating[1]] * len(observed)
    forecast_error = rmse(forecast, observed)
    baseline_error = rmse(baseline, observed)
    assert forecast_error == 0 < baseline_error

    equilibrium = DENSITY_THRESHOLD * (1 - (1 - SURVIVAL) / COMPENSATION)
    assert compensating_population(equilibrium) == equilibrium
    # The compensating map is increasing on either side of its density threshold.
    # Starting above the positive fixed point, iterates decrease and stay above it.
    assert SURVIVAL - COMPENSATION > 0
    assert 0 < SURVIVAL < 1
    assert equilibrium > COLLAPSE_THRESHOLD
    assert all(value >= equilibrium for value in compensating)
    predicted_collapse = first_collapse(declining)
    assert predicted_collapse is not None and predicted_collapse > BENCHMARK_HORIZON
    assert first_collapse(compensating) is None
    assert abs(compensating[-1] - equilibrium) < 1e-10

    print(f'Maximum population difference over steps 0-{BENCHMARK_HORIZON}: {prefix_gap:.1f}')
    print(f'Held-out prefix RMSE for the decline-only model: {forecast_error:.6f}')
    print(f'Held-out prefix RMSE for the last-observation baseline: {baseline_error:.6f}')
    print(f'Decline-only forecast first falls below {COLLAPSE_THRESHOLD} at step {predicted_collapse}')
    print(f'Long-run population limits: decline-only = 0, compensating = {equilibrium:.6f}')
    print(f'Populations at step {FOLLOWUP_HORIZON}: decline-only = {declining[-1]:.6f}, compensating = {compensating[-1]:.6f}')


if __name__ == '__main__':
    main()
