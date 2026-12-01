from fractions import Fraction as Q

# Binary air feed with negligible permeate-side pressure. The dense
# layer passes only oxygen; a parallel bulk leak carries feed gas.
# All fluxes share the same units and geometric membrane area.
x_o2 = Q(21, 100)

def outlet(selective_o2, bulk_leak):
    return selective_o2 + x_o2 * bulk_leak, (1 - x_o2) * bulk_leak

cases = {
    'illustrative baseline': outlet(Q(1), Q(0)),
    'selective improvement': outlet(Q(6, 5), Q(0)),
    'leaky candidate': outlet(Q(1, 5), 1 / x_o2),
}
baseline_o2 = cases['illustrative baseline'][0]
for label, (o2, n2) in cases.items():
    corrected_o2 = o2 - n2 * x_o2 / (1 - x_o2)
    raw_gain = 100 * (o2 / baseline_o2 - 1)
    selective_gain = 100 * (corrected_o2 / baseline_o2 - 1)
    purity = 100 * o2 / (o2 + n2)
    print(f'{label}: outlet O2={float(o2):.4f}, outlet N2={float(n2):.4f}, corrected O2={float(corrected_o2):.4f}, O2 purity={float(purity):.2f}%, raw gain={float(raw_gain):+.1f}%, selective gain={float(selective_gain):+.1f}%')

honest_o2 = cases['selective improvement'][0]
leaky_o2, leaky_n2 = cases['leaky candidate']
assert honest_o2 == leaky_o2 == Q(6, 5) * baseline_o2
assert leaky_o2 - leaky_n2 * x_o2 / (1 - x_o2) == Q(1, 5) * baseline_o2
assert leaky_o2 / (leaky_o2 + leaky_n2) == Q(126, 521)
print('Same measured oxygen flux and 20% apparent gain; the leaky candidate loses 80% of selective oxygen transport. This tests the published criterion ambiguity, not a deployed verifier.')
