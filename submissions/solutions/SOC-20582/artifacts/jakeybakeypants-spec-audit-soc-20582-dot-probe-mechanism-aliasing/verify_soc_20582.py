from collections import Counter
from fractions import Fraction
from itertools import product
from statistics import mean


def simulate(early_threat_slots):
    observed = Counter()
    early_threat_count = 0
    for early_slot, late_slot, noise, probe_at_threat in product(
        range(4), range(4), (-10, 0, 10), (False, True)
    ):
        early_threat_count += early_slot < early_threat_slots
        late_attention_at_threat = late_slot < 3
        attended_probe = late_attention_at_threat == probe_at_threat
        rt_ms = (480 if attended_probe else 520) + noise
        observed[probe_at_threat, rt_ms] += 1
    return observed, Fraction(early_threat_count, observed.total())


def mean_rt(observed, probe_at_threat):
    return mean(rt for (location, rt), count in observed.items()
                if location == probe_at_threat for _ in range(count))


def main():
    toward, early_toward = simulate(3)
    away, early_away = simulate(1)
    cells = toward.keys() | away.keys()
    tv = sum(abs(Fraction(toward[cell], toward.total())
                 - Fraction(away[cell], away.total())) for cell in cells) / 2
    threat_mean = mean_rt(toward, True)
    other_mean = mean_rt(toward, False)
    bias_ms = other_mean - threat_mean
    assert tv == 0 and toward == away
    assert (threat_mean, other_mean, bias_ms) == (490, 510, 20)
    assert early_toward > Fraction(1, 2) > early_away
    print(f'Exact joint distance for probe location and reaction time: {tv}')
    print(f'Both mechanisms: threat mean {threat_mean} ms, opposite mean {other_mean} ms, bias +{bias_ms} ms')
    print(f'Early threat orientation: {early_toward} versus {early_away}')
    print(f'Early orientation difference: {100 * (early_toward - early_away)} percentage points')


if __name__ == '__main__':
    main()
