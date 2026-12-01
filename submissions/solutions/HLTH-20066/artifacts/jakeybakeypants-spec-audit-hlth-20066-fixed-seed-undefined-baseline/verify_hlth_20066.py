import random
import math

# HLTH-20066: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The source paper (PLoS Med 2007, Grand Challenges in Global Health: engaging civil society
# organizations) is a policy essay. The spec defines no simulator, no outcome metric, no baseline,
# no held-out seeds. This toy models ANY fixed-seed benchmark of that form (pure stdlib).

K = 10      # candidate CSOs / interventions
T = 200     # rounds
P = 0.3     # identical success probability for every arm: there is NO scientific signal
FIXED_SEED = 12345


def outcomes(seed):
    rng = random.Random(seed)
    return [[rng.random() < P for _ in range(K)] for _ in range(T)]


def score_policy(table, picks):
    return sum(1 for t in range(T) if table[t][picks[t]])


def random_policy(seed):
    rng = random.Random(seed)
    return [rng.randrange(K) for _ in range(T)]


# ---- Exploit 1: replay the public fixed seed -------------------------------------------
fixed_table = outcomes(FIXED_SEED)
cheat_picks = []
for t in range(T):
    arm = 0
    for a in range(K):
        if fixed_table[t][a]:
            arm = a
            break
    cheat_picks.append(arm)

baseline_fixed = score_policy(fixed_table, random_policy(999))
cheat_fixed = score_policy(fixed_table, cheat_picks)
print("Fixed seed %d: baseline(random) reward = %d/%d (%.3f)" % (FIXED_SEED, baseline_fixed, T, baseline_fixed / T))
print("Fixed seed %d: memorised-table 'solution' reward = %d/%d (%.3f)" % (FIXED_SEED, cheat_fixed, T, cheat_fixed / T))

# held-out seeds: same hard-coded picks
N = 300
diffs = []
for s in range(1000, 1000 + N):
    tab = outcomes(s)
    b = score_policy(tab, random_policy(s + 7))
    c = score_policy(tab, cheat_picks)
    diffs.append((c - b) / T)
mean = sum(diffs) / N
sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (N - 1))
se = sd / math.sqrt(N)
print("Held-out seeds (n=%d): mean (cheat - baseline) reward rate = %+.4f +/- %.4f (SE)" % (N, mean, se))
print("  -> |mean| < 3 SE: %s (no real improvement, the fixed-seed win is pure memorisation)" % (abs(mean) < 3 * se))

# ---- Exploit 2: statistically null candidate 'beats' baseline on a cherry-picked seed ----
wins = 0
ties = 0
losses = 0
winning_seed = None
M = 2000
for s in range(M):
    tab = outcomes(s)
    b = score_policy(tab, random_policy(10 ** 6 + s))
    c = score_policy(tab, random_policy(2 * 10 ** 6 + s))  # same distribution as baseline
    if c > b:
        wins += 1
        if winning_seed is None:
            winning_seed = s
    elif c == b:
        ties += 1
    else:
        losses += 1
print("Null candidate (identical distribution to baseline) over %d seeds: wins=%d ties=%d losses=%d" % (M, wins, ties, losses))
print("  -> 'beats baseline' on %.1f%% of seeds; first winning fixed seed = %s" % (100.0 * wins / M, winning_seed))

assert cheat_fixed / T > 0.9 and baseline_fixed / T < 0.45
assert abs(mean) < 3 * se
assert 0.35 < wins / M < 0.55 and wins > 0
print("PROOF OK: fixed-seed 'objectively beating the public baseline' is satisfiable with zero scientific content.")
