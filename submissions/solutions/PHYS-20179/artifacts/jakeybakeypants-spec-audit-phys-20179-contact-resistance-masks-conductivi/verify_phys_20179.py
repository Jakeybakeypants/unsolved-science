from math import isclose


def main():
    length = 100e-6
    area = 1e-8
    apparent_k = 750.0
    cutoff = 2000.0
    total_r = length / (apparent_k * area)
    candidates = (1000.0, 3000.0)
    powers = (-0.03, -0.01, 0.005, 0.01, 0.02, 0.03)
    sweeps = []
    longer_drops = []
    for k in candidates:
        specimen_r = length / (k * area)
        contact_r = (total_r - specimen_r) / 2
        assert contact_r > 0
        predicted = [q * (specimen_r + 2 * contact_r) for q in powers]
        measured = [q * total_r for q in powers]
        assert all(isclose(p, m, rel_tol=1e-12) for p, m in zip(predicted, measured))
        inferred = length / (area * (predicted[-1] / powers[-1]))
        assert isclose(inferred, apparent_k, rel_tol=1e-12)
        sweeps.append(predicted)
        longer_drops.append(powers[-1] * (2 * specimen_r + 2 * contact_r))
        print(f'Intrinsic k={k:.0f} W/(m K), each contact R={contact_r:.6f} K/W, assembly-inferred k={inferred:.0f} W/(m K)')
        print(f'At 0.03 W: specimen-face drop={powers[-1] * specimen_r:.6f} K, external drop={predicted[-1]:.6f} K')
    gap = max(abs(a - b) for a, b in zip(*sweeps))
    assert gap < 1e-12
    assert candidates[0] < cutoff < candidates[1]
    separation = abs(longer_drops[0] - longer_drops[1])
    assert separation > 0.19
    print(f'Maximum external temperature-drop difference across {len(powers)} signed powers: {gap:.3e} K')
    print(f'Identical screening residuals imply opposite decisions at an illustrative intrinsic-k cutoff of {cutoff:.0f} W/(m K)')
    print(f'Doubling specimen length at fixed area and unchanged contacts separates the predictions by {separation:.6f} K at 0.03 W')


if __name__ == '__main__':
    main()
