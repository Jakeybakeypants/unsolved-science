from fractions import Fraction


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def mul(a, b):
    return a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0]


def norm2(a):
    return a[0]**2 + a[1]**2


def energy_populations(state):
    return tuple(Fraction(norm2(a), 2) for a in state)


def left_population(state):
    return Fraction(norm2(add(*state)), 4)


def step(state):
    return state[0], mul((0, -1), state[1])


# State entries are Gaussian integers with a common factor 1/sqrt(2).
# The left orbital has energy-basis coordinates (1, 1)/sqrt(2).
# Each time step accumulates a relative dynamical phase of -pi/2.
target = ((1, 0), (0, 1))
wrong_phase = ((1, 0), (0, -1))
assert left_population(target) == left_population(wrong_phase) == Fraction(1, 2)
expected = (Fraction(1, 2), Fraction(1, 2))
max_energy_error = Fraction(0)
max_left_error = Fraction(0)
print('step | target left | wrong-phase left | shared energy populations')
for n in range(5):
    ref, candidate = energy_populations(target), energy_populations(wrong_phase)
    assert ref == candidate == expected
    max_energy_error = max(max_energy_error, *(abs(a-b) for a, b in zip(ref, candidate)))
    left_ref, left_candidate = left_population(target), left_population(wrong_phase)
    max_left_error = max(max_left_error, abs(left_ref-left_candidate))
    if n == 1:
        assert (left_ref, left_candidate) == (1, 0)
    print(f'{n} | {left_ref} | {left_candidate} | ({ref[0]}, {ref[1]})')
    target, wrong_phase = step(target), step(wrong_phase)
assert max_energy_error == 0 and max_left_error == 1
print(f'Maximum exact energy-population error: {max_energy_error}')
print(f'Maximum exact left-population error: {max_left_error} (100 percentage points)')
