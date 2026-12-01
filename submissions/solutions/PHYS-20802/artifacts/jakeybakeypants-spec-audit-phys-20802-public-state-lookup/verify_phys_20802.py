from math import exp, sqrt
from random import Random


def tracer_diffusivity(state, barrier_ev):
    temperature_k, vacancy_fraction = state
    jump_length_m = 4e-10
    attempt_rate_hz = 1e13
    boltzmann_ev_per_k = 8.617333262e-5
    jump_rate_hz = attempt_rate_hz * vacancy_fraction * exp(-barrier_ev / (boltzmann_ev_per_k * temperature_k))
    return jump_length_m ** 2 * jump_rate_hz / 6


def reference(state):
    return tracer_diffusivity(state, 0.67)


def baseline(state):
    return tracer_diffusivity(state, 0.65)


def build_candidate(public_examples):
    table = dict(public_examples)

    def predict(state):
        return table.get(state, 0.0)

    return predict


def relative_rmse(predict, states):
    return sqrt(sum((predict(state) / reference(state) - 1.0) ** 2 for state in states) / len(states))


def main():
    grid = [(t, x) for t in range(650, 1001, 5) for x in (0.002, 0.004, 0.008)]
    public = Random(20802).sample(grid, 24)
    public_set = set(public)
    held_out = [state for state in grid if state not in public_set]
    candidate = build_candidate((state, reference(state)) for state in public)
    assert all(candidate(state) == reference(state) for state in public)
    assert all(candidate(state) == 0.0 < reference(state) for state in held_out)
    public_candidate = relative_rmse(candidate, public)
    public_baseline = relative_rmse(baseline, public)
    held_candidate = relative_rmse(candidate, held_out)
    held_baseline = relative_rmse(baseline, held_out)
    assert public_candidate == 0.0 < public_baseline
    assert held_candidate == 1.0 > held_baseline
    print('Constructed benchmark fixture; not a run of the catalog verifier.')
    print(f'Public states: {len(public)}; held-out states: {len(held_out)}')
    print(f'Public relative RMSE: lookup={public_candidate:.2%}, baseline={public_baseline:.2%}')
    print(f'Held-out relative RMSE: lookup={held_candidate:.2%}, baseline={held_baseline:.2%}')
    print('The lookup exactly matches every public target but predicts zero at every held-out state with positive reference diffusivity.')


if __name__ == '__main__':
    main()
