from fractions import Fraction as F


def scatter(c_left, c_right, resistance):
    # Linear shallow-water waves, normalized to unit incident elevation.
    # At the interface, discharge q is continuous and the elevation drop is Z*q.
    # Right-going discharge is c*eta; left-going discharge is -c*eta.
    assert c_left > 0 and c_right > 0 and resistance >= 0
    t = 2 / (1 + c_right / c_left + resistance * c_right)
    r = 1 - c_right * t / c_left
    q = c_right * t
    assert q == c_left * (1 - r)
    assert 1 + r - t == resistance * q
    reflected = r * r
    transmitted = c_right * t * t / c_left
    absorbed = 1 - reflected - transmitted
    assert absorbed == resistance * q * q / c_left >= 0
    return t, r, reflected, transmitted, absorbed


step = scatter(F(1), F(3), F(0))
drag = scatter(F(1), F(1), F(2))
assert step == (F(1, 2), F(-1, 2), F(1, 4), F(3, 4), F(0))
assert drag == (F(1, 2), F(1, 2), F(1, 4), F(1, 4), F(1, 2))
for label, result in [('lossless depth step', step), ('passive drag interface', drag)]:
    t, r, reflected, transmitted, absorbed = result
    print(f'{label}: elevation T={t}, elevation R={r}, reflected flux={reflected}, transmitted flux={transmitted}, absorbed flux={absorbed}')
print(f'Exact transmission-coefficient discrepancy: {abs(step[0] - drag[0])}')
print(f'Exact absorbed fraction discrepancy: {abs(step[4] - drag[4])} of incident flux')
