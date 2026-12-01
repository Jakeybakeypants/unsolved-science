from fractions import Fraction
from itertools import product


def measure(exposure_cutoffs, outcome_cutoffs):
    # Independent uniform draws define a binary latent stratum, exposure, and outcome.
    joint_counts = [0] * 4
    intervention_counts = [0, 0]
    total = 2 * 4 * 8
    for stratum, exposure_draw, outcome_draw in product(range(2), range(4), range(8)):
        exposed = int(exposure_draw < exposure_cutoffs[stratum])
        outcome = int(outcome_draw < outcome_cutoffs[stratum][exposed])
        joint_counts[2 * exposed + outcome] += 1
        for exposure in (0, 1):
            # Set exposure while preserving the distribution of both other draws.
            intervention_counts[exposure] += int(outcome_draw < outcome_cutoffs[stratum][exposure])
    joint = tuple(Fraction(count, total) for count in joint_counts)
    intervention_risks = tuple(Fraction(count, total) for count in intervention_counts)
    return joint, intervention_risks


def main():
    joint_a, risks_a = measure((2, 2), ((3, 4), (3, 4)))
    joint_b, risks_b = measure((1, 3), ((2, 1), (6, 5)))
    assert joint_a == joint_b == (Fraction(5, 16), Fraction(3, 16), Fraction(1, 4), Fraction(1, 4))
    observed_difference = joint_a[3] / sum(joint_a[2:]) - joint_a[1] / sum(joint_a[:2])
    effect_a = risks_a[1] - risks_a[0]
    effect_b = risks_b[1] - risks_b[0]
    assert observed_difference == effect_a == Fraction(1, 8)
    assert effect_b == -Fraction(1, 8)
    print('Shared observational probabilities in order (0,0), (0,1), (1,0), (1,1):', ', '.join(map(str, joint_a)))
    print('Maximum absolute difference between observational probabilities:', max(abs(a - b) for a, b in zip(joint_a, joint_b)))
    print('Observed exposed-minus-unexposed risk difference in both models:', observed_difference)
    print('Model A intervention risk difference:', effect_a)
    print('Model B intervention risk difference:', effect_b)
    print('Absolute gap between causal effects:', abs(effect_a - effect_b))


if __name__ == '__main__':
    main()
