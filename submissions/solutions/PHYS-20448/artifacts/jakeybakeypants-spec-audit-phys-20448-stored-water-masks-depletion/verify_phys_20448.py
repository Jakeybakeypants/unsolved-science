def run(capture_g_per_h, stock_g, hours):
    inlet_g_per_h = 100
    target_g_per_h = 50
    initial_stock_g = stock_g
    product = []
    exhaust = []
    for _ in range(hours):
        exhaust.append(inlet_g_per_h - capture_g_per_h)
        stock_g += capture_g_per_h
        delivered_g = min(target_g_per_h, stock_g)
        stock_g -= delivered_g
        product.append(delivered_g)
    depletion_g = initial_stock_g - stock_g
    net_air_g = hours * inlet_g_per_h - sum(exhaust)
    assert net_air_g == sum(product) - depletion_g
    return product, net_air_g, depletion_g


def main():
    window_h = 48
    rate_g_per_h = 50
    fresh = run(rate_g_per_h, 0, window_h)
    preloaded = run(0, rate_g_per_h * window_h, window_h)
    assert fresh[0] == preloaded[0] == [rate_g_per_h] * window_h
    assert fresh[1:] == (2400, 0)
    assert preloaded[1:] == (0, 2400)
    for label, result in [('Atmospheric capture', fresh), ('Preloaded dispenser', preloaded)]:
        product, net_air_g, depletion_g = result
        print(f'{label}: {sum(product)} g dispensed over {window_h} h, {min(product)} g/h minimum hourly delivery, {net_air_g} g net removed from air, {depletion_g} g inventory depleted')
    next_fresh = run(rate_g_per_h, 0, 24)
    next_preloaded = run(0, 0, 24)
    assert sum(next_fresh[0]) == 1200 and sum(next_preloaded[0]) == 0
    print(f'Next 24 h without refilling: {sum(next_fresh[0])} g versus {sum(next_preloaded[0])} g dispensed')
    print('At 50 g/h, preloading 50 g per test hour matches any finite outlet-only test window without harvesting water.')


if __name__ == '__main__':
    main()
