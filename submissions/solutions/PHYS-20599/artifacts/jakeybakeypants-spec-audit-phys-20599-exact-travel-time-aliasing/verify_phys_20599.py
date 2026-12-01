from fractions import Fraction as Q

# Two-layer isotropic ray model: distances in km, times in s.
v_top, v_bottom = Q(3), Q(5)
p = 1 / v_bottom
q = Q(4, 15)
assert p * p + q * q == 1 / (v_top * v_top)

# Any ray reaching the interface has time at least p*x + 2*q*h:
# apply Cauchy-Schwarz on the top-layer legs and speed <= 1/p
# between the first and last interface contacts. A critical head
# wave realizes the bound when x >= 2*h*p/q. At smaller offsets
# the bound is above the direct arrival, so it cannot win there.
def crossover(h):
    return 2 * q * h / (1 / v_top - p)


def first_arrival(x, h):
    direct = x / v_top
    head_bound = p * x + 2 * q * h
    if head_bound < direct:
        assert x >= 2 * h * p / q
        return head_bound
    return direct


def velocity_at_depth(z, h):
    return v_top if z < h else v_bottom


h_a, h_b = Q(30), Q(60)
aperture = Q(100)
# The head-wave bound minus the direct time decreases affinely
# with offset. Positivity at the endpoint certifies the continuum.
assert 1 / v_top - p > 0
margins = [p * aperture + 2 * q * h - aperture / v_top for h in (h_a, h_b)]
assert all(margin > 0 for margin in margins)
assert [crossover(h) for h in (h_a, h_b)] == [120, 240]
residuals = [abs(first_arrival(Q(x), h_a) - first_arrival(Q(x), h_b))
             for x in range(101)]
assert max(residuals) == 0
print('Exact first-arrival residual over the entire 0 to 100 km aperture: 0 s')
print('Maximum residual on 101 integer offsets:', max(residuals), 's')
print('Head-wave crossover offsets:', crossover(h_a), crossover(h_b), 'km')
va, vb = (velocity_at_depth(Q(45), h) for h in (h_a, h_b))
assert (va, vb) == (5, 3)
print('At 45 km depth, the two models have velocities:', va, vb, 'km/s')
ta, tb = (first_arrival(Q(180), h) for h in (h_a, h_b))
assert (ta, tb) == (52, 60)
print('At 180 km offset, the two predictions are:', ta, tb, 's; gap:', abs(ta - tb), 's')