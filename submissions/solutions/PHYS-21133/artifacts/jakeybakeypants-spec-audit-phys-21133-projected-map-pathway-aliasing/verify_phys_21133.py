from math import exp, fsum, log, sqrt

# Energies are in kBT. The two coordinates have fixed chemical labels:
# phosphoryl rearrangement and proton transfer. Only one changes per edge.
reactant, first_phosphoryl, first_proton, product = (0, 0), (1, 0), (0, 1), (1, 1)
edges = ((reactant, first_phosphoryl), (first_phosphoryl, product),
         (reactant, first_proton), (first_proton, product))
reference = {reactant: 0.0, first_phosphoryl: 8.0, first_proton: 14.0, product: 0.0}
reversed_order = reference | {first_phosphoryl: 14.0, first_proton: 8.0}


def projected_map(energy):
    free = [-log(fsum(exp(-value) for state, value in energy.items() if sum(state) == q))
            for q in range(3)]
    return tuple(value - free[0] for value in free)


def barrier(energy, middle):
    path = (reactant, middle, product)
    assert all(edge in edges for edge in zip(path, path[1:]))
    return max(energy[state] for state in path) - energy[reactant]


def rmse(candidate, target):
    return sqrt(fsum((a - b) ** 2 for a, b in zip(candidate, target)) / len(target))


target = projected_map(reference)
wrong_map = projected_map(reversed_order)
# Illustrative baseline for a scoring rule allowed by the written criteria.
baseline = (target[0], target[1] + 1.0, target[2])
wrong_rmse = rmse(wrong_map, target)
baseline_rmse = rmse(baseline, target)
ref_gap = barrier(reference, first_phosphoryl) - barrier(reference, first_proton)
wrong_gap = barrier(reversed_order, first_phosphoryl) - barrier(reversed_order, first_proton)
assert wrong_map == target
assert wrong_rmse == 0.0 < baseline_rmse
assert ref_gap == -6.0 and wrong_gap == 6.0
print('Both projected maps:', tuple(round(value, 9) for value in target))
print(f'Projected RMSE: wrong pathway = {wrong_rmse:.6f}; illustrative baseline = {baseline_rmse:.6f} kBT')
print(f'Barrier gap (phosphoryl-first minus proton-first): reference = {ref_gap:+.1f}; wrong model = {wrong_gap:+.1f} kBT')
print(f'Gap error = {abs(wrong_gap - ref_gap):.1f} kBT despite perfect projected agreement')
