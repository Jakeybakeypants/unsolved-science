def hamiltonian(states):
    index = {state: i for i, state in enumerate(states)}
    size = len(states)
    matrix = [[0] * size for _ in states]
    for j, state in enumerate(states):
        matrix[j][j] = 6 * (((state & 3) == 3) + ((state & 12) == 12))
        for source, target in ((0, 2), (2, 0), (1, 3), (3, 1)):
            if not (state & (1 << source)) or state & (1 << target):
                continue
            removed = state ^ (1 << source)
            parity = (state & ((1 << source) - 1)).bit_count()
            parity += (removed & ((1 << target) - 1)).bit_count()
            final = removed | (1 << target)
            matrix[index[final]][j] += 2 if parity % 2 else -2
    return matrix


def characteristic(matrix):
    n = len(matrix)
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    traces = [0]
    for _ in range(n):
        power = [[sum(power[i][k] * matrix[k][j] for k in range(n))
                  for j in range(n)] for i in range(n)]
        traces.append(sum(power[i][i] for i in range(n)))
    coefficients = [1]
    for k in range(1, n + 1):
        numerator = -sum(coefficients[k - j] * traces[j] for j in range(1, k + 1))
        value, remainder = divmod(numerator, k)
        assert remainder == 0
        coefficients.append(value)
    return coefficients


def from_roots(roots):
    coefficients = [1]
    for root in roots:
        result = [0] * (len(coefficients) + 1)
        for i, value in enumerate(coefficients):
            result[i] += value
            result[i + 1] -= root * value
        coefficients = result
    return coefficients


spectra = {1: [-2, -2, 2, 2], 2: [-2, 0, 0, 0, 6, 8], 3: [4, 4, 8, 8]}
for count, roots in spectra.items():
    states = [state for state in range(16) if state.bit_count() == count]
    assert characteristic(hamiltonian(states)) == from_roots(roots)
    print(f'N={count}: exact spectrum {roots}')

# Orbital order: site 0 up, site 0 down, site 1 up, site 1 down.
# The unique N=2, Sz=1 state fixes the triplet energy by spin symmetry.
polarized_states = [5]
triplet_sector = hamiltonian(polarized_states)
assert triplet_sector == [[0]]
e1, e2, e3 = (min(spectra[count]) for count in (1, 2, 3))
assert spectra[2].count(e2) == 1 and e2 < triplet_sector[0][0]
charge_gap = e3 + e1 - 2 * e2
spin_gap = triplet_sector[0][0] - e2
threshold = 4
assert charge_gap == 6 and spin_gap == 2
assert charge_gap >= threshold > spin_gap
print(f'Charge gap = {charge_gap}; gap >= {threshold}: {charge_gap >= threshold}')
print(f'Spin gap = {spin_gap}; gap >= {threshold}: {spin_gap >= threshold}')
print('Same Hamiltonian, filling, and exact arithmetic; opposite results when only the observable changes.')
