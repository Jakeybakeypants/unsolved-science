from math import cos, exp, pi, sin

L = 1e-3  # slab thickness, m
C0 = 1.0  # total hydrogen at the left face, mol/m^3
MODELS = ((2e-10, 1.0), (2e-9, 19.0))  # lattice diffusivity, trap-to-lattice ratio


def predict(model, x, t):
    d_lattice, beta = model
    storage = 1 + beta
    d_eff = d_lattice / storage
    decay = exp(-pi**2 * d_eff * t / L**2)
    total = C0 * (1 - x / L - 0.2 * sin(pi * x / L) * decay)
    grad_total = -C0 / L * (1 + 0.2 * pi * cos(pi * x / L) * decay)
    lattice = total / storage
    flux = -d_lattice * grad_total / storage
    inventory = C0 * L * (0.5 - 0.4 / pi * decay)
    return total, flux, inventory, lattice


# Both runs use the same prescribed total concentrations at the faces.
# The analytic solution has a common steady gradient and one decaying mode.
errors = [0.0, 0.0, 0.0]
for j in range(201):
    t = 100.0 * j
    for i in range(101):
        x = L * i / 100
        a, b = (predict(model, x, t) for model in MODELS)
        for k in range(3):
            errors[k] = max(errors[k], abs(a[k] - b[k]))

assert errors[0] < 1e-14
assert errors[1] < 1e-20
assert errors[2] < 1e-17
names = ('total concentration (mol/m^3)', 'flux (mol/m^2/s)', 'inventory (mol/m^2)')
for name, error in zip(names, errors):
    print(f'Max absolute difference in {name}: {error:.3e}')

for label, (d_lattice, beta) in zip(('A', 'B'), MODELS):
    _, _, _, lattice = predict((d_lattice, beta), L / 2, 1000.0)
    print(f'{label}: D_lattice={d_lattice:.3e} m^2/s, D_eff={d_lattice / (1 + beta):.3e} m^2/s, beta={beta:g}, midpoint C_lattice={lattice:.6g} mol/m^3')

ratio = MODELS[1][0] / MODELS[0][0]
assert abs(ratio - 10.0) < 1e-12
print(f'Lattice diffusivities differ by {ratio:g}x despite indistinguishable observables.')
print('This is structural: with C_total=(1+beta)*C_lattice, the evolution and flux depend only on D_lattice/(1+beta) under the stated total-concentration boundary conditions.')
