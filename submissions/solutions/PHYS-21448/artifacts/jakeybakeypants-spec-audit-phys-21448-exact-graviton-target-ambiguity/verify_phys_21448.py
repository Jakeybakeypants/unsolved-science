from fractions import Fraction as F


def matvec(matrix, vector):
    return tuple(sum(entry * value for entry, value in zip(row, vector)) for row in matrix)


def particle_number(transfer, frequency):
    # Represent the incoming positive-frequency mode by its real and imaginary
    # phase-space vectors, with the common factor 1/sqrt(2*frequency) removed.
    q_real, p_real = matvec(transfer, (F(1), F(0)))
    q_imag, p_imag = matvec(transfer, (F(0), -frequency))
    beta_real = (q_real + p_imag / frequency) / 2
    beta_imag = (q_imag - p_real / frequency) / 2
    return beta_real**2 + beta_imag**2


# Tensor mode equation: v'' + (k^2 - a''/a) v = 0.
# For k=2, take a''/a=0 outside the pulse and a''/a=3 inside.
# The pulse frequency is exactly 1. For durations pi/2 and pi, the
# exact evolution of (v, v') is a quarter-turn and minus the identity.
quarter_turn = ((F(0), F(1)), (F(-1), F(0)))
half_turn = ((F(-1), F(0)), (F(0), F(-1)))
quarter_number = particle_number(quarter_turn, F(2))
half_number = particle_number(half_turn, F(2))
assert quarter_number == F(9, 16)
assert half_number == F(0)
print('Same k=2, in/out frequency=2, and peak a curvature a double prime / a=3')
print(f'Exact occupation for duration pi/2: {quarter_number}')
print(f'Exact occupation for duration pi:   {half_number}')
print(f'Exact difference: {quarter_number - half_number}')
