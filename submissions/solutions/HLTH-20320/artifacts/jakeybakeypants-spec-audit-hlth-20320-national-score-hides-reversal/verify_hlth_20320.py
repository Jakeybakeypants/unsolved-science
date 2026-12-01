from fractions import Fraction

# Synthetic counts for four equally weighted regions with 1000 children each.
observed = (40, 80, 200, 320)
baseline = (20, 60, 180, 300)
reversed_map = tuple(reversed(observed))


def metrics(predicted):
    differences = [p - y for p, y in zip(predicted, observed)]
    national_error_pp = Fraction(abs(sum(differences)), 40)
    regional_mae_pp = Fraction(sum(map(abs, differences)), 40)
    case_share_tv = sum(abs(Fraction(p, sum(predicted)) - Fraction(y, sum(observed))) for p, y in zip(predicted, observed)) / 2
    return national_error_pp, regional_mae_pp, case_share_tv


def report(label, result):
    national, regional, tv = result
    print(f'{label}: national error = {float(national):.1f} pp; regional MAE = {float(regional):.1f} pp; case-share total variation = {float(tv):.2%}')


base = metrics(baseline)
candidate = metrics(reversed_map)
assert base[:2] == (2, 2)
assert candidate == (0, 20, Fraction(5, 8))
assert candidate[0] < base[0] and candidate[1] == 10 * base[1]
assert sorted(range(4), key=reversed_map.__getitem__) == list(reversed(sorted(range(4), key=observed.__getitem__)))
report('Public-baseline example', base)
report('Reversed-map candidate', candidate)
print('The candidate strictly wins on national prevalence error while reversing all four regional ranks and increasing regional MAE tenfold.')
