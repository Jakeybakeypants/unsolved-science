from fractions import Fraction
from random import Random
from statistics import mean

# One unchanged skew slab and one proportional reference load pattern.
# Use the actual collapse pressure as the pressure unit. Scaling the
# reference pressure by s changes the collapse multiplier to 1/s.

def reference(s):
    return Fraction(1, s)


def baseline(s):
    return Fraction(27, 25) * reference(s)


def mean_relative_error(predict, cases):
    return mean(abs(predict(s) / reference(s) - 1) for s in cases)


def main():
    scales = list(range(2, 130))
    public = Random(20248).sample(scales, 16)
    # Model a released or locally inspectable fixed suite with cached answers.
    cached = {s: reference(s) for s in public}
    unseen = [s for s in scales if s not in cached]
    held_out = Random(19).sample(unseen, 32)

    def replay(s):
        return cached.get(s, Fraction(1))

    baseline_error = mean_relative_error(baseline, public)
    replay_error = mean_relative_error(replay, public)
    holdout_error = mean_relative_error(replay, held_out)
    a, b = min(held_out), max(held_out)
    pressure_ratio = (b * replay(b)) / (a * replay(a))

    assert replay_error == 0 < baseline_error
    assert holdout_error >= 1
    assert a * reference(a) == b * reference(b) == 1
    assert pressure_ratio > 1
    print('Constructed benchmark allowed by the criteria; not a deployed verifier test.')
    print(f'Public suite ({len(public)} cases): baseline error {baseline_error:.2%}; replay error {replay_error:.2%}')
    print(f'Disjoint suite ({len(held_out)} cases): replay error {holdout_error:.2%}')
    print(f'Unchanged slab, load scales {a} and {b}: replay implies a {float(pressure_ratio):.2f}x collapse-pressure ratio; required ratio is 1.00x')


if __name__ == '__main__':
    main()
