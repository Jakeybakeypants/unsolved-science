from fractions import Fraction as Q


def main():
    # Exact samples of 2 + cos(2*pi*x) on the four quarter points.
    initial = (3, 2, 1, 2)
    steps = 40

    def trajectory(u):
        # Exact solution of c_t + u*c_x = 0 on the unit circle.
        # At t=n/4 and x=j/4, the initial index is j-u*n modulo 4.
        return [tuple(initial[(j - u*n) % 4] for j in range(4))
                for n in range(steps + 1)]

    east, west = trajectory(1), trajectory(-1)
    obs_east = tuple(row[0] for row in east)
    obs_west = tuple(row[0] for row in west)
    assert obs_east == obs_west
    assert all(sum(row) == 8 and min(row) >= 1 for row in east + west)
    a, b = east[1][1], west[1][1]
    flux_east, flux_west = east[0][0], -west[0][0]
    midpoint = Q(a + b, 2)
    lower_bound = Q(abs(a - b), 2)
    assert (a, b, flux_east, flux_west) == (3, 1, 3, -3)
    assert max(abs(midpoint - a), abs(midpoint - b)) == lower_bound == 1
    print(f'Identical station readings: {len(obs_east)}; exact squared discrepancy: {sum((p-q)**2 for p, q in zip(obs_east, obs_west))}')
    print(f'Off-station concentration at x=1/4, t=1/4: east={a}, west={b}')
    print(f'Signed station flux at t=0: east={flux_east}, west={flux_west}')
    print(f'Sharp worst-case absolute forecast error given the station data alone: {lower_bound} (half the forecast gap)')


if __name__ == '__main__':
    main()
