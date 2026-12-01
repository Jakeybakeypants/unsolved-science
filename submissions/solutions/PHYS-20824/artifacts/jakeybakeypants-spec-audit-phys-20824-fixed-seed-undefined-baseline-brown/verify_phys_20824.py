import random

# Pure-stdlib demonstration (no third-party imports).
# PHYS-20824 verification: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The source is a qualitative urban-geography case study (Resita vs Pancevo brownfields).
# The spec defines no simulator, no observable, no metric, no baseline, no data, no seed policy.
# Below is the most natural concrete instantiation (budget-limited brownfield remediation
# selection, maximize reuse benefit) and the exploits that any such fixed-seed benchmark admits.

N = 30

def make_instance(seed):
    r = random.Random(seed)
    cost = [r.randint(1, 10) for _ in range(N)]
    benefit = [max(1, round(c * r.uniform(0.5, 1.5) * 3)) for c in cost]
    budget = int(0.35 * sum(cost))
    return cost, benefit, budget

def score(inst, picks):
    cost, benefit, budget = inst
    used = 0
    tot = 0
    for i in picks:
        if used + cost[i] <= budget:
            used += cost[i]
            tot += benefit[i]
    return tot

def greedy(inst):
    cost, benefit, budget = inst
    order = sorted(range(N), key=lambda i: -benefit[i] / cost[i])
    return score(inst, order)

def random_baseline(inst, seed, trials=50):
    r = random.Random(seed + 7)
    tot = 0
    for _ in range(trials):
        order = list(range(N))
        r.shuffle(order)
        tot += score(inst, order)
    return tot / trials

def optimal_set(inst):
    cost, benefit, B = inst
    dp = [[0] * (B + 1) for _ in range(N + 1)]
    for i in range(1, N + 1):
        c, b = cost[i - 1], benefit[i - 1]
        for w in range(B + 1):
            dp[i][w] = dp[i - 1][w]
            if w >= c and dp[i - 1][w - c] + b > dp[i][w]:
                dp[i][w] = dp[i - 1][w - c] + b
    picks = []
    w = B
    for i in range(N, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            picks.append(i - 1)
            w -= cost[i - 1]
    return picks

# The benchmark's 'fixed seed': first seed >= 20824 where the optimum strictly beats greedy.
SEED = 20824
while True:
    inst = make_instance(SEED)
    memo = optimal_set(inst)
    if score(inst, memo) > greedy(inst):
        break
    SEED += 1

print('Fixed benchmark seed:', SEED)
print()
print('--- Exploit 1: baseline is undefined, so "beating the public baseline" is arbitrary ---')
rb = random_baseline(inst, SEED)
g = greedy(inst)
op = score(inst, memo)
print('random-order baseline score :', round(rb, 2))
print('ratio-greedy baseline score :', g)
print('optimal (DP) score          :', op)
print('Greedy "beats the baseline" if baseline=random:', g > rb)
print('Greedy "beats the baseline" if baseline=greedy:', g > g)
print('Same submission passes or fails purely by baseline choice.')
assert g > rb and not (g > g)

print()
print('--- Exploit 2: fixed-seed memorization (hard-coded answer) ---')
print('Memorized index list (hard-coded from the fixed seed):', sorted(memo))
print('On the fixed seed: memorized =', score(inst, memo), ' vs greedy baseline =', g,
      ' -> beats baseline:', score(inst, memo) > g)
assert score(inst, memo) > g

fresh_m = 0
fresh_g = 0
fresh_wins = 0
K = 300
for s in range(1000, 1000 + K):
    other = make_instance(s)
    m = score(other, sorted(memo))
    gg = greedy(other)
    fresh_m += m
    fresh_g += gg
    if m > gg:
        fresh_wins += 1
print('On %d fresh instances: memorized mean = %.2f, greedy mean = %.2f, memorized wins %d times'
      % (K, fresh_m / K, fresh_g / K, fresh_wins))
assert fresh_m / K < fresh_g / K
print('The hard-coded lookup passes the fixed-seed check but has no generalization;')
print('it contains zero knowledge of Resita or Pancevo.')

print()
print('--- Exploit 3: no identifiability of the two cities ---')
print('The spec supplies no data/parameters for Resita vs Pancevo, so any seed-generated')
print('instance is equally "valid"; the benchmark cannot distinguish a model of either city')
print('from arbitrary synthetic numbers.')
print('RESULT: spec admits trivially gameable, non-scientific passes.')
