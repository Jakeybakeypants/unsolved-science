from math import sqrt
from random import Random
from statistics import mean, variance


def main():
    rng = Random(20206)
    participants_per_arm = 200
    shift = 1.0
    arms = [0] * participants_per_arm + [1] * participants_per_arm
    rng.shuffle(arms)
    rows = []
    true_gain = []
    true_response_shift = []
    for arm in arms:
        baseline = rng.gauss(0.0, 1.0)
        drift = rng.gauss(0.0, 0.5)
        pre = tuple(baseline + rng.gauss(0.0, 0.5) for _ in range(3))
        post_noise = tuple(rng.gauss(0.0, 0.5) for _ in range(3))
        latent_gain = arm * shift
        reporting_shift = arm * shift
        post_gain = tuple((baseline + drift + latent_gain) + noise for noise in post_noise)
        post_shift = tuple((baseline + drift + reporting_shift) + noise for noise in post_noise)
        rows.append((arm, pre, post_gain, post_shift))
        true_gain.append(latent_gain if arm else 0.0)
        true_response_shift.append(0.0)

    max_item_difference = max(abs(a - b) for _, _, gain, shifted in rows for a, b in zip(gain, shifted))
    scores = []
    for post_column in (2, 3):
        control = [mean(row[post_column]) - mean(row[1]) for row in rows if row[0] == 0]
        treated = [mean(row[post_column]) - mean(row[1]) for row in rows if row[0] == 1]
        effect = mean(treated) - mean(control)
        standard_error = sqrt(variance(treated) / len(treated) + variance(control) / len(control))
        scores.append((effect, effect / standard_error))

    latent_effect_gain = sum(true_gain) / participants_per_arm
    latent_effect_shift = sum(true_response_shift) / participants_per_arm
    assert max_item_difference == 0.0
    assert scores[0] == scores[1]
    assert scores[0][1] > 8.0
    assert latent_effect_gain - latent_effect_shift == shift
    print(f'Maximum difference across {len(rows) * 3} matched follow-up item values: {max_item_difference:.6f}')
    print(f'Observed treatment-control difference in change, both worlds: {scores[0][0]:.6f}')
    print(f'Observed Welch t statistic, both worlds: {scores[0][1]:.3f}')
    print(f'True latent treatment effects: {latent_effect_gain:.1f} (well-being gain), {latent_effect_shift:.1f} (reporting shift)')


if __name__ == '__main__':
    main()
