from math import cosh, exp, sinh, sqrt

# Illustrative low-injection CuInS2 slab, not a fit to published data.
L = 2e-4  # cm
D = 0.1  # cm^2/s
tau = 1e-6  # s
slow, fast = 100.0, 100000.0  # cm/s
time_scale = L * L / D
beta = time_scale / tau
k = sqrt(beta)
c, s = cosh(k), sinh(k)


def coefficients(front, back):
    # On 0 <= x <= 1, the integrated response u satisfies
    # -u'' + beta*u = 1, u'(0) = a*u(0), u'(1) = -b*u(1).
    # This follows by integrating the diffusion equation in time and
    # using self-adjointness to move the response onto the initial profile.
    a, b = front * L / D, back * L / D
    q = k * c + b * s
    A = -(b + a * q / k) / (beta * (k * s + b * c + a * q / k))
    B = a * (1 / beta + A) / k
    return A, B


def uniform_mean(A, B):
    return 1 / beta + (A * s + B * (c - 1)) / k


def front_mean(A, B, n):
    # Same front-side optical preparation for both models, with alpha*L=20.
    total = weight = 0.0
    for i in range(n):
        x = (i + 0.5) / n
        w = exp(-20 * x)
        total += w * (1 / beta + A * cosh(k * x) + B * sinh(k * x))
        weight += w
    return total / weight


p = coefficients(slow, fast)
q = coefficients(fast, slow)
u, v = uniform_mean(*p), uniform_mean(*q)
f, g = front_mean(*p, 4096), front_mean(*q, 4096)
assert abs(u - v) < 1e-12
assert abs(f - front_mean(*p, 2048)) < 1e-6
assert abs(g - front_mean(*q, 2048)) < 1e-6
assert f > g > 0 and f / g > 3
ns = 1e9 * time_scale
print(f'Ordered (front, back) velocities in cm/s: ({slow:g}, {fast:g}) vs ({fast:g}, {slow:g})')
print(f'Uniform transient areas per initial carrier: {u * ns:.9f} vs {v * ns:.9f} ns')
print(f'Absolute uniform-response difference: {abs(u - v) * ns:.3g} ns')
print(f'Front-excited transient areas per initial carrier: {f * ns:.6f} vs {g * ns:.6f} ns')
print(f'Front-excited response ratio: {f / g:.3f}x')
print('Reflection preserves the entire depth-integrated uniform-excitation transient, not just its area.')
