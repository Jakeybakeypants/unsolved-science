from fractions import Fraction


def route(domestic_to_furnace):
    x = domestic_to_furnace
    # Rows: domestic recovered scrap, imported secondary metal.
    # Columns: domestic furnace charge, exports.
    return ((x, 60 - x), (40 - x, x))


def observables(flows):
    assert all(value >= 0 for row in flows for value in row)
    domestic_collection, imports = map(sum, flows)
    secondary_charge, exports = map(sum, zip(*flows))
    primary_charge = 60
    output = primary_charge + secondary_charge
    retirements = 100
    uncollected = retirements - domestic_collection
    assert uncollected >= 0
    assert primary_charge + imports == exports + uncollected + output - retirements
    return (domestic_collection, imports, secondary_charge, exports,
            primary_charge, output, retirements, uncollected)


def domestic_origin_share(flows):
    return Fraction(flows[0][0], observables(flows)[5])


low, high = route(0), route(40)
reported = observables(low)
assert reported == (60, 40, 40, 60, 60, 100, 100, 40)
assert all(observables(route(x)) == reported for x in range(41))
low_share, high_share = map(domestic_origin_share, (low, high))
error_floor = (high_share - low_share) / 2
assert (low_share, high_share, error_floor) == (0, Fraction(2, 5), Fraction(1, 5))
print('Identical aggregate observations in tonnes:', reported)
print('Order: collection, imports, secondary charge, exports, primary charge, output, retirements, uncollected')
print('Origin-by-destination tables:', low, 'versus', high)
print('Aggregate maximum absolute residual:', max(abs(a - b) for a, b in zip(observables(low), observables(high))))
print(f'Domestic-origin recycled share of output: {low_share:.0%} versus {high_share:.0%}')
print(f'Minimum worst-case error of any point estimate from these aggregates: {100 * error_floor:.0f} percentage points')
