from fractions import Fraction as F

# Two identical phase-oscillator populations with within-population weight mu
# and cross-population weight nu. The coupling is sin(phi - theta - alpha).
mu, nu = F(1), F(1, 2)

# At alpha = 0 the populations are supported on phases 0 and pi.
# Their complex phase factors are real, so every sine-coupling term is zero.
locked = ({1: F(1)}, {1: F(3, 4), -1: F(1, 4)})
assert all(sum(p.values()) == 1 for p in locked)
z_lock = tuple(sum(sign * mass for sign, mass in p.items()) for p in locked)
weights = ((mu, nu), (nu, mu))
locked_fields = tuple(sum(w * z for w, z in zip(row, z_lock)) for row in weights)
locked_speeds = tuple((field * complex(sign, 0).conjugate()).imag
                      for field, p in zip(locked_fields, locked) for sign in p)
assert locked_speeds == (0, 0, 0)

# At alpha = pi/2, A is a point mass at phase zero in its rotating frame.
# B has Poisson kernel density (1-r*r)/(2*pi*(1-2*r*cos(theta)+r*r)).
# The Fourier series 1 + 2*sum(r**k*cos(k*theta), k>=1) for the kernel
# without its 1/(2*pi) factor gives normalization and first moment r.
r = nu / mu
z_drift = (F(1), r)
assert 0 < r < 1 and z_lock == z_drift
omega_a = -(mu + nu * r)
a, b = -omega_a, mu * r + nu
assert a > b > 0

# Coefficient check: v(theta) = a-b*cos(theta) equals scale times
# the Poisson denominator for every theta. Thus density times speed
# is constant and the rotating-frame density is stationary.
scale = b / (2 * r)
assert (a, -b) == (scale * (1 + r*r), -scale * 2*r)
flux_times_2pi = scale * (1 - r*r)
assert flux_times_2pi == F(3, 4)
# Integrate density = flux/speed over one turn: the turn period is
# 1/flux, so the mean relative angular speed is 2*pi*flux.
assert a - b == F(1, 4)
print('Exact order magnitudes in both states:', tuple(map(str, z_drift)))
print('Locked state: all relative angular speeds = 0')
print('Drifting state: minimum B relative angular speed =', a - b)
print('Drifting state: mean B relative angular speed =', flux_times_2pi)
