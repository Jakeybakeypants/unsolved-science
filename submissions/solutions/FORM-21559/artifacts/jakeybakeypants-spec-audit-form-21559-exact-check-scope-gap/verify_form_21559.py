from fractions import Fraction


def characteristic_polynomial(edges, n):
    neighbors = [[] for _ in range(n)]
    for u, v in edges:
        neighbors[u].append(v)
        neighbors[v].append(u)
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    traces = [0]
    coefficients = [1]
    for k in range(1, n + 1):
        power = [[sum(power[i][v] for v in neighbors[j]) for j in range(n)] for i in range(n)]
        traces.append(sum(power[i][i] for i in range(n)))
        numerator = -sum(coefficients[k - j] * traces[j] for j in range(1, k + 1))
        coefficient, remainder = divmod(numerator, k)
        assert remainder == 0
        coefficients.append(coefficient)
    return coefficients


def polynomial_product(left, right):
    product = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            product[i + j] += a * b
    return product


def graph_parameters(edges, n):
    assert len({tuple(sorted(edge)) for edge in edges}) == len(edges)
    assert all(0 <= u < n and 0 <= v < n and u != v for u, v in edges)
    reached = {0}
    for _ in range(n):
        for u, v in edges:
            if u in reached or v in reached:
                reached.update((u, v))
    assert len(reached) == n
    return n, len(edges), len(edges) - n + 1


n = 8
triangle_with_leaves = [(0, 1), (1, 2), (2, 0)] + [(0, v) for v in range(3, n)]
cycle = [(v, (v + 1) % n) for v in range(n)]
parameters = graph_parameters(triangle_with_leaves, n)
assert parameters == graph_parameters(cycle, n) == (8, 8, 1)

cubic = [1, -1, -7, 5]
expected = polynomial_product([1, 1], cubic) + [0] * 4
assert characteristic_polynomial(triangle_with_leaves, n) == expected


def cubic_at(x):
    return x**3 - x**2 - 7*x + 5


assert cubic_at(-3) < 0 < cubic_at(-2)
assert cubic_at(0) > 0 > cubic_at(1)
assert cubic_at(1) < 0 < cubic_at(4)
# Three disjoint sign-change intervals account for all cubic roots.
# The roots sum to 1, so the full energy is 2 - 2 times the negative cubic root.
energy_lower = 2 - 2 * (-2)
energy_upper = 2 - 2 * (-3)
assert energy_upper == n

expected_cycle = polynomial_product(polynomial_product([1, 0, -2], [1, 0, -2]), [1, 0, -4]) + [0, 0]
assert characteristic_polynomial(cycle, n) == expected_cycle
sqrt2_lower = Fraction(5, 4)
assert sqrt2_lower**2 < 2
cycle_energy_lower = 4 + 4 * sqrt2_lower
assert cycle_energy_lower == 9 > n

print(f'Both graphs are simple and connected with n, m, cycle rank = {parameters}')
print(f'Triangle with five leaves: {energy_lower} < E < {energy_upper}, hence hypoenergetic')
print(f'Eight-cycle: E = 4 + 4*sqrt(2) > {cycle_energy_lower}, hence not hypoenergetic')
print('An exact positive instance cannot establish uniform hypoenergeticity even at fixed order and cycle rank.')
