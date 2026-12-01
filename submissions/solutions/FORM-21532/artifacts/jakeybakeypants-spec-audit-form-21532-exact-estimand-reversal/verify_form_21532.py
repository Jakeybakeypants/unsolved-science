from fractions import Fraction

# Synthetic multi-project design science research data, not paper results.
# Each row contains successes and attempts for practices A and B.
projects = (((9, 10), (80, 100)), ((20, 100), (1, 10)))


def project_weighted(practice):
    return sum(Fraction(*row[practice]) for row in projects) / len(projects)


def attempt_weighted(practice):
    return Fraction(sum(row[practice][0] for row in projects),
                    sum(row[practice][1] for row in projects))


for index, (a, b) in enumerate(projects, 1):
    margin = Fraction(*a) - Fraction(*b)
    assert margin == Fraction(1, 10)
    print(f'Project {index}: A={Fraction(*a)}, B={Fraction(*b)}, A-B={margin}')

margins = []
for name, score in [('Equal project weights', project_weighted),
                    ('Equal attempt weights', attempt_weighted)]:
    a, b = score(0), score(1)
    margin = a - b
    margins.append(margin)
    print(f'{name}: A={a}, B={b}, A-B={margin}; accepts A > B: {a > b}')

assert margins == [Fraction(1, 10), Fraction(-26, 55)]
print('Same records and strict comparison, opposite exact verdicts. The weighting rule alone decides which claim passes.')
