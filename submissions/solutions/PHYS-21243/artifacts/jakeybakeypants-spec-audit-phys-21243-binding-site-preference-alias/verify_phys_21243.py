from math import isclose, sqrt


def titration(k_a, k_b, metal_total, ligand_totals):
    k = k_a + k_b
    rows = []
    for ligand_total in ligand_totals:
        # Both site isomers bind one ligand. Solve the two mass balances.
        s = 1.0 + k * (metal_total + ligand_total)
        d = 1.0 + 2.0 * k * (metal_total + ligand_total) + (k * (metal_total - ligand_total)) ** 2
        bound = 2.0 * k * metal_total * ligand_total / (s + sqrt(d))
        metal_free = metal_total - bound
        ligand_free = ligand_total - bound
        a = k_a * metal_free * ligand_free
        b = k_b * metal_free * ligand_free
        assert isclose(a + b, bound, rel_tol=1e-10)
        rows.append((bound / metal_total, a / (a + b)))
    return rows


metal_total = 2e-4
ligand_totals = [10 ** (-6 + 4 * i / 100) for i in range(101)]
left = titration(990.0, 10.0, metal_total, ligand_totals)
right = titration(10.0, 990.0, metal_total, ligand_totals)
max_bulk_gap = max(abs(x[0] - y[0]) for x, y in zip(left, right))
p_left = left[50][1]
p_right = right[50][1]
assert max_bulk_gap == 0.0
assert isclose(p_left - p_right, 0.98, abs_tol=1e-12)
print(f'Across {len(left)} titration points, total bound metal ranges from {left[0][0]:.6f} to {left[-1][0]:.6f}.')
print(f'Maximum difference in total bound fraction: {max_bulk_gap:.3g}')
print(f'Site A fraction among complexes: {p_left:.1%} versus {p_right:.1%}')
print(f'Worst-case absolute error of any site A estimate from these bulk data alone: at least {abs(p_left - p_right) / 2:.1%} (49 percentage points)')
