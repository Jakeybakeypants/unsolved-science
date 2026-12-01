from fractions import Fraction


def group(scale, reverse):
    xs = [scale, 2 * scale, 4 * scale]
    ys = [scale**2, 4 * scale**2, 16 * scale**2]
    if reverse:
        ys.reverse()
    return list(zip(xs, ys))


def means(rows):
    return tuple(Fraction(sum(col), len(rows)) for col in zip(*rows))


for scale in (1, 8, 64, 512):
    rising = group(scale, False)
    falling = group(scale, True)
    assert means(rising) == means(falling)
    mx, my = means(rising)
    assert my == Fraction(9, 7) * mx**2
    assert all(y == x**2 for x, y in rising)
    assert all(y * x**2 == 16 * scale**4 for x, y in falling)
    up = Fraction(rising[-1][1], rising[0][1])
    down = Fraction(falling[-1][1], falling[0][1])
    assert Fraction(rising[-1][0], rising[0][0]) == 4
    assert up == 16 and down == Fraction(1, 16)
    print(f'scale={scale}: identical means ({mx}, {my}); at 4x size, trait ratios {up} and {down}, a {up / down}-fold discrepancy')

print('Exact between-group exponent: +2 in both datasets')
print('Exact within-group exponent: +2 in the first dataset, -2 in the second')
print('An exact check on the group means cannot distinguish these opposite within-group laws.')
