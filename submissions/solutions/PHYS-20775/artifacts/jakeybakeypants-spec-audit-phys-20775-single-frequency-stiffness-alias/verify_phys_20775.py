from fractions import Fraction
from math import exp


def gel(tau):
    # One Maxwell element in parallel with an equilibrium spring.
    omega = Fraction(1)
    x = omega * tau
    target_storage = Fraction(1000)
    target_loss = Fraction(100)
    transient = target_loss * (1 + x*x) / x
    equilibrium = target_storage - target_loss * x
    assert equilibrium > 0 and transient > 0 and tau > 0
    storage = equilibrium + transient * x*x / (1 + x*x)
    loss = transient * x / (1 + x*x)
    return equilibrium, transient, tau, (storage, loss)


def relaxation_modulus(candidate, seconds):
    equilibrium, transient, tau, _ = candidate
    return float(equilibrium) + float(transient) * exp(-seconds / float(tau))


fast = gel(Fraction(1, 10))
slow = gel(Fraction(99, 10))
assert fast[3] == slow[3] == (1000, 100)
a = relaxation_modulus(fast, 120)
b = relaxation_modulus(slow, 120)
assert fast[0] / slow[0] == 99
assert a / b > 98
assert a >= 500 > b
print('Exact oscillatory readouts at 1 rad/s for both gels: storage = 1000 Pa, loss = 100 Pa')
print(f'Equilibrium shear moduli: {fast[0]} Pa versus {slow[0]} Pa')
print(f'120 s step-strain relaxation moduli: {a:.6f} Pa versus {b:.6f} Pa; ratio = {a/b:.3f}')
print('Illustrative sustained-stiffness criterion, at least 500 Pa at 120 s: PASS versus FAIL')
