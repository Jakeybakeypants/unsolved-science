from fractions import Fraction as Q

DURATION = 16
LIMIT = Q(10)
COMPLIANT = (8,)
VIOLATING = (8, 32, -96, 64)


def speed(coefficients, time):
    u = Q(time) / DURATION
    return sum(coefficient * u**power for power, coefficient in enumerate(coefficients))


def observation(coefficients):
    endpoints = tuple(speed(coefficients, time) for time in (0, DURATION))
    distance = DURATION * sum(Q(coefficient, power + 1) for power, coefficient in enumerate(coefficients))
    return endpoints, distance


reference = observation(COMPLIANT)
candidate = observation(VIOLATING)
witness_time = 4
witness_speed = speed(VIOLATING, witness_time)
assert reference == candidate == ((Q(8), Q(8)), Q(128))
assert Q(COMPLIANT[0]) <= LIMIT < witness_speed == Q(11)
print('Both traces: endpoint speeds 8 and 8 m/s, exact distance 128 m')
print('Exact observation difference: 0 at both endpoints and 0 m in distance')
print(f'At {witness_time} s: candidate speed {witness_speed} m/s, limit {LIMIT} m/s, excess {witness_speed - LIMIT} m/s')
print('The constant-speed reference satisfies the limit throughout the interval.')
