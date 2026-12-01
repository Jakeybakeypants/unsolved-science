from fractions import Fraction as Q

# Illustrative transport-limited etch model, not a fit to the source paper.
# Let a be inverse trench width in 1/nm, with a = 0 for a blanket film.
# Etch rate at depth d is r0 / (1 + beta * a * d).
# Integrating from zero depth gives d + beta * a * d**2 / 2 = r0 * t.
r0 = Q(10)
budget = Q(10)
a = Q(1, 20)
target = Q(70)


def time_at(depth, inv_width, beta):
    return (depth + beta * inv_width * depth**2 / 2) / r0


outcomes = []
for label, beta, depth in [('weak transport penalty', Q(1, 8), Q(80)), ('strong transport penalty', Q(4, 5), Q(50))]:
    assert beta > 0
    # At inverse width zero, beta cancels identically at every depth.
    blanket_depth = r0 * budget
    assert time_at(blanket_depth, Q(0), beta) == budget
    # Time is strictly increasing in depth, so zero residual identifies the endpoint.
    residual = r0 * (time_at(depth, a, beta) - budget)
    assert residual == 0
    target_time = time_at(target, a, beta)
    reaches_target = target_time <= budget
    assert reaches_target == (depth >= target)
    outcomes.append((depth, target_time, reaches_target))
    print(f'{label}: beta={beta}, exact blanket endpoint={blanket_depth} nm, trench endpoint={depth} nm, trench residual={residual} nm, time to 70 nm={target_time} s, reaches target={reaches_target}')

assert outcomes == [(Q(80), Q(273, 32), True), (Q(50), Q(84, 5), False)]
print(f'Identical blanket curve for all times: depth = {r0} * time in nm. Trench endpoint gap: {outcomes[0][0] - outcomes[1][0]} nm after {budget} s, with opposite decisions at 70 nm.')
