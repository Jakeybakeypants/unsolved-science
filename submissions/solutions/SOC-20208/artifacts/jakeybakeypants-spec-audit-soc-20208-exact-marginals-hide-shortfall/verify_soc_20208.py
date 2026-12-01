from fractions import Fraction


def marginal(model, column):
    return {
        value: sum(weight for row in model if row[column] == value for weight in (row[2],))
        for value in (10, 20)
    }


def shortfall(model, threshold):
    return sum(weight for demand, capacity, weight in model
               if demand - capacity >= threshold)


def expected_unmet(model):
    return sum(weight * max(0, demand - capacity)
               for demand, capacity, weight in model)


def main():
    half = Fraction(1, 2)
    models = {
        'aligned': ((10, 10, half), (20, 20, half)),
        'opposed': ((10, 20, half), (20, 10, half)),
    }
    target = {10: half, 20: half}
    for name, model in models.items():
        assert all(weight > 0 for _, _, weight in model)
        assert sum(weight for _, _, weight in model) == 1
        assert marginal(model, 0) == marginal(model, 1) == target
        assert sum(weight * (demand - capacity)
                   for demand, capacity, weight in model) == 0
        print(f'{name}: exact demand and capacity marginals match, mean net demand = 0, '
              f'P(unmet demand >= 10) = {shortfall(model, 10)}, '
              f'expected unmet demand = {expected_unmet(model)}')
    risk_gap = shortfall(models['opposed'], 10) - shortfall(models['aligned'], 10)
    unmet_gap = expected_unmet(models['opposed']) - expected_unmet(models['aligned'])
    assert risk_gap == half and unmet_gap == 5
    print(f'Exact gaps: {100 * risk_gap} percentage points and {unmet_gap} units per period')


if __name__ == '__main__':
    main()
