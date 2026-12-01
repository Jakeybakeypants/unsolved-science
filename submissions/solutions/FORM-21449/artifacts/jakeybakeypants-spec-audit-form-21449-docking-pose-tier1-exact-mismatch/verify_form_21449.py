import random, math
from fractions import Fraction

UNIVERSE = [(r, t) for r in range(40) for t in range(4)]


def make_target(rng, n_poses=20):
    ref = set(rng.sample(UNIVERSE, 12))
    poses = []
    for _ in range(n_poses):
        k = rng.randint(0, 10)
        s = set(ref)
        for d in rng.sample(sorted(s), k):
            s.discard(d)
        # type swaps: same residue contacted, different interaction type
        j = rng.randint(0, 4)
        swapped = rng.sample(sorted(s), min(j, len(s)))
        for (r, t) in swapped:
            s.discard((r, t))
            s.add((r, (t + 1) % 4))
        add = rng.sample(UNIVERSE, rng.randint(0, 8))
        s |= set(add)
        rmsd = abs(0.5 + 0.35 * k + 0.2 * len(add) + 0.1 * j + rng.gauss(0, 1.2))
        poses.append((s, rmsd))
    return ref, poses


def tanimoto(a, b):
    return len(a & b) / len(a | b) if (a | b) else 1.0


def residue_jaccard(a, b):
    ra = {r for r, _ in a}
    rb = {r for r, _ in b}
    return len(ra & rb) / len(ra | rb) if (ra | rb) else 1.0


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if (a or b) else 1.0


def pick(ref, poses, sim):
    scores = [sim(ref, p[0]) for p in poses]
    best = max(scores)
    idx = [i for i, s in enumerate(scores) if abs(s - best) < 1e-12]
    return idx[0], idx


def make_set(seed, n=300):
    rng = random.Random(seed)
    return [make_target(rng) for _ in range(n)]


def main():
    bench = make_set(1)
    N = len(bench)
    sims = {'tanimoto_edges': tanimoto, 'residue_jaccard': residue_jaccard, 'dice_edges': dice}

    print('=== (1) Under-specified similarity: same task, different definitions ===')
    picks = {}
    for name, f in sims.items():
        ok = 0
        ch = []
        for ref, poses in bench:
            i, _ = pick(ref, poses, f)
            ch.append(i)
            ok += poses[i][1] < 2.0
        picks[name] = ch
        print(f'{name:16s} top-1 success (RMSD<2A) = {ok / N:.3f}')
    names = list(sims)
    dis_td = sum(picks[names[0]][i] != picks[names[1]][i] for i in range(N)) / N
    dis_dd = sum(picks[names[0]][i] != picks[names[2]][i] for i in range(N)) / N
    print(f'targets where tanimoto vs residue_jaccard pick a different pose: {dis_td:.3f}')
    print(f'targets where tanimoto vs dice pick a different pose: {dis_dd:.3f}')

    ties = 0
    tie_differs = 0
    for ref, poses in bench:
        _, idx = pick(ref, poses, tanimoto)
        if len(idx) > 1:
            ties += 1
            if (max(poses[i][1] for i in idx) < 2.0) != (min(poses[i][1] for i in idx) < 2.0):
                tie_differs += 1
    print(f'top-score ties (tie-break unspecified): {ties}/{N}; tie-break flips success/fail in {tie_differs}')

    print('=== (2) Fixed benchmark overfitting: lookup table passes without any interaction graph ===')
    table = {t: min(range(len(p)), key=lambda i: p[i][1]) for t, (_, p) in enumerate(bench)}
    fixed_ok = sum(bench[t][1][table[t]][1] == min(x[1] for x in bench[t][1]) for t in range(N)) / N
    fresh = make_set(2)
    fresh_ok = sum(fresh[t][1][table[t]][1] == min(x[1] for x in fresh[t][1]) for t in range(N)) / N
    sim_fresh = sum(fresh[t][1][pick(fresh[t][0], fresh[t][1], tanimoto)[0]][1] ==
                    min(x[1] for x in fresh[t][1]) for t in range(N)) / N
    print(f'memorised table, fixed set best-pose hit rate = {fixed_ok:.3f} (perfect, zero computation of similarity)')
    print(f'memorised table, fresh set best-pose hit rate = {fresh_ok:.3f} (chance ~ {1 / 20:.3f})')
    print(f'real tanimoto selector, fresh set hit rate    = {sim_fresh:.3f}')

    print('=== (3) "Zero approximation" is ill-defined for float RMSD ===')
    rng = random.Random(3)
    sq = [rng.uniform(0.01, 30.0) * 10 ** rng.uniform(-6, 2) for _ in range(500)]
    vals = set()
    for _ in range(50):
        rng.shuffle(sq)
        s = 0.0
        for x in sq:
            s += x
        vals.add(math.sqrt(s / len(sq)))
    exact = Fraction(0)
    for x in sq:
        exact += Fraction(x)
    print(f'distinct float RMSD bit patterns over 50 atom orderings: {len(vals)}')
    print(f'spread = {max(vals) - min(vals):.3e}; fsum result = {math.sqrt(math.fsum(sq) / len(sq))!r}')
    print('exact rational sum exists but sqrt is irrational, so an exact check of RMSD is not meaningful')

    assert dis_td > 0.2
    assert fixed_ok == 1.0 and fresh_ok < 0.15
    assert len(vals) > 1
    print('RESULT: tier1_formal / exact_numeric_verifier does not fit this empirical docking-pose task.')


main()
