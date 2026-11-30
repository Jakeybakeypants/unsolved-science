from random import Random
from statistics import fmean

TRIALS = 8192
PUBLIC_SEED = 10095
HELD_OUT_SEED = 10096


def generate_outcomes(seed, probabilities):
    rng = Random(seed)
    return tuple(int(rng.random() < p) for p in probabilities)


def brier_score(predictions, outcomes):
    return fmean((p - y) ** 2 for p, y in zip(predictions, outcomes, strict=True))


def main():
    probabilities = (0.25, 0.75) * (TRIALS // 2)
    public_outcomes = generate_outcomes(PUBLIC_SEED, probabilities)
    held_out_outcomes = generate_outcomes(HELD_OUT_SEED, probabilities)
    replay_predictions = public_outcomes

    public_baseline = brier_score(probabilities, public_outcomes)
    public_replay = brier_score(replay_predictions, public_outcomes)
    held_out_baseline = brier_score(probabilities, held_out_outcomes)
    held_out_replay = brier_score(replay_predictions, held_out_outcomes)

    expected_baseline = fmean(p * (1 - p) for p in probabilities)
    expected_replay = fmean(
        (1 - p) if prediction else p
        for p, prediction in zip(probabilities, replay_predictions, strict=True)
    )

    print(f'Trials per evaluation = {TRIALS}. Lower Brier score is better.')
    print(f'Public seed: baseline={public_baseline:.6f}, replay={public_replay:.6f}')
    print(f'Held-out seed: baseline={held_out_baseline:.6f}, replay={held_out_replay:.6f}')
    print(f'Expected fresh-draw scores for this replay table: baseline={expected_baseline:.6f}, replay={expected_replay:.6f}')

    assert public_replay == 0.0 < public_baseline
    assert held_out_replay > held_out_baseline + 0.10
    assert expected_replay >= 0.25 > expected_baseline


if __name__ == '__main__':
    main()
