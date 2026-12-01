from random import Random

N = 4096
P_SURVIVAL = {0.5: 0.75, 4.0: 0.25}


def cohort(seed, first_id):
    rng = Random(seed)
    rows = []
    for row_id in range(first_id, first_id + N):
        dose = rng.choice((0.5, 4.0))
        survived = int(rng.random() < P_SURVIVAL[dose])
        rows.append((row_id, dose, survived))
    return rows


def baseline(row_id, dose):
    return P_SURVIVAL[dose]


def brier(rows, predict):
    return sum((predict(row_id, dose) - survived) ** 2
               for row_id, dose, survived in rows) / len(rows)


public = cohort(20435, 0)
fresh = cohort(20436, N)
assert public == cohort(20435, 0)
lookup = {row_id: survived for row_id, dose, survived in public}
assert all(row_id not in lookup for row_id, dose, survived in fresh)


def lookup_with_baseline(row_id, dose):
    return lookup.get(row_id, baseline(row_id, dose))


def lookup_with_reversal(row_id, dose):
    return lookup.get(row_id, 1.0 - baseline(row_id, dose))


public_base = brier(public, baseline)
fresh_base = brier(fresh, baseline)
fresh_good = brier(fresh, lookup_with_baseline)
fresh_bad = brier(fresh, lookup_with_reversal)
assert 0.0 == brier(public, lookup_with_baseline) == brier(public, lookup_with_reversal) < public_base
assert fresh_good == fresh_base
assert abs(fresh_base - 0.1875) < 0.02
assert abs(fresh_bad - 0.4375) < 0.02
print('Synthetic survival benchmark: mean Brier loss, lower is better')
print('Predictor                   Public fixed seed    Fresh cohort')
for name, predict in [('True probability baseline', baseline),
                      ('Lookup plus baseline', lookup_with_baseline),
                      ('Lookup plus reversal', lookup_with_reversal)]:
    print(f'{name:27s} {brier(public, predict):17.6f} {brier(fresh, predict):15.6f}')
print(f'Lookup advantage on public cohort: {public_base:.6f}')
print(f'Reversed lookup penalty on fresh cohort: {fresh_bad - fresh_base:.6f}')
print('Exact expected fresh Brier losses: baseline 0.1875, reversed lookup 0.4375')
