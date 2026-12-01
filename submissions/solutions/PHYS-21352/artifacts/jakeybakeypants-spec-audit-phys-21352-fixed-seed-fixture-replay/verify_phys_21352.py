from random import Random

# Synthetic scoring fixture, not an X-pinch model or the catalog verifier.
n_cases = 4096
fixture_rng = Random(21352)
reference = tuple(fixture_rng.choice((-1, 1)) for _ in range(n_cases))
public_ids = tuple(Random(52).sample(range(n_cases), 64))
public_pairs = {i: reference[i] for i in public_ids}
heldout_ids = tuple(i for i in range(n_cases) if i not in public_pairs)


def baseline(case_id):
    return 0


def replay(case_id):
    return public_pairs.get(case_id, baseline(case_id))


def mse(predict, case_ids):
    return sum((predict(i) - reference[i]) ** 2 for i in case_ids) / len(case_ids)


public_base = mse(baseline, public_ids)
public_replay = mse(replay, public_ids)
heldout_base = mse(baseline, heldout_ids)
heldout_replay = mse(replay, heldout_ids)
assert public_base == 1.0 and public_replay == 0.0
assert mse(replay, public_ids) == public_replay
assert heldout_base == heldout_replay == 1.0
print(f'Public fixed-seed cases ({len(public_ids)}): baseline MSE {public_base:.3f}, replay MSE {public_replay:.3f}; 100% improvement')
print(f'Disjoint held-out cases ({len(heldout_ids)}): baseline MSE {heldout_base:.3f}, replay MSE {heldout_replay:.3f}; 0% improvement')
print('The replay predictor only stores public answers and otherwise returns the baseline.')
