from fractions import Fraction as Q


def speed(left, right):
    return (left + right) / 2


def audit(n):
    # Positions and left/right states of descending Burgers entropy shocks.
    shocks = [(Q(2**i), Q(n-i, n), Q(n-i-1, n)) for i in range(n)]
    net_first = Q(0)
    absolute_first = Q(0)
    while len(shocks) > 1:
        speeds = [speed(left, right) for x, left, right in shocks]
        times = [(shocks[i+1][0] - shocks[i][0]) / (speeds[i] - speeds[i+1])
                 for i in range(len(shocks)-1)]
        step = min(times)
        assert step > 0 and times.count(step) == 1
        i = times.index(step)
        shocks = [(x + step*v, left, right)
                  for (x, left, right), v in zip(shocks, speeds)]
        x, left, middle = shocks[i]
        y, neighbor, right = shocks[i+1]
        assert x == y and left > middle == neighbor > right
        a, b = left-middle, middle-right
        merged_speed = speed(left, right)
        da = a * (merged_speed - speeds[i])
        db = b * (merged_speed - speeds[i+1])
        assert da + db == 0
        assert abs(da) + abs(db) == a*b
        net_first += abs(da + db)
        absolute_first += abs(da) + abs(db)
        shocks[i:i+2] = [(x, left, right)]
    tv = shocks[0][1] - shocks[0][2]
    assert tv == 1
    assert absolute_first == Q(n-1, 2*n)
    return net_first / tv**2, absolute_first / tv**2


bound = Q(1, 4)
for n in (2, 8):
    net, absolute = audit(n)
    print(f'{n} initial shocks: net-first / TV^2 = {net}; absolute-first / TV^2 = {absolute}')
    print(f'  proposed bound C = {bound}: net-first accepts = {net <= bound}; absolute-first accepts = {absolute <= bound}')
    assert net <= bound
    assert (absolute <= bound) == (n == 2)
