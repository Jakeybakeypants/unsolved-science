from math import exp, isclose


# Memoryless Arrhenius kinetics at fixed reactant activity.
def rate(temperature):
    return exp(-10000.0 / temperature)


def main():
    cold, hot = 450.0, 550.0
    mean_temperature = (cold + hot) / 2.0
    driven_rate = (rate(cold) + rate(hot)) / 2.0
    mean_temperature_reference = rate(mean_temperature)
    quasistatic_reference = (rate(cold) + rate(hot)) / 2.0
    best_static_reference = rate(hot)

    mean_temperature_ratio = driven_rate / mean_temperature_reference
    quasistatic_ratio = driven_rate / quasistatic_reference
    best_static_ratio = driven_rate / best_static_reference

    assert mean_temperature_ratio > 3.0
    assert isclose(quasistatic_ratio, 1.0, rel_tol=1e-12)
    assert 0.50 < best_static_ratio < 0.52

    print(f'Driven / static at mean temperature: {mean_temperature_ratio:.6f}x')
    print(f'Driven / dwell-weighted static rates: {quasistatic_ratio:.6f}x')
    print(f'Driven / best static within 450-550 K: {best_static_ratio:.6f}x')
    print('At fixed dwell fractions, the model predicts the same average at every driving frequency.')


if __name__ == '__main__':
    main()
