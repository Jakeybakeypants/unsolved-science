from fractions import Fraction

# Joint test calls: both positive, RNA only, comparator only, neither.
def metrics(cases, controls, test):
    indices = (0, test)
    tp = sum(cases[i] for i in indices)
    fp = sum(controls[i] for i in indices)
    sensitivity = Fraction(tp, sum(cases))
    specificity = 1 - Fraction(fp, sum(controls))
    ppv = Fraction(tp, tp + fp)
    return sensitivity, specificity, ppv, (sensitivity + specificity) / 2


def show(label, values):
    sensitivity, specificity, ppv, balanced_accuracy = values
    print(f'{label}: sensitivity={sensitivity:.2%}, specificity={specificity:.2%}, PPV={ppv:.2%}, balanced accuracy={balanced_accuracy:.2%}')


# One illustrative public benchmark, identical in both worlds.
benchmark_cases = (7500, 1500, 500, 500)
benchmark_controls = (50, 50, 150, 9750)
rna = metrics(benchmark_cases, benchmark_controls, 1)
comparator = metrics(benchmark_cases, benchmark_controls, 2)
assert rna[0] > comparator[0] and rna[1] > comparator[1]
assert (rna[3], comparator[3]) == (Fraction(945, 1000), Fraction(89, 100))
show('Public benchmark RNA', rna)
show('Public benchmark comparator', comparator)

# Identical unlabeled target cohort histogram in both worlds.
totals = (2000, 8000, 8000, 982000)
worlds = ((50, 850, 50, 50), (50, 50, 850, 50))
assert sum(totals) == 1000000
print(f'Target joint call counts in both worlds: {totals}')
results = []
for world, cases in enumerate(worlds, 1):
    controls = tuple(total - count for total, count in zip(totals, cases))
    assert min(cases) > 0 and min(controls) > 0
    assert tuple(a + b for a, b in zip(cases, controls)) == totals
    assert Fraction(sum(cases), sum(totals)) == Fraction(1, 1000)
    rna = metrics(cases, controls, 1)
    comparator = metrics(cases, controls, 2)
    show(f'Target world {world} RNA', rna)
    show(f'Target world {world} comparator', comparator)
    results.append((rna, comparator))

(first_rna, first_comparator), (second_rna, second_comparator) = results
assert first_rna == second_comparator and first_comparator == second_rna
assert (first_rna[0], second_rna[0]) == (Fraction(9, 10), Fraction(1, 10))
assert (first_rna[2], second_rna[2]) == (Fraction(9, 100), Fraction(1, 100))
assert all(first_rna[i] > first_comparator[i] for i in range(4))
print('PROOF: Same labeled benchmark, target prevalence, and unlabeled joint test calls; opposite target rankings. RNA misses 100 versus 900 of 1000 target cases.')
