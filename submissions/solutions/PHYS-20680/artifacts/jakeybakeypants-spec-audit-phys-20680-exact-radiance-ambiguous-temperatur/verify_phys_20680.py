from fractions import Fraction
from math import log1p

# At one fixed frequency, express spectral radiance in units of 2 h nu^3 / c^2.
# An opaque isothermal surface emits a fraction epsilon of its blackbody radiance
# and reflects a fraction 1 - epsilon of a known isotropic background.
background = Fraction(10)
worlds = [(Fraction(9, 10), 154), (Fraction(4, 5), 172)]
observed = Fraction(698, 5)
frequency_hz = 37_000_000_000
h_over_k = 6.62607015e-34 / 1.380649e-23

def radiance(emissivity, occupation):
    return emissivity * occupation + (1 - emissivity) * background

def temperature(occupation):
    return h_over_k * frequency_hz / log1p(1 / occupation)

assert all(0 < emissivity < 1 and occupation > background for emissivity, occupation in worlds)
assert all(radiance(emissivity, occupation) - observed == 0 for emissivity, occupation in worlds)
for emissivity, occupation in worlds:
    residual = radiance(emissivity, occupation) - observed
    print(f'emissivity={emissivity}, exact radiance={observed}, exact residual={residual}, surface temperature={temperature(occupation):.3f} K')
low, high = [temperature(occupation) for _, occupation in worlds]
separation = high - low
assert 31 < separation < 33
print(f'Surface temperature separation: {separation:.3f} K')
print(f'Any point estimate from the shared inputs errs by at least {separation / 2:.3f} K in one of the two worlds.')
