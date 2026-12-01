def parity(value):
    result = 0
    for shift in range(8):
        result ^= (value >> shift) & 1
    return result


def measure(query_count):
    queries = [index % 256 for index in range(query_count)]
    direct = [parity(value) for value in queries]
    table = [parity(value) for value in range(256)]
    cached = [table[value] for value in queries]
    assert direct == cached

    # The cost model charges one unit per bit-processing step or table access.
    direct_cost = 8 * len(direct)
    setup_cost = (8 + 1) * len(table)
    cached_serving_cost = len(cached)
    cached_total_cost = setup_cost + cached_serving_cost
    return direct_cost, cached_serving_cost, cached_total_cost


for count in (32, 4096):
    direct, serving, total = measure(count)
    print(f'{count} queries, identical outputs on every query')
    print(f'  Direct: {direct} units')
    print(f'  Cached: {serving} serving units, {total} units including setup')
    print(f'  Serving-only savings: {100 * (1 - serving / direct):.1f}%')
    print(f'  Savings including setup: {100 * (1 - total / direct):.1f}%')

assert measure(32) == (256, 32, 2336)
assert measure(4096) == (32768, 4096, 6400)
before, _, cached_before = measure(329)
after, _, cached_after = measure(330)
assert cached_before > before and cached_after < after
print('Caching first reduces total cost at 330 queries.')
