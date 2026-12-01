from fractions import Fraction as Q


def brier(rows, predict):
    return sum((predict(region) - y) ** 2 for region, y in rows) / len(rows)


def prevalence(rows, region):
    outcomes = [y for r, y in rows if r == region]
    return Q(sum(outcomes), len(outcomes))


regions = ('A', 'B')
observed = {r: [int(r == 'A')] * 20 for r in regions}
train = [(r, y) for r in regions for y in observed[r][:10]]
test = [(r, y) for r in regions for y in observed[r][10:]]
pooled = Q(sum(y for _, y in train), len(train))
fitted = {r: prevalence(train, r) for r in regions}
baseline = lambda r: pooled
candidate = fitted.__getitem__
base_test = brier(test, baseline)
model_test = brier(test, candidate)
assert (base_test, model_test) == (Q(1, 4), Q(0))
print(f'Illustrative respondent holdout Brier: baseline={base_test}, candidate={model_test}')

contrasts = []
for reverse in (False, True):
    complete = {r: observed[r] + [int((r == 'A') != reverse)] * 80 for r in regions}
    assert {r: complete[r][:20] for r in regions} == observed
    population = [(r, y) for r in regions for y in complete[r]]
    a, b = (prevalence(population, r) for r in regions)
    contrasts.append(a - b)
    base_population = brier(population, baseline)
    model_population = brier(population, candidate)
    assert base_population == Q(1, 4)
    assert model_population == (Q(4, 5) if reverse else Q(0))
    print(f'World {1 + reverse}: capacity A={a}, B={b}, A-B={a-b}; population Brier baseline={base_population}, candidate={model_population}')

assert contrasts == [Q(1), Q(-3, 5)]
worst_case_lower_bound = abs(contrasts[0] - contrasts[1]) / 2
assert worst_case_lower_bound == Q(4, 5)
print(f'Identical observed data force worst-case absolute contrast error of at least {worst_case_lower_bound} for any point estimate.')
