from math import isclose, pi

area = pi * (2e-6)**2
length = 0.010
forces = [i * 1e-5 for i in range(1, 21)]
observed = {'control': 200.0, 'treatment': 160.0}
worlds = {'gain': 15e9, 'loss': 8e9}
curves = {}

for world, treatment_modulus in worlds.items():
    moduli = {'control': 10e9, 'treatment': treatment_modulus}
    curves[world] = {}
    recovered = {}
    print(f'World: {world}')
    for group, modulus in moduli.items():
        grip = observed[group] - length / (area * modulus)
        assert grip > 0
        def displacement(force, gauge_length):
            return force * (grip + gauge_length / (area * modulus))
        curve = [displacement(force, length) for force in forces]
        curves[world][group] = curve
        compliance_one = curve[-1] / forces[-1]
        compliance_two = displacement(forces[-1], 2 * length) / forces[-1]
        recovered[group] = length / (area * (compliance_two - compliance_one))
        assert isclose(recovered[group], modulus, rel_tol=1e-12)
        print(f'  {group}: grip compliance {grip:.3f} m/N; displacement at peak force {1e6 * curve[-1]:.3f} um; two-length modulus {recovered[group] / 1e9:.3f} GPa')
    intrinsic_change = recovered['treatment'] / recovered['control'] - 1
    print(f'  Intrinsic modulus change: {intrinsic_change:+.1%}')

max_delta = max(abs(a - b) for group in observed for a, b in zip(curves['gain'][group], curves['loss'][group]))
assert max_delta < 1e-15
apparent = {group: length / (area * (curve[-1] / forces[-1])) for group, curve in curves['gain'].items()}
apparent_change = apparent['treatment'] / apparent['control'] - 1
assert isclose(apparent_change, 0.25, rel_tol=1e-12)
print(f'Maximum pointwise cross-world difference at 10 mm: {max_delta:.3e} m')
print(f'Apparent modulus change from crosshead data in both worlds: {apparent_change:+.1%}')