from fractions import Fraction


def waste_factor(feed, reaction_solvent, purification_solvent, product, include_purification):
    # Single-pass process: no recycle, coproduct credit, or inventory change.
    # Product is tracked as the same 1 kg of target material at both boundaries.
    # Purification removes contaminants without losing target material.
    inputs = feed + reaction_solvent
    if include_purification:
        inputs += purification_solvent
    waste = inputs - product
    assert waste >= 0
    assert inputs == waste + product
    return Fraction(waste, product)


baseline = (2, 8, 2, 1)
candidate = (2, 2, 30, 1)
reaction_base = waste_factor(*baseline, include_purification=False)
reaction_candidate = waste_factor(*candidate, include_purification=False)
full_base = waste_factor(*baseline, include_purification=True)
full_candidate = waste_factor(*candidate, include_purification=True)
reaction_reduction = 100 * (reaction_base - reaction_candidate) / reaction_base
full_increase = 100 * (full_candidate - full_base) / full_base
assert (reaction_base, reaction_candidate) == (9, 3)
assert (full_base, full_candidate) == (11, 33)
assert reaction_candidate < reaction_base and full_candidate > full_base
print(f'Reaction-only waste in kg per kg target: baseline {reaction_base}, candidate {reaction_candidate}; reduction {float(reaction_reduction):.2f}%')
print(f'Through isolation, waste in kg per kg target: baseline {full_base}, candidate {full_candidate}; increase {float(full_increase):.2f}%')
print('Rank reversal: the same deterministic mass balances and product quantity give opposite baseline comparisons.')
