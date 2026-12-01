import math
import random

R_EARTH = 6371.0


def inc(lat):
    return math.degrees(math.atan(2.0 * math.tan(math.radians(lat))))


def lat_from_inc(i_deg):
    return math.degrees(math.atan(math.tan(math.radians(i_deg)) / 2.0))


def gc_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(a))


# ---------------------------------------------------------------
# PART A: paleomagnetic observables (I, D) cannot identify paleolongitude.
# For a geocentric axial dipole: tan I = 2 tan(paleolat); D = vertical-axis
# rotation of the block. Neither depends on paleolongitude.
# ---------------------------------------------------------------
TRUE_LAT, TRUE_ROT = 38.0, -30.0
I_OBS, D_OBS = inc(TRUE_LAT), TRUE_ROT
SIG_I, SIG_D = 5.0, 8.0


def chi2(lat, lon, rot):
    # model prediction does not contain lon at all
    return ((inc(lat) - I_OBS) / SIG_I) ** 2 + ((rot - D_OBS) / SIG_D) ** 2


lons = list(range(-10, 31, 5))
vals = [chi2(TRUE_LAT, lo, TRUE_ROT) for lo in lons]
spread = max(vals) - min(vals)
sep = gc_km(TRUE_LAT, min(lons), TRUE_LAT, max(lons))
print("PART A: chi2 across paleolongitudes %d..%d deg at lat %.1f" % (min(lons), max(lons), TRUE_LAT))
print("  chi2 values:", [round(v, 12) for v in vals])
print("  chi2 spread = %.3e ; candidate positions separated by %.0f km" % (spread, sep))
lat_shift_chi2 = chi2(TRUE_LAT + 5, 10, TRUE_ROT)
print("  (latitude shift of +5 deg does change chi2: %.2f -> latitude identifiable, longitude not)" % lat_shift_chi2)
assert spread == 0.0 and sep > 3000 and lat_shift_chi2 > 0.1

# ---------------------------------------------------------------
# PART B: fixed-seed benchmark can be beaten by a hard-coded constant.
# The criterion says 'fixed-seed benchmark objectively beating the public
# baseline', but no baseline, metric, held-out seeds or hidden truth is defined.
# ---------------------------------------------------------------


def scenario(seed):
    rng = random.Random(seed)
    true_lat = rng.uniform(30.0, 45.0)
    obs = [inc(true_lat) + rng.gauss(0.0, 8.0) for _ in range(5)]
    return true_lat, obs


def baseline(obs):
    return lat_from_inc(sum(obs) / len(obs))


FIXED_SEED = 20149
true_fixed, obs_fixed = scenario(FIXED_SEED)
HARDCODED = true_fixed  # obtained by replaying the public fixed-seed generator


def exploit(obs):
    return HARDCODED  # ignores data completely


base_err_fixed = abs(baseline(obs_fixed) - true_fixed)
exp_err_fixed = abs(exploit(obs_fixed) - true_fixed)
print("PART B: fixed seed %d" % FIXED_SEED)
print("  baseline abs error = %.4f deg ; hard-coded exploit abs error = %.4f deg" % (base_err_fixed, exp_err_fixed))

se_b = se_e = 0.0
N = 2000
for s in range(1, N + 1):
    t, o = scenario(s)
    se_b += (baseline(o) - t) ** 2
    se_e += (exploit(o) - t) ** 2
rmse_b = math.sqrt(se_b / N)
rmse_e = math.sqrt(se_e / N)
print("  fresh seeds (N=%d): baseline RMSE = %.3f deg ; exploit RMSE = %.3f deg" % (N, rmse_b, rmse_e))
assert exp_err_fixed < 1e-12 < base_err_fixed
assert rmse_e > rmse_b
print("PROOF: (A) distinct paleopositions >3000 km apart tie exactly under (I,D) misfit, so 'where did they stay' is not identifiable;")
print("       (B) data-ignoring constant 'beats' baseline on the fixed seed yet is worse on held-out seeds.")
