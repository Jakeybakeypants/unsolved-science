from math import exp, pi, sqrt


def rmse(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference)) / len(reference))


def main():
    # Prescribed diameter-squared regression and lumped heating in a hot bath.
    initial_diameter_sq = 1e-6
    evaporation_rate = 2e-7
    initial_temp = 300.0
    bath_temp = 500.0
    heating_time = 1.0
    density = 800.0
    heat_capacity = 2000.0
    times = [i / 20 for i in range(81)]
    reference_diameter_sq = [initial_diameter_sq - evaporation_rate * t for t in times]
    baseline_diameter_sq = [initial_diameter_sq - 0.9 * evaporation_rate * t for t in times]
    candidate_diameter_sq = reference_diameter_sq.copy()
    reference_temp = [bath_temp - (bath_temp - initial_temp) * exp(-t / heating_time) for t in times]
    candidate_temp = [initial_temp for t in times]
    baseline_diameter_error = rmse(baseline_diameter_sq, reference_diameter_sq)
    candidate_diameter_error = rmse(candidate_diameter_sq, reference_diameter_sq)
    candidate_temp_error = rmse(candidate_temp, reference_temp)

    # Evaluate the sensible-energy residual at two seconds after latent cooling.
    midpoint = len(times) // 2
    mass = density * pi * candidate_diameter_sq[midpoint] ** 1.5 / 6
    sensible_power_residual = mass * heat_capacity * (bath_temp - candidate_temp[midpoint]) / heating_time
    final_temp_error = abs(candidate_temp[-1] - reference_temp[-1])
    assert candidate_diameter_error == 0 < baseline_diameter_error
    assert final_temp_error > 190 and candidate_temp_error > 150
    assert sensible_power_residual > 0.07
    print(f'Baseline diameter-squared RMSE: {baseline_diameter_error:.6e} m^2')
    print(f'Candidate diameter-squared RMSE: {candidate_diameter_error:.6e} m^2')
    print(f'Candidate temperature RMSE: {candidate_temp_error:.2f} K')
    print(f'Candidate final temperature error: {final_temp_error:.2f} K')
    print(f'Candidate sensible-energy residual at 2 s: {sensible_power_residual:.6f} W')


if __name__ == '__main__':
    main()
