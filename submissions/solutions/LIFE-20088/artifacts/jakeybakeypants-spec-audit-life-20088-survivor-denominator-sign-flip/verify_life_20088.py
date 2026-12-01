from itertools import product
from statistics import mean

DAYS = 60
BASELINE_G = 20000
ENROLLED = 10


def endpoints(marketing_weights):
    observed = [w for w in marketing_weights if w is not None]
    # None means not marketed by day 60, not zero biological weight.
    assert len(marketing_weights) == ENROLLED and observed
    growth_numerator = mean(observed) - BASELINE_G
    marketed_total = sum(observed)
    return growth_numerator, marketed_total


def paired_pvalue(differences):
    observed = abs(sum(differences))
    extreme = sum(
        abs(sum(s * d for s, d in zip(signs, differences))) >= observed
        for signs in product((-1, 1), repeat=len(differences))
    )
    return extreme / (2 ** len(differences))


def main():
    screens = []
    outputs = []
    for block in range(12):
        offset = 100 * block - 550
        control = [32000 + offset] * ENROLLED
        intervention = [35000 + offset] * 7 + [None] * 3
        cg, cy = endpoints(control)
        tg, ty = endpoints(intervention)
        screens.append((cg, tg))
        outputs.append((cy, ty))
    growth_diffs = [t - c for c, t in screens]
    output_diffs = [t - c for c, t in outputs]
    cg, tg = [mean(col) / DAYS for col in zip(*screens)]
    cy, ty = [mean(col) / (1000 * ENROLLED) for col in zip(*outputs)]
    print('Synthetic design: 12 matched pen pairs, 10 enrolled lambs per pen')
    print('Enrollment marketed by day 60: control 120/120; intervention 84/120')
    print(f'Gain among marketed lambs: {cg:.1f} vs {tg:.1f} g/day, intervention effect {tg - cg:+.1f} g/day ({(tg / cg - 1):+.2%})')
    print(f'Marketed liveweight per enrolled lamb: {cy:.2f} vs {ty:.2f} kg, intervention effect {ty - cy:+.2f} kg ({(ty / cy - 1):+.2%})')
    print('Paired randomization tests under the sharp null, assigning one pen per pair:')
    print(f'Growth summary p = {paired_pvalue(growth_diffs):.8f}; marketed output p = {paired_pvalue(output_diffs):.8f}')
    assert all(d > 0 for d in growth_diffs)
    assert all(d < 0 for d in output_diffs)
    assert paired_pvalue(growth_diffs) == paired_pvalue(output_diffs) == 2 / 4096


if __name__ == '__main__':
    main()
