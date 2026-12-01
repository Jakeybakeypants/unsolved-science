from fractions import Fraction as F

HIGH = F(1, 5)
LOW = F(1, 20)
PERIODS = (-3, -2, -1, 0)


def observation(world, group, period, reform):
    rate = LOW if group == 'books' and period == 0 and reform else HIGH
    baseline = F(100)
    if world == 'zero' and group == 'books' and period == 0:
        baseline *= F(7, 8)
    gross = baseline * (1 + rate) if world == 'full' else baseline * (1 + HIGH)
    net = gross / (1 + rate)
    quantity = 220 - gross
    tax_revenue = (gross - net) * quantity
    return rate, gross, net, quantity, tax_revenue


def panel(world):
    return {(group, period): observation(world, group, period, True)
            for group in ('books', 'control') for period in PERIODS}


def did(data, before, after):
    return ((data['books', after][1] - data['books', before][1])
            - (data['control', after][1] - data['control', before][1]))


a, b = panel('full'), panel('zero')
assert a == b
placebos = [did(a, before, after) for before, after in zip(PERIODS[:2], PERIODS[1:3])]
apparent = did(a, -1, 0)
mechanical = F(100) * (LOW - HIGH)
post = a['books', 0][1]
no_cut = {world: observation(world, 'books', 0, False)[1] for world in ('full', 'zero')}
effects = {world: post - price for world, price in no_cut.items()}
assert placebos == [0, 0] and apparent == mechanical == -15
assert no_cut == {'full': 120, 'zero': 105}
assert effects == {'full': -15, 'zero': 0}
print(f'Exact match: {len(a)} rows and {sum(len(row) for row in a.values())} observable entries (VAT rate, gross price, net price, quantity, VAT revenue).')
print(f'Pre-reform placebo differences: {float(placebos[0]):g}, {float(placebos[1]):g} EUR.')
print(f'Observed gross-price difference-in-differences: {float(apparent):g} EUR; apparent pass-through: {float(apparent / mechanical):.0%}.')
for world in ('full', 'zero'):
    print(f'{world}: no-cut price {float(no_cut[world]):g} EUR; causal effect {float(effects[world]):g} EUR; share of common 15 EUR benchmark {float(effects[world] / mechanical):.0%}.')
