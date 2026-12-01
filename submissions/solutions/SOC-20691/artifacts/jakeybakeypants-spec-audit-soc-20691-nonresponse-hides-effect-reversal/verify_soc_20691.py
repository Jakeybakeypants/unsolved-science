from fractions import Fraction


def make_arm(observed_successes, missing_successes):
    outcomes = [1] * observed_successes + [0] * (50 - observed_successes)
    outcomes += [1] * missing_successes + [0] * (50 - missing_successes)
    return tuple((i < 50, y) for i, y in enumerate(outcomes))


def visible(arm):
    return tuple(y if responded else None for responded, y in arm)


def responder_rate(arm):
    outcomes = [y for y in visible(arm) if y is not None]
    return Fraction(sum(outcomes), len(outcomes))


def cohort_rate(arm):
    return Fraction(sum(y for _, y in arm), len(arm))


low = (make_arm(35, 0), make_arm(20, 50))
high = (make_arm(35, 50), make_arm(20, 0))
assert tuple(map(visible, low)) == tuple(map(visible, high))
responder_contrast = responder_rate(low[0]) - responder_rate(low[1])
possible_contrasts = {Fraction(35 + a - 20 - b, 100)
                      for a in range(51) for b in range(51)}
lower, upper = min(possible_contrasts), max(possible_contrasts)
assert cohort_rate(low[0]) - cohort_rate(low[1]) == lower == Fraction(-35, 100)
assert cohort_rate(high[0]) - cohort_rate(high[1]) == upper == Fraction(65, 100)
assert responder_contrast == Fraction(30, 100)
assert len(possible_contrasts) == 101
print('Identical visible records: 50 of 100 respond in each arm; 35 vs 20 successes.')
print(f'Responder-only contrast: {float(responder_contrast):+.0%}')
print(f'Sharp full-cohort contrast bounds: [{float(lower):+.0%}, {float(upper):+.0%}]')
print('Both endpoints preserve every observed record and reverse the full-cohort conclusion.')
