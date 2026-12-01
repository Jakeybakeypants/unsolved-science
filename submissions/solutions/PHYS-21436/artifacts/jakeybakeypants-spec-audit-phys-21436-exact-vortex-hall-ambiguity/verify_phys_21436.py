from fractions import Fraction as Q


def response(force, alpha):
    drag = 3
    denom = drag * drag + alpha * alpha
    vx = Q(drag * force, denom)
    vy = Q(-alpha * force, denom)
    assert drag * vx - alpha * vy == force
    assert drag * vy + alpha * vx == 0
    speed_sq = vx * vx + vy * vy
    power = force * vx
    assert power == drag * speed_sq > 0
    # Unit induction along positive z gives E = z cross v.
    return (vx, vy), (-vy, vx), speed_sq, power


def main():
    drives = range(1, 101)
    for force in drives:
        vp, ep, sp, pp = response(force, 4)
        vm, em, sm, pm = response(force, -4)
        assert (ep[1], sp, pp) == (em[1], sm, pm)
        assert ep[0] == -em[0] != 0
        assert vp[1] == -vm[1] != 0
    vp, ep, sp, pp = response(25, 4)
    vm, em, sm, pm = response(25, -4)
    print(f'{len(drives)} exact drive checks: identical longitudinal electric field, squared speed, and dissipated power')
    print(f'At force 25: longitudinal field = {ep[1]}, squared speed = {sp}, power = {pp}')
    print(f'For transverse coefficients +4 and -4: transverse velocities = {vp[1]}, {vm[1]}')
    print(f'Transverse electric fields = {ep[0]}, {em[0]}; exact separation = {abs(ep[0] - em[0])}')


if __name__ == '__main__':
    main()
