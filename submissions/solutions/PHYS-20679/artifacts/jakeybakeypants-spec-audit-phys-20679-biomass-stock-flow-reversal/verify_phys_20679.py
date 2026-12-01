from fractions import Fraction as Q

# Ideal continuous culture: concentrations in g/L and time in days.
# A fixed-volume reactor receives biomass-free feed.
FEED = Q(10)
KS = Q(1)
MU_MAX = Q(1)
YIELD = Q(1, 2)


def steady_state(dilution):
    assert 0 < dilution < MU_MAX * FEED / (KS + FEED)
    substrate = KS * dilution / (MU_MAX - dilution)
    biomass = YIELD * (FEED - substrate)
    mu = MU_MAX * substrate / (KS + substrate)
    assert 0 < substrate < FEED and biomass > 0
    assert (mu - dilution) * biomass == 0
    assert dilution * (FEED - substrate) - mu * biomass / YIELD == 0
    return biomass, dilution * biomass


def main():
    baseline = steady_state(Q(1, 2))
    slow = steady_state(Q(1, 10))
    fast = steady_state(Q(2, 3))
    print('Same modeled strain, feed concentration, and reactor volume')
    print('case: dilution (1/day), biomass (g/L), harvest (g/L/day)')
    for label, dilution, values in [('baseline', Q(1, 2), baseline), ('slow', Q(1, 10), slow), ('fast', Q(2, 3), fast)]:
        print(f'{label}: {float(dilution):.6f}, {float(values[0]):.6f}, {float(values[1]):.6f}')
        if label != 'baseline':
            stock_change, flow_change = (100 * (candidate / reference - 1) for candidate, reference in zip(values, baseline))
            print(f'  Relative to baseline: biomass {float(stock_change):+.2f}%, harvest {float(flow_change):+.2f}%')
    assert slow[0] > baseline[0] > fast[0]
    assert fast[1] > baseline[1] > slow[1]
    print('Strict ranking reversal: stock scoring accepts only slow; harvest scoring accepts only fast.')
    print('This tests two interpretations of the published criterion, not a deployed verifier.')


if __name__ == '__main__':
    main()
