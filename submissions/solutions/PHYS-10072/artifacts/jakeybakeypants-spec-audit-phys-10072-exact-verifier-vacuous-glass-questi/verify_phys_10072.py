from fractions import Fraction as F
import math

# PHYS-10072 (glass transition) is tier1_formal / exact_numeric_verifier with
# 'zero approximation' criteria, but the statement defines no formal object.
# Any 3 relaxation-time points are fit EXACTLY (zero residual) by a 3-parameter
# Vogel-Fulcher-Tammann law, which asserts a divergence at T0 > 0. A MYEGA law
# (no divergence at finite T) generated the data, so the exact pass is vacuous.

def myega(T, A=-3.0, K=2000.0, C=300.0):
    return A + (K / T) * math.exp(C / T)

Ts = [F(400), F(450), F(500)]
ys = [F(myega(float(T))) for T in Ts]  # exact rationals of the float data

T1, T2, T3 = Ts
y1, y2, y3 = ys
r = (y1 - y2) / (y2 - y3)
num = r * (T3 - T2) * T1 - (T2 - T1) * T3
den = r * (T3 - T2) - (T2 - T1)
T0 = num / den
B = (y1 - y2) / (1 / (T1 - T0) - 1 / (T2 - T0))
a = y1 - B / (T1 - T0)

res = [a + B / (T - T0) - y for T, y in zip(Ts, ys)]
print("VFT exact-fit T0 (K) =", float(T0), " B =", float(B))
print("exact residuals (Fractions):", [str(x) for x in res])
assert all(x == 0 for x in res), "fit not exact"
print("EXACT zero-residual verification PASSES for VFT (asserts divergence at T0)")

Tx = F(300)
vft = a + B / (Tx - T0)
true = myega(300.0)
print("prediction at 300K: VFT =", float(vft), " generating MYEGA =", true)
print("disagreement (decades):", abs(float(vft) - true))
assert abs(float(vft) - true) > 1e-3
print("Exact check cannot distinguish divergent vs non-divergent glass physics;")
print("it certifies a parameter-count identity, not the 'nature of the glass transition'.")
