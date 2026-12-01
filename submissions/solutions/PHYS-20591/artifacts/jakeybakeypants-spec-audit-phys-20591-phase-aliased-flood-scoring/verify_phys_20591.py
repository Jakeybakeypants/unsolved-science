from math import cos, pi, sin, sqrt

# Exact frictionless shallow-water sloshing over bed z = k*x*x.
# Wet depth is H - k*(x-X)^2 and wet velocity is dX/dt.
# Continuity follows by translation. The momentum equation gives
# d2X/dt2 = -2*g*k*X. Both shorelines move with the wet velocity.
g, k, H = 9.81, 0.01, 1.0
omega = sqrt(2.0*g*k)
radius = sqrt(H/k)
xs = [i/20 for i in range(-400, 401)]

def state(phase, offset, amplitude):
    center = offset*cos(phase) + amplitude*sin(phase)
    velocity = omega*(-offset*sin(phase) + amplitude*cos(phase))
    return center, velocity

def depth(x, center):
    return max(0.0, H - k*(x-center)**2)

def depth_rmse(phases, offset, amplitude):
    errors = []
    for phase in phases:
        truth, _ = state(phase, 0.0, 4.0)
        prediction, _ = state(phase, offset, amplitude)
        errors.extend((depth(x, prediction)-depth(x, truth))**2 for x in xs)
    return sqrt(sum(errors)/len(errors))

# One fixed schedule and baseline admitted by the published wording,
# not a claim about the implementation of the pending adapter.
public_phases = [j*pi for j in range(4)]
baseline = (0.25, 4.0)
reversed_flow = (0.0, -4.0)
base_score = depth_rmse(public_phases, *baseline)
reverse_score = depth_rmse(public_phases, *reversed_flow)

def discharge_at_center(phase, offset, amplitude):
    center, velocity = state(phase, offset, amplitude)
    return depth(0.0, center)*velocity

flux_error = abs(discharge_at_center(0.0, 0.0, 4.0) - discharge_at_center(0.0, *reversed_flow))
check_phase = pi/2
truth_x, _ = state(check_phase, 0.0, 4.0)
base_x, _ = state(check_phase, *baseline)
reverse_x, _ = state(check_phase, *reversed_flow)
gauge = 12.0
truth_h, base_h, reverse_h = [depth(gauge, x) for x in (truth_x, base_x, reverse_x)]
shore_error = abs((truth_x+radius)-(reverse_x+radius))
base_shore_error = abs((truth_x+radius)-(base_x+radius))
assert reverse_score < 1e-12 and base_score > 0.01
assert flux_error > 3.5
assert truth_h > 0.35 and abs(base_h-truth_h) < 1e-12 and reverse_h == 0.0
assert abs(shore_error-8.0) < 1e-12 and base_shore_error < 1e-12
print(f'Four public snapshots, depth RMSE: baseline={base_score:.9f} m, reversed={reverse_score:.3e} m')
print(f'At the first public snapshot, reversed signed discharge error at x=0: {flux_error:.6f} m^2/s')
print(f'At the omitted quarter period, depth at x=12 m: truth={truth_h:.3f} m, baseline={base_h:.3f} m, reversed={reverse_h:.3f} m')
print(f'At that same phase, right shoreline error: baseline={base_shore_error:.3f} m, reversed={shore_error:.3f} m')
print('PASS: the lower public depth score ranks the worse inundation prediction first.')
