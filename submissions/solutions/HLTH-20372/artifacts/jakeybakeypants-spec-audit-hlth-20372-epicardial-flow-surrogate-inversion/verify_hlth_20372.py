from fractions import Fraction

# Synthetic joint counts: (TIMI 3 and no MVO, TIMI 3 and MVO,
# TIMI 2 and no MVO, TIMI 2 and MVO). All arteries are patent.
# MVO is microvascular obstruction on cardiac magnetic resonance.
CONTROL = (40, 20, 10, 30)
WORLDS = {
    'tissue benefit': (62, 18, 8, 12),
    'tissue harm': (28, 52, 2, 18),
}

def angiographic_counts(row):
    a, b, c, d = row
    return a + b, c + d

def rates(row):
    a, b, c, d = row
    return Fraction(a + b, sum(row)), Fraction(a + c, sum(row))

def positive_proxy_association(row):
    a, b, c, d = row
    return Fraction(a, a + b) > Fraction(c, c + d)

def main():
    proxy_control, tissue_control = rates(CONTROL)
    assert angiographic_counts(CONTROL) == (60, 40)
    assert positive_proxy_association(CONTROL)
    observed_tables = set()
    tissue_effects = set()
    for name, treated in WORLDS.items():
        observed = angiographic_counts(CONTROL), angiographic_counts(treated)
        observed_tables.add(observed)
        proxy, tissue = rates(treated)
        proxy_effect = proxy - proxy_control
        tissue_effect = tissue - tissue_control
        tissue_effects.add(tissue_effect)
        assert proxy_effect == Fraction(1, 5)
        assert positive_proxy_association(treated)
        print(f'{name}: arm-by-TIMI counts {observed}; '
              f'TIMI 3 effect {float(100 * proxy_effect):+.1f} pp; '
              f'MVO-free effect {float(100 * tissue_effect):+.1f} pp')
    assert len(observed_tables) == 1
    assert tissue_effects == {Fraction(-1, 5), Fraction(1, 5)}
    print('Identical angiographic data identify neither the sign nor the direction of the tissue effect, even with positive within-arm proxy association.')

if __name__ == '__main__':
    main()
