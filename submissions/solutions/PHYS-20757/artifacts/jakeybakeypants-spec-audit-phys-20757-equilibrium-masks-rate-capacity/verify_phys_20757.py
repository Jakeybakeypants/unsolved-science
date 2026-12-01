from fractions import Fraction as F

NOMINAL_CAPACITY_AH = F(1)
FULL_OCV_V = F('4.2')
OCV_DROP_PER_AH = F(1)
CUTOFF_V = F(3)
LOW_CURRENT_A = F('0.1')
HIGH_CURRENT_A = F(2)
RESISTANCES_OHM = (F('0.05'), F('0.5'))


def delivered(resistance_ohm, current_a):
    start_voltage = FULL_OCV_V - current_a * resistance_ohm
    cutoff_capacity = (start_voltage - CUTOFF_V) / OCV_DROP_PER_AH
    capacity_ah = max(F(0), min(NOMINAL_CAPACITY_AH, cutoff_capacity))
    energy_wh = start_voltage * capacity_ah - OCV_DROP_PER_AH * capacity_ah ** 2 / 2
    return capacity_ah, energy_wh


def main():
    equilibrium = [delivered(r, F(0)) for r in RESISTANCES_OHM]
    low_rate = [delivered(r, LOW_CURRENT_A) for r in RESISTANCES_OHM]
    high_rate = [delivered(r, HIGH_CURRENT_A) for r in RESISTANCES_OHM]

    assert equilibrium[0] == equilibrium[1] == (F(1), F('3.7'))
    assert low_rate[0][0] == low_rate[1][0] == F(1)
    assert high_rate == [(F(1), F('3.6')), (F('0.2'), F('0.62'))]

    print('Both cells have the same full open-circuit voltage curve by construction.')
    print('Both have 1.000 Ah nominal capacity and 3.700 Wh equilibrium energy.')
    for index, resistance in enumerate(RESISTANCES_OHM):
        print(f'{float(resistance):.2f} ohm: '
              f'{float(low_rate[index][0]):.3f} Ah at 0.1 A, '
              f'{float(high_rate[index][0]):.3f} Ah and '
              f'{float(high_rate[index][1]):.3f} Wh at 2 A')
    capacity_ratio = high_rate[0][0] / high_rate[1][0]
    energy_ratio = high_rate[0][1] / high_rate[1][1]
    print(f'With a 3.0 V cutoff, the 2 A capacity differs {float(capacity_ratio):.1f}x '
          f'and delivered energy differs {float(energy_ratio):.2f}x.')


if __name__ == '__main__':
    main()
