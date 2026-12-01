import math
import random

# Nested design: site (scale 1) > plant (scale 2) > leaf (scale 3).
# Trait Y = exp(A + B + C), independent normals (multiplicative growth).
# Log-scale variances for each scale:
vA, vB, vC = 0.5, 0.1, 0.4

# Exact variance components on the log scale.
log_comp = {'site': vA, 'plant': vB, 'leaf': vC}

# Exact variance components of the same trait on the raw scale (lognormal moments).
# Normalised by m^2 where m = E[Y]; shares are unaffected.
raw_comp = {
    'site': math.exp(vA) - 1.0,
    'plant': math.exp(vA + vB) - math.exp(vA),
    'leaf': math.exp(vA + vB + vC) - math.exp(vA + vB),
}


def shares(d):
    t = sum(d.values())
    return {k: v / t for k, v in d.items()}


ls, rs = shares(log_comp), shares(raw_comp)
print('log-scale shares:', {k: round(v, 3) for k, v in ls.items()})
print('raw-scale shares:', {k: round(v, 3) for k, v in rs.items()})
top_log = max(ls, key=ls.get)
top_raw = max(rs, key=rs.get)
print('dominant scale (log):', top_log)
print('dominant scale (raw):', top_raw)
assert top_log == 'site' and top_raw == 'leaf'

# Empirical check with method-of-moments nested ANOVA on one simulated dataset.
rng = random.Random(7)
S, P, L = 400, 4, 4
data = []
for _ in range(S):
    a = rng.gauss(0, math.sqrt(vA))
    site = []
    for _ in range(P):
        b = rng.gauss(0, math.sqrt(vB))
        site.append([a + b + rng.gauss(0, math.sqrt(vC)) for _ in range(L)])
    data.append(site)


def anova(tr):
    gm = sum(tr(x) for s in data for p in s for x in p) / (S * P * L)
    sm = [sum(tr(x) for p in s for x in p) / (P * L) for s in data]
    pm = [[sum(tr(x) for x in p) / L for p in s] for s in data]
    ssA = P * L * sum((m - gm) ** 2 for m in sm)
    ssB = L * sum((pm[i][j] - sm[i]) ** 2 for i in range(S) for j in range(P))
    ssC = sum((tr(x) - pm[i][j]) ** 2 for i, s in enumerate(data) for j, p in enumerate(s) for x in p)
    msA = ssA / (S - 1)
    msB = ssB / (S * (P - 1))
    msC = ssC / (S * P * (L - 1))
    return {'site': max((msA - msB) / (P * L), 0.0),
            'plant': max((msB - msC) / L, 0.0),
            'leaf': msC}


el = shares(anova(lambda x: x))
er = shares(anova(math.exp))
print('empirical log shares:', {k: round(v, 3) for k, v in el.items()})
print('empirical raw shares:', {k: round(v, 3) for k, v in er.items()})
print('Same biology, two defensible scalings, opposite dominant scale.')
print('PROOF OK')
