import math, random

# Pure-stdlib demo (no numpy needed).
# PHYS-20901 specifies no observable, metric, tolerance, seed policy or data set.
# Its criteria ('in-silico screening followed by lab confirmation OR expert review') are
# satisfiable by incompatible readings of 'penetration', and by cherry-picked seeds.

# ---- Part 1: observable conflation -------------------------------------------------
# Polycrystal with N grain boundaries (GBs); GB diffusivity is broadly distributed
# (lognormal), as expected for a spread of misorientations/energies.
# Penetration depth per GB: L_i = sqrt(D_i * t).
rng = random.Random(1)
N = 2000
t = 100.0
L = sorted(math.sqrt(math.exp(rng.gauss(0.0, 1.5)) * t) for _ in range(N))
mean_L = sum(L) / N
median_L = 0.5 * (L[N // 2 - 1] + L[N // 2])
max_L = L[-1]
print('Part 1: depth of liquid-metal penetration under three valid readings')
print('  median=%.1f mean=%.1f max=%.1f' % (median_L, mean_L, max_L))
print('  max/median = %.1fx' % (max_L / median_L))
assert max_L / median_L > 5.0

# ---- Part 2: unidentifiable kinetic exponent ---------------------------------------
# Penetration depth vs time over one decade, 8 points, 15 percent multiplicative noise.
# Truth: L ~ t^0.5 (diffusion-limited). Rival model: t^0.6 (not the same mechanism).
times = [10 ** (i / 7.0) for i in range(8)]
lt = [math.log(x) for x in times]
mt = sum(lt) / len(lt)
Sxx = sum((a - mt) ** 2 for a in lt)
SIG = 0.15
SE = SIG / math.sqrt(Sxx)

def fit(seed, n_true=0.5):
    r = random.Random(seed)
    y = [n_true * a + 1.0 + r.gauss(0.0, SIG) for a in lt]
    my = sum(y) / len(y)
    slope = sum((a - mt) * (b - my) for a, b in zip(lt, y)) / Sxx
    icpt = my - slope * mt
    rms = math.sqrt(sum((b - icpt - slope * a) ** 2 for a, b in zip(lt, y)) / (len(y) - 2))
    return slope, rms

both = 0
TR = 3000
for s in range(TR):
    sl, _ = fit(s)
    if abs(sl - 0.5) < 2 * SE and abs(sl - 0.6) < 2 * SE:
        both += 1
frac = both / TR
print('Part 2: slope SE = %.3f; n=0.5 AND n=0.6 both accepted at 2SE in %.1f%% of datasets' % (SE, 100 * frac))
assert frac > 0.4

# ---- Part 3: fixed-seed cherry-picking ---------------------------------------------
# Data truly generated with n=0.5. Scan seeds until the fit lands within 0.01 of the WRONG n=0.6
# with residuals consistent with noise. Such a 'reproducible' run would pass an unspecified screen.
found = None
for s in range(100000):
    sl, rms = fit(s)
    if abs(sl - 0.6) < 0.01 and rms < SIG * 1.1:
        found = (s, sl, rms)
        break
print('Part 3: cherry-picked seed %s -> fitted exponent %.3f (truth 0.5), rms=%.3f' % (found[0], found[1], found[2]))
assert found is not None
print('CONCLUSION: no observable, metric, tolerance, seed policy or mandatory lab stage is defined; verification is not decidable.')
