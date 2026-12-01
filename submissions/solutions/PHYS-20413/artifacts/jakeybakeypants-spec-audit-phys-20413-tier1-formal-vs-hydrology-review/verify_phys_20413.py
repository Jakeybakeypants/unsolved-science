from fractions import Fraction
import math

# Pure-stdlib demonstration (no numpy needed).
# PHYS-20413 = review paper on large-sample hydrology (empirical, data-driven),
# but verification = tier1_formal / exact_numeric_verifier, 'zero approximation'.


def nse(obs, sim):
    n = len(obs)
    m = sum(obs) / n
    num = sum((o - s) ** 2 for o, s in zip(obs, sim))
    den = sum((o - m) ** 2 for o in obs)
    return 1 - num / den


print('=== A. Exact verification passes on a degenerate, self-chosen sample ===')
obs = [Fraction(3), Fraction(5), Fraction(9)]
sim = list(obs)
r = nse(obs, sim)
print('Exact rational NSE on a 1-catchment, 3-timestep toy series =', r)
assert r == 1
print('Zero-approximation check passes (NSE == 1 exactly), yet the sample has 1 catchment.')
print('No criterion fixes dataset, catchment count, metric, or benchmark, so')
print('an exact check of a self-chosen toy case is a valid-looking submission')
print('that says nothing about large-sample hydrology.')

print()
print('=== B. Float exactness is ill-defined: result depends on summation order ===')
xs = [1e16, 1.0, -1e16, 1.0]
forward = 0.0
for v in xs:
    forward += v
reordered = 0.0
for v in [1.0, 1.0, 1e16, -1e16]:
    reordered += v
exact = math.fsum(xs)
print('forward sum   =', forward)
print('reordered sum =', reordered)
print('fsum (exact)  =', exact)
assert forward != reordered
assert exact == 2.0 and forward != exact
print('Same multiset, three different answers under zero tolerance:')
print('real streamflow metrics (NSE/KGE over float series) cannot be verified')
print('with zero approximation unless arithmetic, ordering and precision are specified.')

print()
print('=== C. Metric gaming: benchmark choice makes a trivial model look skilful ===')
N = 5 * 365
clim = [10 + 8 * math.sin(2 * math.pi * t / 365.0) for t in range(N)]
obsf = [c + 2.0 * math.sin(1.7 * t) for t, c in enumerate(clim)]
nse_clim_model = nse(obsf, clim)
sse_model = sum((o - s) ** 2 for o, s in zip(obsf, clim))
sse_bench = sum((o - c) ** 2 for o, c in zip(obsf, clim))
skill_vs_clim = 1 - sse_model / sse_bench
print('NSE of a pure seasonal-climatology model  =', round(nse_clim_model, 4))
print('Skill vs climatology benchmark             =', round(skill_vs_clim, 4))
assert nse_clim_model > 0.8
assert abs(skill_vs_clim) < 1e-12
print('A no-learning climatology gets NSE > 0.8 against the mean-flow benchmark,')
print('but has zero skill against the seasonal benchmark. The spec names no')
print('metric or benchmark, so a headline score can be gamed by choosing one.')

print()
print('CONCLUSION: tier1_formal/exact_numeric_verifier cannot express the paper\'s')
print('empirical open problems (dataset guidelines, grand challenges). It admits')
print('vacuous exact toy proofs (A), is ill-posed for float data (B), and leaves')
print('metric/benchmark unspecified (C).')
