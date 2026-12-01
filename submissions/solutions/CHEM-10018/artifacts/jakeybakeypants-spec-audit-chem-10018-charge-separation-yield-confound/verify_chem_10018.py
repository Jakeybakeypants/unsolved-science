from math import exp, isclose

# One absorbed photon initializes one excited molecule.
# Rates are in inverse nanoseconds. Charge separation leads to an
# intermediate that either makes stable product or recombines.
K_RAD = 1.0
K_EXIT = 5.0
CANDIDATES = {'A': (1.0, 8.0), 'B': (5.0, 4.0)}
WORLDS = {'I': {'A': 0.5, 'B': 4.5}, 'II': {'A': 4.5, 'B': 0.5}}


def traces(candidate, k_product, t):
    k_nr, k_cs = CANDIDATES[candidate]
    k_exc = K_RAD + k_nr + k_cs
    k_back = K_EXIT - k_product
    k_total = k_product + k_back
    excited = exp(-k_exc * t)
    exit_exp = exp(-k_total * t)
    separated = k_cs * (exit_exp - excited) / (k_exc - k_total)
    int_excited = (1.0 - excited) / k_exc
    int_separated = k_cs * ((1.0 - exit_exp) / k_total - int_excited) / (k_exc - k_total)
    product = k_product * int_separated
    recombined = k_back * int_separated
    balance = excited + separated + (K_RAD + k_nr) * int_excited + product + recombined
    assert isclose(balance, 1.0, rel_tol=0.0, abs_tol=1e-12)
    return excited, K_RAD * excited, separated


def yields(candidate, k_product):
    k_nr, k_cs = CANDIDATES[candidate]
    k_exc = K_RAD + k_nr + k_cs
    phi_cs = k_cs / k_exc
    return k_nr / k_exc, phi_cs, phi_cs * k_product / K_EXIT


def main():
    max_gap = 0.0
    for candidate in CANDIDATES:
        for step in range(501):
            t = step / 100.0
            left = traces(candidate, WORLDS['I'][candidate], t)
            right = traces(candidate, WORLDS['II'][candidate], t)
            max_gap = max(max_gap, *(abs(a - b) for a, b in zip(left, right)))
    assert max_gap == 0.0
    print(f'Max between-world difference in excited population, fluorescence, or charge-separated population: {max_gap:.1e}')
    product_yields = {}
    for world, rates in WORLDS.items():
        product_yields[world] = {}
        for candidate, k_product in rates.items():
            phi_nr, phi_cs, phi_product = yields(candidate, k_product)
            product_yields[world][candidate] = phi_product
            print(f'World {world}, {candidate}: direct nonradiative loss={phi_nr:.2f}, charge-separation yield={phi_cs:.2f}, stable-product yield={phi_product:.2f}')
    first, second = product_yields['I'], product_yields['II']
    assert first['A'] < first['B'] and second['A'] > second['B']
    print(f'Proxy selects A in both worlds; product selects B in I and A in II. In I, selecting A costs {100 * (first["B"] - first["A"]):.0f} percentage points.')


if __name__ == '__main__':
    main()
