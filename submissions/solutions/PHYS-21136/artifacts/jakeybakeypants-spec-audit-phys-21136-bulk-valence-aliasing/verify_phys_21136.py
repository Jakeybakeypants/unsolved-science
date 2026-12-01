from fractions import Fraction

# L is a monoanionic ligand. Each tuple contains the formal Mg oxidation
# states and the ligand count for one formula unit or metal atom.
species = {'Mg2L2': ((1, 1), 2), 'Mg metal': ((0,), 0), 'MgL2': ((2,), 2)}


def measure(amounts):
    mg = ligands = oxidation_sum = electrons = mg_i = 0
    for name, count in amounts.items():
        states, ligand_count = species[name]
        mg += count * len(states)
        ligands += count * ligand_count
        oxidation_sum += count * sum(states)
        electrons += count * sum(2 - state for state in states)
        mg_i += count * states.count(1)
    bulk = (mg, ligands, Fraction(oxidation_sum, mg), electrons)
    return bulk, Fraction(mg_i, mg)


reference = (200, 200, Fraction(1), 200)
fractions = set()
for extent in range(101):
    amounts = {'Mg2L2': 100 - extent, 'Mg metal': extent, 'MgL2': extent}
    bulk, fraction = measure(amounts)
    assert bulk == reference
    fractions.add(fraction)
    if extent in (0, 50, 100):
        print(f'Disproportionation: {extent}% | Mg atoms: {bulk[0]} | L units: {bulk[1]} | mean Mg oxidation state: +{bulk[2]} | ideal electrons to Mg(II): {bulk[3]} | Mg(I) fraction: {fraction:.0%}')

assert len(fractions) == 101 and min(fractions) == 0 and max(fractions) == 1
print('Exact ambiguity: 101 distinct Mg(I) fractions from 0% to 100% give the same bulk readout.')
