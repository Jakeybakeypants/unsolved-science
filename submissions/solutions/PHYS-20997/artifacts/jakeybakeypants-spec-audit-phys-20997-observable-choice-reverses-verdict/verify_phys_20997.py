from math import cos, sin, sqrt
from random import Random


def midpoint(q, v, h):
    a = h * h / 4
    return (((1 - a) * q + h * v) / (1 + a),
            ((1 - a) * v - h * q) / (1 + a))


def verlet(q, v, h):
    half_v = v - h * q / 2
    next_q = q + h * half_v
    return next_q, half_v - h * next_q / 2


h = 1.5
rng = Random(20997)
cases = [(rng.uniform(0.5, 1.5), 0.0) for _ in range(64)]
reference = [(q * cos(h) + v * sin(h), v * cos(h) - q * sin(h))
             for q, v in cases]
baseline = [midpoint(q, v, h) for q, v in cases]
candidate = [verlet(q, v, h) for q, v in cases]


def rmse(outputs, axis):
    return sqrt(sum((pred[axis] - exact[axis]) ** 2
                    for pred, exact in zip(outputs, reference)) / len(cases))


print('Two compatible benchmark specifications, not a run of the pending adapter.')
print('Same fixed seed, cases, exact reference, baseline, candidate, and step count.')
verdicts = []
for axis, observable in enumerate(('displacement', 'velocity')):
    base = rmse(baseline, axis)
    trial = rmse(candidate, axis)
    passes = trial < base
    verdicts.append(passes)
    print(f'{observable}: baseline RMSE={base:.8f}, candidate RMSE={trial:.8f}, '
          f'candidate/baseline={trial / base:.4f}, verdict={"PASS" if passes else "FAIL"}')
assert verdicts == [True, False]
