from fractions import Fraction


def dispatch(curtail_a, curtail_b):
    """Compute active-power flows on two lossless radial feeders."""
    assert 0 <= curtail_a <= 12
    assert 0 <= curtail_b <= 4
    flow_a = 12 - curtail_a
    flow_b = 4 - curtail_b
    return {
        'flexibility_mw': curtail_a + curtail_b,
        'substation_import_mw': flow_a + flow_b,
        'cost_eur': 30 * curtail_a + 5 * curtail_b,
        'feeder_a_mw': flow_a,
        'feeder_b_mw': flow_b,
        'overload_mw': max(0, flow_a - 10, flow_b - 10),
    }


def passes_aggregate_benchmark(candidate, baseline):
    return (
        candidate['flexibility_mw'] == baseline['flexibility_mw']
        and candidate['substation_import_mw'] == baseline['substation_import_mw']
        and candidate['cost_eur'] < baseline['cost_eur']
    )


baseline = dispatch(2, 0)
candidate = dispatch(0, 2)
assert passes_aggregate_benchmark(candidate, baseline)
assert dispatch(0, 0)['overload_mw'] == candidate['overload_mw'] == 2
assert baseline['overload_mw'] == 0
saving = 1 - Fraction(candidate['cost_eur'], baseline['cost_eur'])
assert saving == Fraction(5, 6)
assert candidate['feeder_a_mw'] == Fraction(6, 5) * 10

print('One-hour lossless radial benchmark with two 10 MW feeder limits')
print('Feasible baseline', baseline)
print('Wrong-feeder bid', candidate)
print(f'Aggregate benchmark accepts the bid and reports {float(saving):.2%} lower cost')
print('Feeder A remains at 12 MW, 120% of its rating, with zero overload relief')
