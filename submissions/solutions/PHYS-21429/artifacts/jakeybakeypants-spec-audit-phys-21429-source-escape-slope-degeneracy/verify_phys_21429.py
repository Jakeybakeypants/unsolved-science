from fractions import Fraction as F

# In a steady-state, escape-only leaky box, N(x) = Q(x) * tau(x).
# x = E / E0. Each pair contains the positive slopes of Q and tau.
model_a = (F(7, 3), F(1, 3))
model_b = (F(13, 6), F(1, 2))


def spectrum_slope(model):
    return sum(model, F(0))


def power_at_sixth_power(k, slope):
    exponent = 6 * slope
    assert exponent.denominator == 1
    return F(k) ** (-exponent.numerator)


def evaluate(k, model):
    q, tau = (power_at_sixth_power(k, slope) for slope in model)
    return q, tau, q * tau


# Equal normalizations and exponents establish identity for all real x > 0.
assert spectrum_slope(model_a) == spectrum_slope(model_b) == F(8, 3)
assert model_a != model_b
print('Exact continuum identity: both normalized spectra are x^(-8/3).')
print(f'Distinct injection slopes: {model_a[0]} and {model_b[0]}.')
for k in (1, 2, 4):
    qa, ta, na = evaluate(k, model_a)
    qb, tb, nb = evaluate(k, model_b)
    assert na - nb == 0
    assert qb / qa == ta / tb == k
    print(f'E/E0={k**6}: spectrum residual={na - nb}, Q_B/Q_A={qb / qa}, tau_A/tau_B={ta / tb}')
