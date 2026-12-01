from fractions import Fraction


def audit(n):
    k = 2 * n + 1
    modes = range(-n, n + 1)
    shifts = {-k, k, -(k + 1), k + 1}

    def entry(out_mode, in_mode):
        kinetic = in_mode**2 if out_mode == in_mode else 0
        return kinetic + int(out_mode - in_mode in shifts)

    mismatches = sum(
        entry(i, j) != (j**2 if i == j else 0)
        for i in modes for j in modes
    )
    projected = sum(entry(1, j) * entry(j, 0) for j in modes)
    # This sum is exhaustive: H applied to mode zero is supported on shifts.
    full = sum(entry(1, j) * entry(j, 0) for j in shifts)
    paths = sorted(j for j in shifts if entry(1, j) * entry(j, 0))
    assert (mismatches, projected, full) == (0, 0, 2)
    assert paths == [-k, k + 1]

    # Exact Rayleigh quotient on a three-mode trial vector.
    trial = {0: k**2, -k: -1, k: -1}
    energy = sum(a * entry(i, j) * b for i, a in trial.items() for j, b in trial.items())
    rayleigh = Fraction(energy, sum(a**2 for a in trial.values()))
    assert rayleigh == Fraction(-2 * k**2, k**4 + 2) < 0
    print(f'N={n}, K={k}: {mismatches} mismatches in {(2*n+1)**2} exact matrix entries')
    print(f'  Two-step coefficient 0 to 1: projected={projected}, full={full}, intermediate modes={paths}')
    print(f'  Projected lowest eigenvalue=0; full lowest eigenvalue <= {rayleigh} < 0')


if __name__ == '__main__':
    for cutoff in (1, 8, 32, 128):
        audit(cutoff)
