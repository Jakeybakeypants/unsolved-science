import random
import math

# FORM-21772: 'Complex and dynamic population structures: synthesis, open questions, and future directions'
# (Soft Computing 2013, evolutionary-algorithm population structures).
# The catalog gives tier1_formal / exact_numeric_verifier ('zero approximation'),
# but the underlying subject is a stochastic, empirical comparison of population
# structures. No theorem, instance, budget, metric or seed protocol is specified.
# This script (stdlib only) shows that any 'exact' numeric claim of the form
# 'structure A beats structure B' is exactly reproducible yet can be made true
# in either direction by choosing the seed, or by choosing the unspecified budget.

N = 20          # population size
L = 32          # genome bits (8 deceptive trap blocks of 4 bits)
CHECK = (3, 6, 12, 30)
GENS = max(CHECK)
POP4 = [bin(i).count('1') for i in range(16)]


def fitness(x):
    total = 0
    for b in range(8):
        u = POP4[(x >> (4 * b)) & 15]
        total += 4 if u == 4 else 3 - u
    return total


def run(seed, ring):
    rng = random.Random(seed)
    pop = [rng.getrandbits(L) for _ in range(N)]
    fit = [fitness(x) for x in pop]
    out = {}
    full = (1 << L) - 1
    for g in range(1, GENS + 1):
        newpop = []
        for i in range(N):
            parents = []
            for _ in range(2):
                if ring:
                    a = (i + rng.randrange(-2, 3)) % N
                    b = (i + rng.randrange(-2, 3)) % N
                else:
                    a = rng.randrange(N)
                    b = rng.randrange(N)
                parents.append(a if fit[a] >= fit[b] else b)
            mask = rng.getrandbits(L)
            child = ((pop[parents[0]] & mask) | (pop[parents[1]] & ~mask)) & full
            if rng.random() < 0.6:
                child ^= 1 << rng.randrange(L)
            newpop.append(child)
        pop = newpop
        fit = [fitness(x) for x in pop]
        if g in CHECK:
            out[g] = max(fit)
    return out


def main():
    S = 100
    pan = [run(s, False) for s in range(S)]
    rng_ = [run(s, True) for s in range(S)]

    # 1. exact reproducibility does not imply validity of the claim
    again = run(7, True)
    print('Re-run seed 7 identical (exact reproducibility):', again == rng_[7])

    # 2. seed cherry-picking at a fixed budget
    g = CHECK[-1]
    wins_ring = [s for s in range(S) if rng_[s][g] > pan[s][g]]
    wins_pan = [s for s in range(S) if pan[s][g] > rng_[s][g]]
    ties = S - len(wins_ring) - len(wins_pan)
    print('Budget=%d generations, %d seeds: ring>panmictic on %d seeds, panmictic>ring on %d seeds, ties %d'
          % (g, S, len(wins_ring), len(wins_pan), ties))
    if wins_ring:
        s = wins_ring[0]
        print('  Seed %d: claim "ring beats panmictic" is exactly true (%d vs %d)' % (s, rng_[s][g], pan[s][g]))
    if wins_pan:
        s = wins_pan[0]
        print('  Seed %d: claim "panmictic beats ring" is exactly true (%d vs %d)' % (s, pan[s][g], rng_[s][g]))
    print('  Both opposite exact claims have a passing seed:', bool(wins_ring) and bool(wins_pan))

    # 3. unspecified-budget dependence of the aggregate
    print('Mean best fitness by generation budget (mean over %d seeds):' % S)
    for c in CHECK:
        mp = sum(r[c] for r in pan) / S
        mr = sum(r[c] for r in rng_) / S
        d = [rng_[s][c] - pan[s][c] for s in range(S)]
        md = sum(d) / S
        sd = math.sqrt(sum((x - md) ** 2 for x in d) / (S - 1))
        se = sd / math.sqrt(S) if sd > 0 else 0.0
        print('  gens=%2d panmictic=%.3f ring=%.3f diff(ring-pan)=%+.3f  se=%.3f' % (c, mp, mr, md, se))
    print('Conclusion: the winner and its margin depend on seed and budget, neither of which the spec fixes;')
    print('the stated tier (exact, zero approximation) cannot verify this empirical claim, and the verifier is pending.')


main()
