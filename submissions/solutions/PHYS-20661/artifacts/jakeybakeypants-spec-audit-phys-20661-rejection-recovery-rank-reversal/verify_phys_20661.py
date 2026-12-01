from fractions import Fraction as Q

FEED = Q(1000)
FEED_SALT = Q(10)
FEED_WATER = FEED - FEED_SALT


def measure(product, product_salt):
    reject = FEED - product
    reject_salt = FEED_SALT - product_salt
    product_water = product - product_salt
    reject_water = reject - reject_salt
    assert min(product_salt, reject_salt, product_water, reject_water) > 0
    assert product + reject == FEED
    assert product_salt + reject_salt == FEED_SALT
    assert product_water + reject_water == FEED_WATER
    salinity = product_salt / product
    rejection = 1 - salinity / (FEED_SALT / FEED)
    recovery = product_water / FEED_WATER
    return salinity, rejection, recovery, product_water


rows = {
    'A': measure(Q(800), Q(4, 5)),
    'B': measure(Q(400), Q(1, 25)),
    'C': measure(Q(100), Q(1, 10)),
}
assert rows['A'][1] == rows['C'][1] == Q(9, 10)
assert rows['A'][3] / rows['C'][3] == 8
print('Exact comparison on a 1000 kg feed containing 10 kg salt:')
for name, (salinity, rejection, recovery, water) in rows.items():
    print(f'{name}: product salt = {1000 * salinity} g/kg; rejection = {100 * rejection}%; feed-water recovery = {100 * recovery}%; product water = {water} kg')

eligible = {
    name: row for name, row in rows.items()
    if row[0] <= Q(1, 1000) and row[2] >= Q(2, 5)
}
assert set(eligible) == {'A', 'B'}
by_rejection = max(eligible, key=lambda name: eligible[name][1])
by_recovery = max(eligible, key=lambda name: eligible[name][2])
assert (by_rejection, by_recovery) == ('B', 'A')
print('A and C tie at 90% salt rejection, but A delivers 8 times as much product water.')
print('With a 1 g/kg product salinity cap and 40% water recovery floor, A and B both qualify.')
print(f'Among those candidates, rejection selects {by_rejection}; recovery selects {by_recovery}.')
print('This is a specification counterexample, not a run against a deployed verifier.')
