import math
import random
import re

# ---------- Part 1: static checks on the catalog entry (copied verbatim) ----------
STATEMENT = ("Diffusion models and transformers have supplanted GANs for multivariate time series imputation, "
             "largely on grounds of GAN training instability. R3GAN (NeurIPS 2024) removes that instability via "
             "regularized relativistic losses with provable convergence, raising a natural question: do stable, "
             "modern GANs revive adversarial imputation? We adapt R3GAN to 1D...")
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, "
            "submitted via reproducible PR.")
TIER, ADAPTER = "tier1_formal", "exact_numeric_verifier"

print("== Part 1: catalog-entry checks ==")
print("statement length:", len(STATEMENT), "| ends with ellipsis mid-sentence:", STATEMENT.endswith("..."))
needed = ["dataset", "mse", "rmse", "mae", "missing rate", "mask", "baseline", "seed", "threshold", "significan"]
low = (STATEMENT + " " + CRITERIA).lower()
absent = [k for k in needed if k not in low]
print("acceptance-relevant terms ABSENT from statement+criteria:", absent)
print("criteria is generic boilerplate (formal proof / zero approximation) for an empirical GAN-vs-baseline question:",
      bool(re.search(r"zero approximation", CRITERIA)) and TIER == "tier1_formal")

# ---------- Part 2: toy demo (pure stdlib) that 'does refinement help?' depends on unspecified protocol ----------
def lin_interp(series, missing):
    T = len(series)
    obs = [i for i in range(T) if not missing[i]]
    out = list(series)
    j = 0
    for i in range(T):
        if not missing[i]:
            continue
        while obs[j + 1] < i:
            j += 1
        a, b = obs[j], obs[j + 1]
        w = (i - a) / (b - a)
        out[i] = series[a] * (1 - w) + series[b] * w
    return out

def smooth(series, win=5):
    h = win // 2
    T = len(series)
    out = []
    for i in range(T):
        s = 0.0
        for k in range(-h, h + 1):
            s += series[min(max(i + k, 0), T - 1)]
        out.append(s / win)
    return out

def run(seed, T=300, C=4, sigma=0.5, miss=0.2):
    rng = random.Random(seed)
    se = {"A_m": 0.0, "B_m": 0.0, "A_all": 0.0, "B_all": 0.0}
    n_m = n_all = 0
    for _ in range(C):
        ph = rng.uniform(0, 2 * math.pi)
        x = [math.sin(2 * math.pi * t / 50 + ph) + sigma * rng.gauss(0, 1) for t in range(T)]
        m = [rng.random() < miss for _ in range(T)]
        m[0] = m[-1] = False
        A = lin_interp(x, m)        # baseline: observed values kept, gaps linearly interpolated
        B = smooth(A)               # 'refined' output overwrites observed entries too
        for i in range(T):
            ea, eb = (A[i] - x[i]) ** 2, (B[i] - x[i]) ** 2
            se["A_all"] += ea; se["B_all"] += eb; n_all += 1
            if m[i]:
                se["A_m"] += ea; se["B_m"] += eb; n_m += 1
    return (se["A_m"] / n_m, se["B_m"] / n_m, se["A_all"] / n_all, se["B_all"] / n_all)

N = 100
res = [run(s) for s in range(N)]
mean = lambda k: sum(r[k] for r in res) / N
win_m = sum(r[1] < r[0] for r in res) / N
win_all = sum(r[3] < r[2] for r in res) / N
sd0 = math.sqrt(sum((r[0] - mean(0)) ** 2 for r in res) / N)

print(f"\n== Part 2: same two imputers, same data, two metric protocols ({N} seeds) ==")
print(f"missing-only MSE : baseline={mean(0):.4f}  refined={mean(1):.4f}  refined wins in {win_m*100:.0f}% of seeds")
print(f"all-entries  MSE : baseline={mean(2):.4f}  refined={mean(3):.4f}  refined wins in {win_all*100:.0f}% of seeds")
print(f"std of baseline missing-only MSE across seeds: {sd0:.4f} (no single exact value exists to verify with zero approximation)")

flip = win_m > 0.95 and win_all < 0.05
print("\nVerdict flips purely from metric-scope choice (missing-only vs all entries):", flip)
assert flip and STATEMENT.endswith("...") and len(absent) >= 8
print("LOOPHOLE CONFIRMED: no metric/protocol fixed; claim 'adversarial refinement helps' can be made true or false at will; "
      "exact_numeric_verifier cannot apply to a stochastic empirical outcome.")
