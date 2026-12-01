from fractions import Fraction as Q


def certificate(matter, vacuum):
    # Flat FLRW with pressureless matter and a cosmological constant.
    # In units with H(1) = 1, write a^3 H(a)^2 = matter + vacuum * a^3.
    # Check the acceleration equation coefficient by coefficient in (a^-3, 1).
    # Acceleration divided by a is H^2 + (a/2) * d(H^2)/da.
    assert matter >= 0 and vacuum >= 0
    friedmann = (matter, vacuum)
    derivative_term = (-3 * matter / 2, Q(0))
    acceleration = tuple(h + d for h, d in zip(friedmann, derivative_term))
    assert acceleration == (-matter / 2, vacuum)
    h_squared_now = sum(friedmann)
    assert h_squared_now == 1
    q_now = -sum(acceleration) / h_squared_now
    return h_squared_now, q_now


if __name__ == '__main__':
    h2_dust, q_dust = certificate(Q(1), Q(0))
    h2_mixed, q_mixed = certificate(Q(1, 3), Q(2, 3))
    assert h2_dust == h2_mixed == 1
    assert q_dust == Q(1, 2) and q_mixed == Q(-1, 2)
    assert q_dust > 0 > q_mixed
    print(f'Dust only:     H(1)^2 = {h2_dust}, q(1) = {q_dust}, accelerating = {q_dust < 0}')
    print(f'Dust + vacuum: H(1)^2 = {h2_mixed}, q(1) = {q_mixed}, accelerating = {q_mixed < 0}')
    print(f'Exact separation in q(1): {abs(q_dust - q_mixed)}')
    print('Both pass the same exact FLRW identity checks. The catalog names no model or proposition that selects either certificate.')
    print('This is a specification counterexample, not a test of a deployed verifier.')
