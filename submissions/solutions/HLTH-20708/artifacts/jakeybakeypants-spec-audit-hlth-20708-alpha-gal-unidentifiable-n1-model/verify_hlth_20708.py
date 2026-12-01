import math

# HLTH-20708 audit: a state-dependent load-vs-capacity model (symptom iff load > capacity,
# capacity = c0 - w_comt*[COMT Met/Met] - w_hnmt*[HNMT Thr105Ile]) fitted to ONE documented case.
# Genotype indicators are constants for a single patient, so w_comt, w_hnmt and c0 are
# collinear (only c0 - w_comt - w_hnmt is identifiable). Opposite-signed genotype effects and
# a null (no-genotype) model fit the case equally well. The pure-stdlib script needs no numpy.

# Fixed case history: (alpha-gal dose, cofactor intensity). Cofactors: exercise, alcohol, NSAID, etc.
EVENTS = [(0.2,0.0),(0.3,0.1),(0.9,0.0),(0.5,0.9),(0.4,0.2),(1.1,0.0),(0.8,0.6),
          (0.1,0.9),(0.7,0.1),(0.6,0.8),(0.3,0.3),(1.3,0.2),(0.5,0.1),(0.9,0.7)]
TRUE_CAP = 1.0
def load(e):
    return e[0] + 0.6 * e[1]
OBS = [load(e) > TRUE_CAP for e in EVENTS]   # documented symptom / no-symptom outcomes
COMT = 1
HNMT = 1   # the single patient carries both genotypes in every row

def predict(c0, wc, wh):
    cap = c0 - wc * COMT - wh * HNMT
    return [load(e) > cap for e in EVENTS]

def acc(c0, wc, wh):
    p = predict(c0, wc, wh)
    return sum(1 for a, b in zip(p, OBS) if a == b) / len(OBS)

print('n events =', len(EVENTS), ' n symptomatic =', sum(OBS))

# 1. Exhaustive grid fit over c0, wc, wh.
perfect = []
for i in range(0, 301):
    c0 = i * 0.01
    for j in range(-10, 11):
        wc = j * 0.1
        for k in range(-10, 11):
            wh = k * 0.1
            if acc(c0, wc, wh) == 1.0:
                perfect.append((c0, wc, wh))
print('perfect-fit parameter triples on grid:', len(perfect))

# 2. Perfect fits depend only on c_eff = c0 - wc - wh.
ceffs = sorted(set(round(c - a - b, 6) for c, a, b in perfect))
print('c_eff range of perfect fits: [%.2f, %.2f]' % (ceffs[0], ceffs[-1]))
lo = max(load(e) for e, o in zip(EVENTS, OBS) if not o)
hi = min(load(e) for e, o in zip(EVENTS, OBS) if o)
print('data-implied capacity interval: [%.2f, %.2f)' % (lo, hi))
assert ceffs[0] >= lo - 1e-9 and ceffs[-1] < hi + 1e-9

# 3. Null model (both genotype effects 0) fits as well as any genotype model.
null_fits = [t for t in perfect if abs(t[1]) < 1e-9 and abs(t[2]) < 1e-9]
print('perfect fits with NO genotype effect:', len(null_fits))
assert len(null_fits) > 0

# 4. Opposite-signed genotype effects, identical predictions on all data and on new exposures.
protective = (1.5, 0.5, 0.5)    # genotypes treated as LOWERING capacity (harmful), c_eff = 0.5 + shift
harm_shift = (1.0 + 0.5 + 0.5, 0.5, 0.5)  # c_eff = 1.0
protect_shift = (1.0 - 0.8 - 0.8, -0.8, -0.8)  # genotypes RAISE capacity, c_eff = 1.0
null_m = (1.0, 0.0, 0.0)
new_exposures = [(0.25 * a, 0.25 * b) for a in range(0, 8) for b in range(0, 5)]
def pred_new(par):
    c0, wc, wh = par
    cap = c0 - wc - wh
    return [load(e) > cap for e in new_exposures]
P = [pred_new(m) for m in (harm_shift, protect_shift, null_m)]
print('harmful-genotype, protective-genotype and null models agree on all',
      len(new_exposures), 'new exposures:', P[0] == P[1] == P[2])
assert P[0] == P[1] == P[2]
print('accuracies on documented case:', acc(*harm_shift), acc(*protect_shift), acc(*null_m))

# 5. Rank deficiency of smooth-model sensitivity matrix (Fisher information analogue).
kk = 8.0
def sens_rows(c0, wc, wh):
    rows = []
    for e in EVENTS:
        z = kk * (load(e) - (c0 - wc * COMT - wh * HNMT))
        p = 1 / (1 + math.exp(-z))
        s = kk * p * (1 - p)
        rows.append((-s, s * COMT, s * HNMT))   # d/dc0, d/dwc, d/dwh
    return rows
R = sens_rows(1.0, 0.2, 0.3)
G = [[sum(r[i] * r[j] for r in R) for j in range(3)] for i in range(3)]
det = (G[0][0] * (G[1][1] * G[2][2] - G[1][2] * G[2][1])
       - G[0][1] * (G[1][0] * G[2][2] - G[1][2] * G[2][0])
       + G[0][2] * (G[1][0] * G[2][1] - G[1][1] * G[2][0]))
print('Gram/Fisher-type matrix determinant (3 params, 1 patient): %.3e' % det)
print('diag entries: %.4f %.4f %.4f' % (G[0][0], G[1][1], G[2][2]))
assert abs(det) < 1e-9

print('CONCLUSION: genotype effects are structurally unidentifiable from a single case; any')
print('verifier without a numeric criterion cannot distinguish the claimed COMT/HNMT mechanism')
print('from a null model or from its opposite-signed version.')
