import random
from fractions import Fraction

# Pure-stdlib toy demonstration (no numpy needed).
# PHYS-20462 = 'Arctic sea-ice change: a grand challenge of climate science' (empirical, observational).
# Its verification is tier1_formal / exact_numeric_verifier ('zero approximation').
# We show three concrete failure modes of that pairing.

YEARS = list(range(1979, 2020))
N = 2000

def make_field(seed):
    rng = random.Random(seed)
    base = [rng.uniform(0.05, 1.0) for _ in range(N)]
    series_extent = []
    series_area = []
    for t, _y in enumerate(YEARS):
        ext = 0
        area = 0.0
        for b in base:
            c = b - 0.004 * t + rng.gauss(0, 0.05)
            c = min(1.0, max(0.0, c))
            if c >= 0.15:
                ext += 1
            area += c
        series_extent.append(ext)
        series_area.append(area)
    return series_extent, series_area

def exact_ols_slope(ys):
    # exact rational OLS slope (zero approximation after float->Fraction conversion)
    xs = [Fraction(y) for y in YEARS]
    ys = [Fraction(v) for v in ys]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den, my

ext0, area0 = make_field(0)
ext1, area1 = make_field(1)

# 1) Observable conflation: 'sea-ice change' is unspecified; extent vs area give different trends.
s_ext, m_ext = exact_ols_slope(ext0)
s_area, m_area = exact_ols_slope(area0)
rel_ext = float(s_ext / m_ext) * 10 * 100
rel_area = float(s_area / m_area) * 10 * 100
print(f'[1] same field, extent trend  = {rel_ext:.3f} %/decade')
print(f'[1] same field, area trend    = {rel_area:.3f} %/decade')
print(f'[1] ratio area/extent         = {rel_area / rel_ext:.3f}')
assert rel_ext < 0 and rel_area < 0
assert rel_area / rel_ext > 1.2, 'observables should disagree materially'

# 2) Fixed-seed / hard-coded answer: an exact-equality check passes only for the data it was built on.
claimed = exact_ols_slope(ext0)[0]  # a 'hard-coded' exact claim from seed 0
same = (exact_ols_slope(ext0)[0] == claimed)
other = (exact_ols_slope(ext1)[0] == claimed)
print(f'[2] exact claim matches generating data: {same}')
print(f'[2] exact claim matches alt realization: {other}')
rel_diff = abs(float(exact_ols_slope(ext1)[0] - claimed) / float(claimed))
print(f'[2] relative difference between realizations: {rel_diff * 100:.2f}%')
assert same and not other

# 3) A 'zero approximation' exact verifier accepts any self-consistent number: no ground truth.
# Any claim is exactly verifiable by recomputation from its own supplied data.
fake = [1000 - 5 * t for t in range(len(YEARS))]  # fabricated 'observations'
fs, fm = exact_ols_slope(fake)
print(f'[3] fabricated series exact slope = {fs} (exactly verified, physically meaningless)')
assert fs == Fraction(-5)

# 4) Float -> Fraction conversion is itself an approximation: 0.15 threshold is not exactly 3/20.
print(f'[4] Fraction(0.15) == Fraction(3,20): {Fraction(0.15) == Fraction(3, 20)}')
assert Fraction(0.15) != Fraction(3, 20)

print('PROOF: tier1_formal/exact_numeric_verifier cannot meaningfully verify an empirical sea-ice problem; observable, dataset, threshold, period and tolerance are all unspecified.')
