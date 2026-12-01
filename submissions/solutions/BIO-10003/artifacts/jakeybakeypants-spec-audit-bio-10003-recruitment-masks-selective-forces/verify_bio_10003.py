def rates(model, p, control=None):
    bonus = 3.0 - 2.0 * p
    if model == 'fecundity':
        births, survival = 4.0 * bonus, 0.25
    else:
        births, survival = 4.0, 0.25 * bonus
    if control == 'fecundity':
        births = 4.0
    if control == 'survival':
        survival = 0.25
    assert births > 0.0 and 0.0 <= survival <= 1.0
    return births, survival


def recruitment(model, p, control=None):
    births, survival = rates(model, p, control)
    return births * survival, 8.0 * 0.25


def step(model, p, control=None):
    sexual, asexual = recruitment(model, p, control)
    return p * sexual / (p * sexual + (1.0 - p) * asexual)


def main():
    models = ('fecundity', 'survival')
    grid = [i / 1000 for i in range(1001)]
    rate_gap = max(abs(recruitment(models[0], p)[0] - recruitment(models[1], p)[0]) for p in grid)
    assert rate_gap == 0.0
    print(f'Max difference in mean sexual recruits on {len(grid)} frequencies: {rate_gap:.12g}')
    print('Poisson births plus independent survival give Poisson recruit counts with these means; unperturbed recruit-count laws coincide.')
    for start in (0.05, 0.2, 0.8, 0.95):
        left = right = start
        max_gap = 0.0
        for _ in range(100):
            left = step(models[0], left)
            right = step(models[1], right)
            max_gap = max(max_gap, abs(left - right))
        assert max_gap == 0.0 and abs(left - 0.5) < 1e-10
        print(f'Start {start:.2f}: final sexual frequency {left:.10f}; max trajectory gap {max_gap:.12g}')
    for model in models:
        births, survival = rates(model, 0.5)
        print(f'{model} model at equilibrium: births={births:.2f}, survival={survival:.2f}')
    for control in models:
        left, right = (step(model, 0.5, control) for model in models)
        assert abs(abs(left - right) - 1.0 / 6.0) < 1e-12
        assert (left < right) == (control == 'fecundity')
        print(f'Remove {control} bonus: next sexual frequency {left:.6f} vs {right:.6f}; gap {abs(left - right):.6f}')


if __name__ == '__main__':
    main()
