from math import cos, exp, hypot, pi, sin

R_EQ = 2.4
DEPTH = 1.5
WIDTH = 1.3


def targets(r):
    z = exp(-WIDTH * (r - R_EQ))
    lower = DEPTH * (z * z - 2 * z)
    gap = 2.0 + 0.4 * exp(-((r - R_EQ) ** 2))
    return lower, lower + gap


def hamiltonian(r, amplitude):
    lower, upper = targets(r)
    gap = upper - lower
    theta = amplitude * exp(-((r - R_EQ) ** 2))
    s, c = sin(theta), cos(theta)
    return lower + gap * s * s, -gap * s * c, lower + gap * c * c


def eigenvalues(h, shift=0.0):
    ligand, coupling, f_level = h
    f_level += shift
    center = (ligand + f_level) / 2
    radius = hypot((ligand - f_level) / 2, coupling)
    return center - radius, center + radius


def main():
    amplitudes = (pi / 12, pi / 4)
    max_error = 0.0
    for i in range(601):
        r = 1.5 + i / 100
        expected = targets(r)
        for amplitude in amplitudes:
            observed = eigenvalues(hamiltonian(r, amplitude))
            max_error = max(max_error, *(abs(a - b) for a, b in zip(observed, expected)))
    assert max_error < 1e-12
    print(f'Maximum error against either shared energy curve: {max_error:.3e} eV over 601 geometries')
    print(f'Shared equilibrium distance: {R_EQ:.2f} angstrom; shared well depth: {DEPTH:.2f} eV')
    responses = []
    step = 1e-4
    for label, amplitude in zip(('A', 'B'), amplitudes):
        h = hamiltonian(R_EQ, amplitude)
        weight = sin(amplitude) ** 2
        response = (eigenvalues(h, step)[0] - eigenvalues(h, -step)[0]) / (2 * step)
        assert abs(weight - response) < 1e-8
        responses.append(response)
        print(f'Model {label}: equilibrium 4f weight = {weight:.6f}; response to the same 4f level shift = {response:.6f} eV/eV')
    difference = abs(responses[1] - responses[0])
    assert difference > 0.43
    print(f'Identical unperturbed energy curves, but 4f responses differ by {100 * difference:.2f} percentage points')


if __name__ == '__main__':
    main()
