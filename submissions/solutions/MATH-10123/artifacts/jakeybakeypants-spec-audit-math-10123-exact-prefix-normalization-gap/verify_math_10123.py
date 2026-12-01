from math import comb


def low_product(a, b, order):
    out = [0] * (order + 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b[:order + 1 - i]):
            out[i + j] += ai * bj
    return out


def dt_degree_zero(order, exponent):
    # MacMahon at -q raised to exponent; factors above order cannot contribute.
    out = [1] + [0] * order
    for k in range(1, order + 1):
        power = -exponent * k
        factor = [0] * (order + 1)
        for j in range(min(power, order // k) + 1):
            factor[k * j] = (-1) ** ((k + 1) * j) * comb(power, j)
        out = low_product(out, factor, order)
    return out


def main():
    cutoff = 12
    order = cutoff + 1
    # On P^3, c1=4H, c2=6H^2, c3=4H^3, and c1(K)=-4H.
    twist = -4
    exponent = 4 + twist * 6 + twist ** 2 * 4 + twist ** 3
    assert exponent == -20
    raw = dt_degree_zero(order, exponent)
    reduced = [1] + [0] * order
    forged = reduced.copy()
    forged[order] = 1
    reconstructed = low_product(forged, raw, order)
    assert raw[1] == 20 and reduced[1] == 0
    assert forged[:cutoff + 1] == reduced[:cutoff + 1]
    assert reconstructed[:cutoff + 1] == raw[:cutoff + 1]
    assert forged[order] - reduced[order] == 1
    assert reconstructed[order] - raw[order] == 1
    print(f'P^3 degree-zero DT: MacMahon exponent={exponent}, raw q coefficient={raw[1]}, reduced q coefficient={reduced[1]}')
    print(f'Exact prefix check: {cutoff + 1} of {cutoff + 1} coefficients match the true reduced series')
    print(f'Exact reconstruction check: {cutoff + 1} of {cutoff + 1} coefficients match the true raw DT series')
    print(f'At q^{order}, both identities fail by exactly +1')


if __name__ == '__main__':
    main()
