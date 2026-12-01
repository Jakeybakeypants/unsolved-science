from fractions import Fraction as F


def fuel_intensity(total_ghg, fuel_mj, coproduct_mj, fuel_price, coproduct_price, basis):
    if basis == 'energy':
        fuel_weight, coproduct_weight = fuel_mj, coproduct_mj
    elif basis == 'economic':
        fuel_weight = fuel_mj * fuel_price
        coproduct_weight = coproduct_mj * coproduct_price
    else:
        raise ValueError('Unknown allocation basis')
    fuel_ghg = F(total_ghg) * fuel_weight / (fuel_weight + coproduct_weight)
    coproduct_ghg = F(total_ghg) * coproduct_weight / (fuel_weight + coproduct_weight)
    assert fuel_ghg + coproduct_ghg == total_ghg
    return fuel_ghg / fuel_mj


# Synthetic joint inventories: g CO2e, fuel MJ, coproduct MJ, prices per MJ.
# Both runs use the same inventories, prices and functional unit.
candidate = (12000, 100, 100, F(1), F(1, 4))
baseline = (7000, 100, 0, F(1), F(1, 4))
results = []
for basis in ('energy', 'economic'):
    score = fuel_intensity(*candidate, basis)
    reference = fuel_intensity(*baseline, basis)
    improvement = 100 * (reference - score) / reference
    results.append((score, reference))
    print(f'{basis}: candidate={float(score):.1f}, baseline={float(reference):.1f} g CO2e/MJ fuel; improvement={float(improvement):+.2f}%; beats baseline={score < reference}')

assert results == [(F(60), F(70)), (F(96), F(70))]
assert results[0][0] < results[0][1] == results[1][1] < results[1][0]
print('The baseline verdict reverses with no change in inventory, prices or functional unit; both allocations conserve total GHG.')
