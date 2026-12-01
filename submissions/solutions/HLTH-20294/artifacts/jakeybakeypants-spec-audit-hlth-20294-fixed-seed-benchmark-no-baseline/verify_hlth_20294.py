import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20294 is a QUALITATIVE analysis of free-text comments from bereaved caregivers.
# Its verification block is tier2_simulation / docker_benchmark with the criterion
# 'fixed-seed benchmark container objectively beating the public baseline'.
# No dataset, metric, baseline, held-out split or seed policy is defined anywhere.
# We model the most natural reading (a fixed-seed labelling benchmark: does a caregiver
# comment describe unwanted decision-making, yes/no) and show it is trivially gameable.

def make(seed, n=200, d=24, p=0.3):
    rng = random.Random(seed)
    X = [tuple(rng.getrandbits(1) for _ in range(d)) for _ in range(n)]
    y = [1 if rng.random() < p else 0 for _ in range(n)]
    return X, y

def majority_baseline_acc(y):
    m = sum(y) / len(y)
    return max(m, 1 - m)

def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)

# Features carry NO information about labels (labels are drawn independently of X).
# So no legitimate model can beat the majority baseline in expectation.

# ---- Exploit 1: memorise the fixed seed ----
FIXED_SEED = 0
Xf, yf = make(FIXED_SEED)
table = dict(zip(Xf, yf))  # 'model' = lookup table of the public benchmark

def memorizer(X, rng):
    return [table.get(x, rng.getrandbits(1)) for x in X]

base_fixed = majority_baseline_acc(yf)
acc_fixed = acc(memorizer(Xf, random.Random(1)), yf)
print(f'[fixed seed {FIXED_SEED}] baseline(majority)={base_fixed:.3f} memorizer={acc_fixed:.3f} beats_baseline={acc_fixed > base_fixed}')

fresh = []
fresh_base = []
for s in range(1, 201):
    X, y = make(s)
    fresh.append(acc(memorizer(X, random.Random(s + 10**6)), y))
    fresh_base.append(majority_baseline_acc(y))
mean_fresh = sum(fresh) / len(fresh)
mean_base = sum(fresh_base) / len(fresh_base)
print(f'[200 fresh seeds] mean baseline={mean_base:.3f} memorizer mean={mean_fresh:.3f} beats_baseline={mean_fresh > mean_base}')
assert acc_fixed == 1.0 and acc_fixed > base_fixed
assert mean_fresh < mean_base - 0.1

# ---- Exploit 2: seed shopping for a signal-free random guesser ----
wins = 0
first_win = None
for s in range(2000):
    X, y = make(s, n=20)
    rng = random.Random(s * 7919 + 13)
    guess = [rng.getrandbits(1) for _ in X]
    if acc(guess, y) > majority_baseline_acc(y):
        wins += 1
        if first_win is None:
            first_win = s
print(f'[seed shopping, n=20] pure random guesser strictly beats majority baseline on {wins}/2000 seeds (first seed={first_win})')
assert wins > 0

# ---- Exploit 3: undefined baseline flips the verdict ----
maj_accs = []
for s in range(1, 201):
    X, y = make(s)
    train_y = make(s + 5000)[1]
    c = 1 if sum(train_y) * 2 > len(train_y) else 0
    maj_accs.append(acc([c] * len(y), y))
maj_mean = sum(maj_accs) / len(maj_accs)
print(f'[baseline ambiguity] constant-majority submission acc={maj_mean:.3f}: beats random-guess baseline (0.5)={maj_mean > 0.5}, beats majority baseline={maj_mean > mean_base + 1e-9}')
assert maj_mean > 0.6 and not (maj_mean > mean_base + 0.01)

print('PROOF: criterion is satisfiable by lookup-table/seed-shopping/baseline choice with zero scientific content.')
