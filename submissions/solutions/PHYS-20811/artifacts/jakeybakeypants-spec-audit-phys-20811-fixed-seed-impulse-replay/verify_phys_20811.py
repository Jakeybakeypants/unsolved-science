from math import pi, sin, sqrt
from random import Random


def trace(mass, stiffness, impulse, count=129):
    omega = sqrt(stiffness / mass)
    amplitude = impulse / (mass * omega)
    return tuple(amplitude * sin(2 * pi * i / (count - 1)) for i in range(count))


def error(prediction, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(prediction, reference))
                / sum(r * r for r in reference))


rng = Random(20811)
beams = [(rng.uniform(100, 400), rng.uniform(8e5, 3e6), rng.uniform(30, 90))
         for _ in range(32)]
public_table = {(m, k): trace(m, k, j) for m, k, j in beams}


def replay(mass, stiffness, impulse):
    return public_table[(mass, stiffness)]


def baseline(mass, stiffness, impulse):
    return trace(1.05 * mass, 1.05 * stiffness, impulse)


def score(predictor, impulse_factor):
    errors = [error(predictor(m, k, impulse_factor * j),
                    trace(m, k, impulse_factor * j)) for m, k, j in beams]
    return sum(errors) / len(errors)


public_replay = score(replay, 1)
public_baseline = score(baseline, 1)
paired_replay = score(replay, 2)
paired_baseline = score(baseline, 2)
print('Synthetic criterion test, not a run of the pending adapter')
print(f'Public fixed seed, 32 beams: replay={public_replay:.6%}, baseline={public_baseline:.6%}')
print(f'Same beams with independently doubled impulse: replay={paired_replay:.6%}, baseline={paired_baseline:.6%}')
print('The reference doubles at every time sample; the replay changes no sample.')
assert public_replay == 0 and public_replay < public_baseline
assert abs(paired_replay - 0.5) < 1e-12
assert abs(paired_baseline - 1 / 21) < 1e-12
assert paired_replay > 10 * paired_baseline
