import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20185: 'Tooth sensitivity during and after vital tooth bleaching'.
# Verification: tier3_hybrid_lab / protocol_peer_review, criteria =
# 'in-silico / analytical screening followed by experimental lab confirmation OR expert review'.
# The spec fixes no primary endpoint, no analysis window (during vs after), no
# alpha, no multiplicity rule and no sample size. Any one significant endpoint
# can therefore be presented as a 'passing' analytical screen.
# We simulate a desensitizing agent with EXACTLY ZERO true effect (both arms
# drawn from the same distribution) and show that the spec-permitted
# 'report whichever endpoint passes' strategy gives a large false-positive rate.

N_PER_ARM = 30
N_DAYS = 10          # days 0-4 = 'during' bleaching, days 5-9 = 'after'
ALPHA = 0.05


def p_from_z(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def welch_p(a, b):
    na, nb = len(a), len(b)
    ma, mb = sum(a) / na, sum(b) / nb
    va = sum((x - ma) ** 2 for x in a) / (na - 1)
    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return 1.0
    return p_from_z((ma - mb) / se)


def prop_p(a, b):
    na, nb = len(a), len(b)
    pa, pb = sum(a) / na, sum(b) / nb
    pool = (sum(a) + sum(b)) / (na + nb)
    se = math.sqrt(pool * (1 - pool) * (1 / na + 1 / nb))
    if se == 0:
        return 1.0
    return p_from_z((pa - pb) / se)


def patient(rng):
    base = rng.gauss(0.0, 1.5)   # latent individual sensitivity
    return [max(0.0, min(10.0, base + rng.gauss(0.0, 0.7))) for _ in range(N_DAYS)]


WINDOWS = {"during": slice(0, 5), "after": slice(5, 10), "overall": slice(0, 10)}


def endpoints(pat):
    out = {}
    for name, sl in WINDOWS.items():
        seg = pat[sl]
        out[name + "_peak"] = max(seg)
        out[name + "_auc"] = sum(seg)
        out[name + "_incidence"] = 1.0 if max(seg) > 0.5 else 0.0
    return out


def run(seed, n_trials):
    rng = random.Random(seed)
    primary_hits = 0
    any_hits = 0
    names = None
    for _ in range(n_trials):
        ep_a = [endpoints(patient(rng)) for _ in range(N_PER_ARM)]  # 'agent' arm (null)
        ep_b = [endpoints(patient(rng)) for _ in range(N_PER_ARM)]  # placebo arm
        if names is None:
            names = list(ep_a[0].keys())
        pvals = {}
        for k in names:
            a = [e[k] for e in ep_a]
            b = [e[k] for e in ep_b]
            pvals[k] = prop_p(a, b) if k.endswith("incidence") else welch_p(a, b)
        if pvals["overall_peak"] < ALPHA:
            primary_hits += 1
        if min(pvals.values()) < ALPHA:
            any_hits += 1
    return primary_hits / n_trials, any_hits / n_trials, len(names)


def main():
    print("Null simulation: desensitizing agent has ZERO true effect.")
    print("n/arm=%d, alpha=%.2f, endpoints considered = 3 windows x 3 metrics" % (N_PER_ARM, ALPHA))
    tot_p = tot_a = 0.0
    seeds = [1, 2, 3]
    for s in seeds:
        p, a, k = run(s, 700)
        tot_p += p
        tot_a += a
        print("seed %d: pre-specified single endpoint FPR=%.3f | any-of-%d endpoints FPR=%.3f" % (s, p, k, a))
    fp = tot_p / len(seeds)
    fa = tot_a / len(seeds)
    print("MEAN single pre-specified endpoint false-positive rate: %.3f" % fp)
    print("MEAN spec-permitted endpoint-shopping false-positive rate: %.3f" % fa)
    print("Inflation factor: %.1fx over nominal %.2f" % (fa / ALPHA, ALPHA))
    assert fp < 0.09, "primary endpoint should be near nominal"
    assert fa > 0.12, "endpoint shopping should inflate false positives"
    print("PROOF: with no fixed endpoint/window/multiplicity rule, a null intervention")
    print("       'passes' the analytical-screening stage far above the nominal rate.")


main()
