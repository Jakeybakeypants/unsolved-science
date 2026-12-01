import random
import statistics

# Stdlib-only toy VKF/JSM-style demonstration (no numpy needed).
# VKF hypotheses: intersections of >=2 positive examples (bitsets) that are
# non-empty and not contained in any negative example.

NF = 12


def make_obj(rng, positive):
    bits = 0
    for f in range(NF):
        if f < 3:
            p = 0.85 if positive else 0.35
        else:
            p = 0.5
        if rng.random() < p:
            bits |= 1 << f
    return bits


def embedded(h, negs):
    return any((h & n) == h for n in negs)


def exact_hypotheses(pos, negs):
    seen = set()
    frontier = set()
    for i in range(len(pos)):
        for j in range(i + 1, len(pos)):
            frontier.add(pos[i] & pos[j])
    seen |= frontier
    while frontier:
        nxt = set()
        for a in frontier:
            for p in pos:
                b = a & p
                if b not in seen:
                    nxt.add(b)
        seen |= nxt
        frontier = nxt
    return {h for h in seen if h != 0 and not embedded(h, negs)}


def sampled_hypotheses(pos, negs, seed, chains):
    # randomized (coupling-Markov-chain style) VKF hypothesis generation
    rng = random.Random(seed)
    out = set()
    for _ in range(chains):
        order = pos[:]
        rng.shuffle(order)
        cur = order[0]
        changed = False
        for p in order[1:]:
            new = cur & p
            if new == 0 or embedded(new, negs):
                continue
            cur = new
            changed = True
        if changed:
            out.add(cur)
    return out


def accuracy(hyps, test):
    ok = 0
    for bits, label in test:
        pred = any((h & bits) == h for h in hyps)
        ok += (pred == label)
    return ok / len(test)


def main():
    rng = random.Random(12345)
    pos = [make_obj(rng, True) for _ in range(40)]
    negs = [make_obj(rng, False) for _ in range(40)]
    test = [(make_obj(rng, True), True) for _ in range(150)] + \
           [(make_obj(rng, False), False) for _ in range(150)]

    exact = exact_hypotheses(pos, negs)
    exact_acc = accuracy(exact, test)
    print("Exact (deterministic, full enumeration): n_hyp=%d test_acc=%.4f" % (len(exact), exact_acc))

    counts = []
    accs = []
    for seed in range(300):
        h = sampled_hypotheses(pos, negs, seed, chains=12)
        counts.append(len(h))
        accs.append(accuracy(h, test))

    print("Randomized VKF-style run over 300 seeds, SAME data, SAME algorithm:")
    print("  hypothesis count: min=%d max=%d mean=%.2f distinct values=%d" % (
        min(counts), max(counts), statistics.mean(counts), len(set(counts))))
    print("  test accuracy   : min=%.4f max=%.4f mean=%.4f" % (
        min(accs), max(accs), statistics.mean(accs)))

    # Exploit 1: an 'exact numeric match' on a count is satisfiable by seed search
    # for essentially any target in the observed range.
    targets_hit = 0
    targets = sorted(set(counts))
    for t in targets:
        if any(c == t for c in counts):
            targets_hit += 1
    print("  exact-count targets reachable by picking a seed: %d / %d" % (targets_hit, len(targets)))

    # Exploit 2: cherry-picked seed reports an inflated headline accuracy
    best = max(range(300), key=lambda s: accs[s])
    worst = min(range(300), key=lambda s: accs[s])
    print("  cherry-picked seed %d reports acc=%.4f vs worst seed %d acc=%.4f (gap %.4f)" % (
        best, accs[best], worst, accs[worst], accs[best] - accs[worst]))

    # Exploit 3: sampled results are strict subsets of exact set; the exact set is
    # never specified by the spec, so which 'exact' quantity is checked is ambiguous.
    subset_all = all(sampled_hypotheses(pos, negs, s, 12) <= exact for s in range(20))
    print("  sampled sets are strict subsets of exact set (ambiguous 'exact' target):", subset_all,
          "| sampled size at seed 0 = %d vs exact %d" % (counts[0], len(exact)))

    # Exploit 4: vacuous claim. Spec names no dataset, no target value, no statement.
    # Any self-consistent exact computation (e.g. on an empty context) is 'zero approximation'.
    empty = exact_hypotheses([], [])
    print("  vacuous empty-context 'exact verification' yields n_hyp=%d (trivially exact, meaningless)" % len(empty))

    assert max(counts) > min(counts)
    assert len(set(counts)) > 1
    assert len(empty) == 0
    print("CONFIRMED: exact_numeric_verifier / tier1_formal is not identifiable for an empirical, randomized VKF problem; seed/dataset choice determines the 'exact' outcome.")


main()
