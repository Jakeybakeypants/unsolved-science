from fractions import Fraction as Q


def fuzzy_metric(x, y, t):
    assert t > 0
    return t / (t + abs(x - y))


def psi(u):
    return 2 * u / (1 + u)


class Interval:
    def __init__(self, include_zero):
        self.include_zero = include_zero
        self.a = Q(1, 2)
        self.b = Q(0)

    def contains(self, x):
        return 0 <= x <= 1 and (self.include_zero or x > 0)

    def step(self, x):
        assert self.contains(x)
        y = self.a * x + self.b
        assert self.contains(y)
        return y

    def check(self, x, y, t):
        before = fuzzy_metric(x, y, t)
        after = fuzzy_metric(self.step(x), self.step(y), t)
        return before, after, after - psi(before)

    def fixed_points(self):
        assert self.a != 1
        root = self.b / (1 - self.a)
        return [root] if self.contains(root) else []


closed = Interval(True)
open_at_zero = Interval(False)
grid = [Q(i, 24) for i in range(1, 25)]
times = [Q(1, 1000), Q(1, 13), Q(1), Q(17)]
count = 0
max_gap = Q(0)
for t in times:
    for x in grid:
        for y in grid:
            c = closed.check(x, y, t)
            o = open_at_zero.check(x, y, t)
            assert c == o
            max_gap = max(max_gap, abs(c[2]), abs(o[2]))
            count += 1
assert max_gap == 0
assert closed.fixed_points() == [Q(0)]
assert open_at_zero.fixed_points() == []

n = 32
t = times[0]
tail_radius = Q(1, 2**n)
tail_lower_bound = t / (t + tail_radius)
assert tail_lower_bound > 1 - Q(1, 1000000)
print(f'Identical exact contraction transcripts: {count} pair/time checks')
print(f'Maximum exact contraction equality residual in either space: {max_gap}')
print(f'Fixed-point counts: [0,1] = {len(closed.fixed_points())}; (0,1] = {len(open_at_zero.fixed_points())}')
print(f'At t={t}, every pair in the orbit tail from step {n} has M >= {tail_lower_bound} > 1 - 1/1000000')
print('The orbit tends to 0, which belongs to the first space and not the second.')
