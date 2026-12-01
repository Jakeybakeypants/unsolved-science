from fractions import Fraction as F

HOURS = 24
LOAD = F(10)
COP = F(3)
DISCHARGE_EFF = F(4, 5)
CAPACITY = F(300)
PUMP_LIMIT = F(30)


def day(stock, direct, charge, draw):
    electricity = useful_heat = waste = F(0)
    start = stock
    assert min(direct, charge, draw) >= 0
    assert direct + charge <= PUMP_LIMIT
    assert not (charge and draw)
    for _ in range(HOURS):
        assert draw <= stock
        delivered = direct + DISCHARGE_EFF * draw
        assert delivered == LOAD
        stock += charge - draw
        assert 0 <= stock <= CAPACITY
        useful_heat += delivered
        electricity += (direct + charge) / COP
        waste += (1 - DISCHARGE_EFF) * draw
    assert COP * electricity + start == useful_heat + waste + stock
    return electricity, useful_heat, stock


baseline = day(CAPACITY, LOAD, F(0), F(0))
candidate = day(CAPACITY, F(0), F(0), LOAD / DISCHARGE_EFF)
missing = baseline[2] - candidate[2]
restored = day(candidate[2], LOAD, missing / HOURS, F(0))
print(f'24-hour useful heat in both runs: {baseline[1]} kWh thermal')
print(f'24-hour electricity: baseline {baseline[0]}, candidate {candidate[0]} kWh')
print(f'End inventory: baseline {baseline[2]}, candidate {candidate[2]} kWh thermal')
assert baseline[0] == 80 and candidate[0] == 0 and missing == 300
assert baseline[1] == candidate[1] == restored[1] == 240
assert restored[2] == baseline[2] == CAPACITY
recovery_cost = restored[0] - baseline[0]
assert recovery_cost == 100
assert candidate[0] + restored[0] == 180 and 2 * baseline[0] == 160
print('Electricity-only 24-hour score: candidate appears 100% better')
print(f'Extra electricity to restore inventory while serving the same load: {recovery_cost} kWh')
print('Equal service and equal terminal inventory over 48 hours: baseline 160, candidate 180 kWh')
print('Candidate uses 12.5% more electricity once inventory is restored')
