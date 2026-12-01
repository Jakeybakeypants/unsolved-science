from fractions import Fraction


def oral_coefficients(ka, ke, volume):
    # Unit oral dose, unit bioavailability, first-order absorption and elimination.
    # Keys are powers of x = exp(-t); values are exact coefficients.
    scale = Fraction(ka, 1) / (volume * (ka - ke))
    return {ke: scale, ka: -scale}


def swap_rates(model):
    ka, ke, volume = model
    return ke, ka, volume * Fraction(ke, ka)


def concentration(coefficients, n):
    # At t = n * log(2), x is exactly 2**(-n).
    x = Fraction(1, 2**n)
    return sum(coef * x**power for power, coef in coefficients.items())


def effect(c):
    return c / (1 + c)


def iv_at_log_two(model):
    _, ke, volume = model
    return Fraction(1, 2**ke) / volume


model_a = [(4, 1 + z, Fraction(4)) for z in (0, 1)]
model_b = [swap_rates(model) for model in model_a]
oral_sse = Fraction(0)
pd_sse = Fraction(0)
for z, (a, b) in enumerate(zip(model_a, model_b)):
    pa, pb = oral_coefficients(*a), oral_coefficients(*b)
    assert pa == pb
    for n in range(1, 25):
        ca, cb = concentration(pa, n), concentration(pb, n)
        assert ca > 0 and cb > 0
        oral_sse += (ca - cb)**2
        pd_sse += (effect(ca) - effect(cb))**2
    ia, ib = iv_at_log_two(a), iv_at_log_two(b)
    assert ia != ib
    print(f'z={z}: identical oral polynomial {pa}; unit IV at log(2): A={ia}, B={ib}')

ratio_a = Fraction(model_a[1][0], model_a[0][0])
ratio_b = Fraction(model_b[1][0], model_b[0][0])
assert oral_sse == pd_sse == 0
assert (ratio_a, ratio_b) == (1, 2)
print(f'48 exact oral concentrations: squared error between models = {oral_sse}')
print(f'48 exact direct-effect PD values: squared error between models = {pd_sse}')
print(f'Absorption-rate ratio z=1 versus z=0: A={ratio_a}, B={ratio_b}')
