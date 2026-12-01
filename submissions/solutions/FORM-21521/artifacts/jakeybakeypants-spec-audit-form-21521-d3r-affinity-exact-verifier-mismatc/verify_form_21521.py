import math
import random


def mean(v):
    return sum(v) / len(v)


def rmse(a, b):
    return math.sqrt(mean([(x - y) ** 2 for x, y in zip(a, b)]))


def pearson(a, b):
    ma, mb = mean(a), mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db)


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0] * len(v)
    for k, i in enumerate(order):
        r[i] = k
    return r


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def kendall(a, b):
    n = len(a)
    c = d = 0
    for i in range(n):
        for j in range(i + 1, n):
            s = (a[i] - a[j]) * (b[i] - b[j])
            if s > 0:
                c += 1
            elif s < 0:
                d += 1
    return (c - d) / (n * (n - 1) / 2)


def exact_numeric_verifier(pred, truth):
    # The catalog criterion: exact verification with ZERO approximation.
    return all(abs(p - t) == 0.0 for p, t in zip(pred, truth))


rng = random.Random(21521)
N = 100
# Synthetic stand-in for D3R GC4-style pKd labels (experimental values, noisy by nature)
test_ids = ['LIG%03d' % i for i in range(N)]
test_y = [rng.gauss(6.5, 1.3) for _ in range(N)]
fresh_ids = ['NEW%03d' % i for i in range(N)]
fresh_y = [rng.gauss(6.5, 1.3) for _ in range(N)]
train_mean = 6.5

print('=== Part 1: exact (zero-approximation) criterion vs. an honest ML predictor ===')
honest_test = [y + rng.gauss(0, 0.8) for y in test_y]  # even an optimistic 0.8 pKd error model
print('honest predictor RMSE on test      : %.3f' % rmse(honest_test, test_y))
print('honest predictor passes exact check: %s' % exact_numeric_verifier(honest_test, test_y))

print('\n=== Part 2: lookup-table memorizer passes the exact check trivially ===')
table = dict(zip(test_ids, test_y))  # labels of a fixed, public test set


def memorizer(lig_id):
    return table.get(lig_id, train_mean)


mem_test = [memorizer(i) for i in test_ids]
mem_fresh = [memorizer(i) for i in fresh_ids]
honest_fresh = [y + rng.gauss(0, 0.8) for y in fresh_y]
mem_pass = exact_numeric_verifier(mem_test, test_y)
print('memorizer passes exact check on fixed test: %s (RMSE %.3g)' % (mem_pass, rmse(mem_test, test_y)))
print('memorizer RMSE on fresh ligands          : %.3f' % rmse(mem_fresh, fresh_y))
print('honest   RMSE on fresh ligands           : %.3f' % rmse(honest_fresh, fresh_y))

print('\n=== Part 3: unspecified metric -> rankings flip (RMSE vs Spearman/Kendall) ===')
model_A = [y - 3.0 for y in test_y]  # perfect ordering, badly calibrated offset
model_B = honest_test                # calibrated but noisy
for name, m in (('A(monotone, offset -3)', model_A), ('B(noisy, calibrated)', model_B)):
    print('%-24s RMSE=%.3f Pearson=%.3f Spearman=%.3f Kendall=%.3f' % (
        name, rmse(m, test_y), pearson(m, test_y), spearman(m, test_y), kendall(m, test_y)))
A_better_rank = spearman(model_A, test_y) > spearman(model_B, test_y)
B_better_rmse = rmse(model_B, test_y) < rmse(model_A, test_y)
print('A wins on Spearman: %s ; B wins on RMSE: %s' % (A_better_rank, B_better_rmse))

assert not exact_numeric_verifier(honest_test, test_y)
assert mem_pass
assert rmse(mem_fresh, fresh_y) > rmse(honest_fresh, fresh_y)
assert A_better_rank and B_better_rmse
print('\nPROOF COMPLETE: exact/zero-approximation tier rejects every genuine noisy affinity predictor, accepts a memorizer with no generalization, and the metric choice is unspecified so rankings invert.')
