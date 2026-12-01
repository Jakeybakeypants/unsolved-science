from math import expm1, sqrt


def rates(x, model):
    dd = x * x
    pd = x * (1 - x)
    if model == 'candidate':
        transfer = 3 * dd * (1 - x) ** 2
        return dd + transfer, pd - transfer
    if model == 'baseline':
        return 0.9 * dd, 0.9 * pd
    return dd, pd


def yields(x, t, model):
    dd, pd = rates(x, model)
    assert min(dd, pd) >= 0
    hazard = dd + pd + 0.5
    exposure = -expm1(-hazard * t) / hazard
    return dd * exposure, pd * exposure


def pooled_rmse(model, grid):
    errors = [sum(yields(x, t, model)) - sum(yields(x, t, 'reference'))
              for x, t in grid]
    return sqrt(sum(error ** 2 for error in errors) / len(errors))


def main():
    grid = [(i / 100, t) for i in range(101) for t in (0.25, 0.5, 1, 2, 4, 8)]
    baseline = pooled_rmse('baseline', grid)
    candidate = pooled_rmse('candidate', grid)
    print(f'Pooled first-fusion yield RMSE over {len(grid)} conditions: baseline={baseline:.9g}, candidate={candidate:.9g}')
    assert candidate < 1e-14 and baseline > 0.01
    for model in ('reference', 'baseline', 'candidate'):
        dd, pd = yields(0.5, 2, model)
        print(f'{model:9s} at deuterium fraction 0.5 and time 2: dd={dd:.9f}, pd={pd:.9f}, total={dd + pd:.9f}, dd share={dd / (dd + pd):.3%}')
    ref = yields(0.5, 2, 'reference')
    cand = yields(0.5, 2, 'candidate')
    gap = cand[0] / sum(cand) - ref[0] / sum(ref)
    print(f'Candidate dd share error despite matching total: {100 * gap:.1f} percentage points')
    assert abs(gap - 0.375) < 1e-14


if __name__ == '__main__':
    main()
