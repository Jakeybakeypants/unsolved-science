from math import fsum, isclose, sqrt

# Steady plane-strain slab model, with no entry or exit tension.
# x runs from exit to entry. The thin-gap profile is h = h0 + x*x/R.
# P = p/Y, where Y is the constant plane-strain flow stress difference.
# With z = x/L, force balance gives dP/dz = (z + sign*beta*P)/H.
# H = h/h0, beta = 2*mu*L/h0, and sign changes at the neutral point.
H0 = 0.002
H1 = 0.003
R = 0.1
WIDTH = 0.1
L = sqrt(R * (H1 - H0))
BASE_Y = 200e6
MU_A = 0.12
MU_B = 0.35


def profile(mu, n):
    beta = 2 * mu * L / H0
    gap_ratio = (H1 - H0) / H0

    def rhs(z, p, sign):
        return (2 * gap_ratio * z + sign * beta * p) / (1 + gap_ratio * z * z)

    def branch(start, step, sign):
        p = 1.0
        values = [p]
        for i in range(n):
            z = start + i * step
            k1 = rhs(z, p, sign)
            k2 = rhs(z + step / 2, p + step * k1 / 2, sign)
            k3 = rhs(z + step / 2, p + step * k2 / 2, sign)
            k4 = rhs(z + step, p + step * k3, sign)
            p += step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            values.append(p)
        return values

    exit_branch = branch(0, 1 / n, 1)
    entry_branch = branch(1, -1 / n, -1)[::-1]
    differences = [a - b for a, b in zip(exit_branch, entry_branch)]
    assert differences[0] < 0 < differences[-1]
    assert all(a < b for a, b in zip(differences, differences[1:]))
    i = next(j for j in range(n) if differences[j + 1] >= 0)
    fraction = -differences[i] / (differences[i + 1] - differences[i])
    z_neutral = (i + fraction) / n
    pressure = [min(a, b) for a, b in zip(exit_branch, entry_branch)]
    assert pressure[0] == pressure[-1] == 1.0
    # Integrate the joined piecewise-linear branches, splitting at the crossing.
    p_neutral = exit_branch[i] + fraction * (exit_branch[i + 1] - exit_branch[i])
    cells = [(pressure[j] + pressure[j + 1]) / (2 * n) for j in range(n) if j != i]
    cells.append(fraction * (pressure[i] + p_neutral) / (2 * n))
    cells.append((1 - fraction) * (p_neutral + pressure[i + 1]) / (2 * n))
    mean_pressure = fsum(cells)
    # Constant strip volume flux and strip speed equal to roll speed at neutral.
    forward_slip = gap_ratio * z_neutral * z_neutral
    return mean_pressure, z_neutral, forward_slip


def compare(n):
    a = profile(MU_A, n)
    b = profile(MU_B, n)
    target = WIDTH * L * BASE_Y * a[0]
    alternate_y = target / (WIDTH * L * b[0])
    fitted = WIDTH * L * alternate_y * b[0]
    return a, b, target, alternate_y, fitted


coarse = compare(1000)
a, b, target, alternate_y, fitted = compare(4000)
assert isclose(target, coarse[2], rel_tol=2e-6)
assert isclose(alternate_y, coarse[3], rel_tol=2e-6)
assert abs(a[2] - coarse[0][2]) < 2e-6
assert abs(b[2] - coarse[1][2]) < 2e-6
assert isclose(target, fitted, rel_tol=1e-12)
assert 0 < alternate_y < BASE_Y
assert abs(a[2] - b[2]) > 0.02
print('Synthetic force-only check at one pass, not a repository verifier:')
for name, mu, strength, force, result in (
    ('Reference', MU_A, BASE_Y, target, a),
    ('Force-matched', MU_B, alternate_y, fitted, b),
):
    print(f'{name}: mu={mu:.2f}, Y={strength / 1e6:.3f} MPa, force={force:.6f} N, neutral position={result[1] * L * 1000:.3f} mm from exit, forward slip={100 * result[2]:.4f}%')
print(f'Force difference: {abs(target - fitted):.3e} N')
print(f'Forward-slip difference: {100 * abs(a[2] - b[2]):.4f} percentage points')
print('Mesh refinement checks passed: 1000 versus 4000 intervals.')
