from fractions import Fraction as F

# Feed-derived elemental masses in mg. No initial nutrient inventory is credited.
FEED = {'N': 800, 'P': 100}

def simulate(uptake, capture):
    result = {}
    for element, feed in FEED.items():
        assimilated = feed * uptake
        dissolved = feed - assimilated
        product = assimilated * capture
        retained_biomass = assimilated - product
        assert min(dissolved, product, retained_biomass) >= 0
        assert dissolved + product + retained_biomass == feed
        removal = (feed - dissolved) / feed
        recovery = product / feed
        result[element] = (removal, recovery, dissolved, product, retained_biomass)
    return result

cases = {
    'illustrative baseline': simulate(F(3, 5), F(4, 5)),
    'poor harvest': simulate(F(9, 10), F(1, 20)),
    'good harvest': simulate(F(9, 10), F(4, 5)),
}
print('Specification counterexample, not a run of the pending adapter')
for element in FEED:
    print(f'{element}: {FEED[element]} mg feed')
    for name, results in cases.items():
        removal, recovery, dissolved, product, retained = results[element]
        print(f'  {name}: removal={float(removal):.1%}, recovery={float(recovery):.1%}; dissolved/product/retained={float(dissolved):g}/{float(product):g}/{float(retained):g} mg')
    base = cases['illustrative baseline'][element]
    poor = cases['poor harvest'][element]
    good = cases['good harvest'][element]
    assert poor[0] - base[0] == F(3, 10)
    assert base[1] - poor[1] == F(87, 200)
    assert poor[2] == good[2]
    assert good[1] == 16 * poor[1]
    assert poor[1] < base[1] < good[1]
print('PROOF: for both elements, poor harvest gains 30 percentage points on removal but loses 43.5 on recovery. Identical dissolved endpoints conceal a 16-fold difference in harvested recovery.')
