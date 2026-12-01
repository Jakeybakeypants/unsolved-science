from math import exp, log

L0_MM = 20
SCALE_MPA = 600
SHAPE = 5


def hazard_weight(length_mm, local_parts):
    global_parts = 20 - local_parts
    return (global_parts * L0_MM + local_parts * length_mm) / (20 * L0_MM)


def survival(stress_mpa, length_mm, local_parts):
    return exp(-hazard_weight(length_mm, local_parts) * (stress_mpa / SCALE_MPA) ** SHAPE)


def median_strength(length_mm, local_parts):
    return SCALE_MPA * (log(2) / hazard_weight(length_mm, local_parts)) ** (1 / SHAPE)


def main():
    mostly_global, mostly_local = 1, 19
    # At L0 the coefficient is exactly one for either model, so the full
    # strength distributions coincide, not just the sampled values below.
    assert hazard_weight(L0_MM, mostly_global) == hazard_weight(L0_MM, mostly_local) == 1
    gap = max(abs(survival(s, L0_MM, mostly_global) - survival(s, L0_MM, mostly_local)) for s in range(0, 1801))
    assert gap == 0
    print(f'{L0_MM} mm: identical full survival curves; max grid gap = {gap:.1f}')
    long_mm = 200
    a = survival(SCALE_MPA, long_mm, mostly_global)
    b = survival(SCALE_MPA, long_mm, mostly_local)
    m_a = median_strength(long_mm, mostly_global)
    m_b = median_strength(long_mm, mostly_local)
    assert a / b > 3000 and m_a / m_b > 1.4
    print(f'{long_mm} mm: survival at {SCALE_MPA} MPa = {a:.8f} vs {b:.8f}; ratio = {a / b:.1f}x')
    print(f'{long_mm} mm: median strength = {m_a:.2f} vs {m_b:.2f} MPa')
    print('Synthetic identifiability counterexample; not a run of the pending verifier.')


if __name__ == '__main__':
    main()
