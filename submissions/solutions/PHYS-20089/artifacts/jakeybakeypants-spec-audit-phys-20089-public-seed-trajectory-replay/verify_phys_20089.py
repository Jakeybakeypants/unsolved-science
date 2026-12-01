from math import cos, fsum, sqrt
from random import Random

# Two unit masses, each grounded by a unit spring and coupled by a unit spring.
# Initial displacement is (a, 0); initial velocity is (0, 0).
# The public benchmark and baseline below are illustrative, not catalog assets.
DT = 0.05
TIMES = tuple(k * DT for k in range(81))


def exact(a):
    rows = []
    for t in TIMES:
        p, m = cos(t), cos(sqrt(3.0) * t)
        rows.append((a * (p + m) / 2, a * (p - m) / 2))
    return tuple(rows)


def baseline(a):
    x, y, vx, vy = a, 0.0, 0.0, 0.0
    rows = [(x, y)]
    for t in TIMES[1:]:
        vx += DT * (-2 * x + y)
        vy += DT * (x - 2 * y)
        x += DT * vx
        y += DT * vy
        rows.append((x, y))
    return tuple(rows)


cases = Random(20089).sample(range(512, 1024), 32)
public = tuple(k / 1024 for k in cases[:16])
held_out = tuple(k / 1024 for k in cases[16:])
assert not set(public).intersection(held_out)
replay = {a: exact(a) for a in public}


def candidate(a):
    if a in replay:
        return replay[a]
    # Off the public set, suppress motion of the second mass.
    return tuple((a * cos(sqrt(2.0) * t), 0.0) for t in TIMES)


def rmse(solver, amplitudes):
    errors = []
    for a in amplitudes:
        for predicted, reference in zip(solver(a), exact(a), strict=True):
            errors.extend((p - r) ** 2 for p, r in zip(predicted, reference, strict=True))
    return sqrt(fsum(errors) / len(errors))


public_base = rmse(baseline, public)
public_replay = rmse(candidate, public)
held_base = rmse(baseline, held_out)
held_replay = rmse(candidate, held_out)
# For the fallback, y and its second derivative are identically zero.
# Its second equation residual at t=0 is y'' + 2*y - x = -a.
residual = sqrt(fsum(a * a for a in held_out) / len(held_out))
assert all(candidate(a)[0] == (a, 0.0) for a in held_out)
assert public_replay == 0.0 < public_base
assert held_replay > 3 * held_base
assert residual >= 0.5
print(f'Public displacement RMSE: baseline={public_base:.8f}, replay={public_replay:.8f}')
print(f'Held-out displacement RMSE: baseline={held_base:.8f}, replay={held_replay:.8f}, degradation={held_replay / held_base:.2f}x')
print(f'Held-out RMS second-mass equation residual at initial time: {residual:.8f}')
