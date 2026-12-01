from fractions import Fraction as F


def observation_law(change_type):
    if change_type is None:
        masses = {'A': F(1, 20), 'B': F(1, 38), 'C': F(161, 380), 'blank': F(1, 2)}
    else:
        masses = {channel: F(1, 4) for channel in ('A', 'B', 'C', 'blank')}
    law = {('blank', 0): masses['blank']}
    for channel in ('A', 'B', 'C'):
        for label in (1, 2):
            weight = F(1, 2) if change_type is None else (F(99, 100) if label == change_type else F(1, 100))
            law[channel, label] = masses[channel] * weight
    assert all(mass > 0 for mass in law.values()) and sum(law.values()) == 1
    return law


def hazard(law, channels):
    return sum(mass for (channel, label), mass in law.items() if channel in channels)


# Observations are independent: use the null law before the change and the
# chosen post-change law from the change time onward. Stop and report the
# observed label on the first accepted channel.
rules = {'steady': ('A', 'A'), 'front_loaded': ('ABC', 'B')}
null = observation_law(None)
results = {}
for name, (first, later) in rules.items():
    p1, p = hazard(null, first), hazard(null, later)
    # After surviving time 1, the remaining wait is geometric on 1, 2, 3, and so on.
    arl = 1 + (1 - p1) / p
    false_alarm_5 = 1 - (1 - p1) * (1 - p) ** 4
    delay_at_1, delay_later, errors = [], [], []
    for change_type in (1, 2):
        post = observation_law(change_type)
        q1, q = hazard(post, first), hazard(post, later)
        delay_at_1.append(1 + (1 - q1) / q)
        delay_later.append(1 / q)
        for channels in (first, later):
            wrong = sum(mass for (channel, label), mass in post.items() if channel in channels and label != change_type)
            errors.append(wrong / hazard(post, channels))
    # Given T >= nu, the stopping label is a mixture of the accepted-label
    # laws at each possible stop time. Both component error rates are equal.
    assert set(errors) == {F(1, 100)}
    worst_delay = max(delay_at_1 + delay_later)
    results[name] = (arl, worst_delay, errors[0], p1, false_alarm_5)
    print(f'{name}: null ARL={arl}; worst conditional delay={worst_delay}; conditional wrong-label probability={errors[0]}')
    print(f'  null P(T=1)={p1}; null P(T<=5)={false_alarm_5} ({float(false_alarm_5):.6f})')

steady, front = results['steady'], results['front_loaded']
assert steady[:3] == front[:3] == (20, 4, F(1, 100))
assert front[3] / steady[3] == 10
assert steady[4] < F(1, 4) < front[4]
print('Exact result: identical ARL, worst delay, and diagnosis error; tenfold first-step false-alarm gap.')
print('A five-step false-alarm cap of 1/4 passes steady and rejects front_loaded.')
