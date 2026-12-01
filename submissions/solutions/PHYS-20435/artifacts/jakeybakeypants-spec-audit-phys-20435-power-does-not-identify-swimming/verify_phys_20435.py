from fractions import Fraction as F


def sphere_moment(k):
    # Integral of (1-z*z)*z**k from -1 to 1, where z is cos(theta).
    return F(0) if k % 2 else F(2, k + 1) - F(2, k + 3)


def observables(b1, b2):
    # Unit radius and viscosity in nondimensional Stokes flow.
    # Tangential slip: sin(theta)*(b1 + b2*z).
    # Tangential fluid traction: -sin(theta)*(2*b1 + 5*b2*z).
    slip = (b1, b2)
    drag = (2*b1, 5*b2)
    # The reciprocal theorem gives U = minus the surface-average slip along the axis.
    speed = sum(b*sphere_moment(i) for i, b in enumerate(slip))/2
    # Steady force-free swimming power is minus the slip-traction surface integral.
    power_over_pi = 2*sum(b*d*sphere_moment(i + j)
                          for i, b in enumerate(slip)
                          for j, d in enumerate(drag))
    # Radial fluid velocity in the lab frame at r=2 on the positive axis.
    far_flow = speed*F(1, 8) + b2*(F(1, 16) - F(1, 4))
    return speed, power_over_pi, far_flow


stationary = observables(0, 3)
swimmer = observables(2, 1)
assert stationary == (F(0), F(24), F(-9, 16))
assert swimmer == (F(4, 3), F(24), F(-1, 48))
for label, (u, p, flow) in [('stationary stirrer', stationary), ('translating swimmer', swimmer)]:
    print(f'{label}: P/pi={p}, axial advance in unit time={u}, radial flow at r=2 on axis={flow}')
    print(f'  Illustrative exact power cap P/pi <= 24: {p <= 24}; locomotion target U >= 1: {u >= 1}')
print('Same exact power and force-free condition; different locomotion outcomes. No verifier behavior is assumed.')
