import math

# HLTH-20551 spec audit: NMR glycan / SARS-CoV-2 spike binding (affinity + selectivity).
# Pure-stdlib script (no numpy/scipy needed).
#
# Claim: the catalog entry has no concrete observable, concentration regime, or numeric
# tolerance (tier3_hybrid_lab + protocol_peer_review, 'reproducible in-silico / analytical
# screening' is undefined). For weak glycan-protein binding, the usual NMR titration
# readout (STD amplification factor or CSP) follows S = Smax*L/(Kd+L). If the ligand
# is far below Kd, which is typical for mM-affinity glycan/spike interactions, Kd and Smax
# are not separately identifiable. Only Smax/Kd is. Any Kd above a lower bound
# 'passes' with an equally good fit, so an affinity or selectivity claim cannot be checked.

SIGMA = 0.02  # absolute noise on the normalised STD signal
L = [0.1, 0.25, 0.5, 1.0, 2.0, 4.0]  # ligand concentrations, mM
KD_TRUE, SMAX_TRUE = 30.0, 1.5  # mM, arbitrary STD units


def model(l, kd, smax):
    return smax * l / (kd + l)


y = [model(l, KD_TRUE, SMAX_TRUE) for l in L]  # noise-free: the best case for a verifier


def profile_chi2(kd):
    # Smax enters linearly, so the optimum has a closed form.
    f = [l / (kd + l) for l in L]
    smax = sum(yi * fi for yi, fi in zip(y, f)) / sum(fi * fi for fi in f)
    chi2 = sum((yi - smax * fi) ** 2 for yi, fi in zip(y, f)) / SIGMA ** 2
    return chi2, smax


# Profile over Kd on a log grid from 1 mM to 10 M
grid = [10 ** (0.0 + 4.0 * i / 400.0) for i in range(401)]
acceptable = [(kd, *profile_chi2(kd)) for kd in grid if profile_chi2(kd)[0] <= 4.0]
lo = min(a[0] for a in acceptable)
hi = max(a[0] for a in acceptable)

print("True Kd = %.1f mM, Smax = %.2f" % (KD_TRUE, SMAX_TRUE))
print("Ligand range tested: %.2f-%.1f mM (max L/Kd = %.3f)" % (L[0], L[-1], L[-1] / KD_TRUE))
print("Kd values with delta-chi2 <= 4 (about 95%% CI): %.1f mM to >= %.0f mM (grid end)" % (lo, hi))
print("Allowed Kd spread: factor %.0f" % (hi / lo))

for kd_alt in (100.0, 300.0, 1000.0, 10000.0):
    c, s = profile_chi2(kd_alt)
    maxdev = max(abs(model(l, kd_alt, s) - yi) for l, yi in zip(L, y))
    print("Alt Kd=%7.0f mM  Smax_fit=%8.2f  chi2=%.2f (6 points)  max|dy|=%.4f (sigma=%.3f)"
          % (kd_alt, s, c, maxdev, SIGMA))

c300, s300 = profile_chi2(300.0)
c1e4, s1e4 = profile_chi2(1e4)
assert c300 < 4.0, c300
assert c1e4 < 4.0, c1e4
assert hi >= 5000.0 and hi / lo > 100.0
# The same data are fitted equally well by a 10x weaker and a 300x weaker binder,
# so an affinity or selectivity ranking between glycans is not determined by the data.

# Selectivity gaming: two glycans with a 10x Kd difference but the same Smax/Kd give
# indistinguishable signals within noise, so 'selective binding' cannot be certified.
glyA = [model(l, 30.0, 1.5) for l in L]
glyB = [model(l, 300.0, 15.0) for l in L]
chi_sel = sum((a - b) ** 2 for a, b in zip(glyA, glyB)) / SIGMA ** 2
print("Glycan A (Kd 30 mM) vs glycan B (Kd 300 mM, Smax 10x): chi2 difference = %.2f" % chi_sel)
assert chi_sel < 4.0

# Verifier-side: the adapter has no numeric acceptance rule, so a claim with 10x wrong Kd
# satisfies the stated criteria exactly as well as the true one.
criteria_tolerance_defined = False
print("Numeric Kd tolerance in verification.criteria defined: %s" % criteria_tolerance_defined)
print("PROOF: Kd/selectivity from a sub-Kd NMR titration is unidentifiable, and the spec gives no rule to reject a wrong one.")
