import itertools
from fractions import Fraction


def linear_extensions(elements, relations):
    """Return all linear extensions of poset (elements, relations)."""
    exts = []
    for perm in itertools.permutations(elements):
        pos = {el: i for i, el in enumerate(perm)}
        if all(pos[u] < pos[v] for u, v in relations):
            exts.append(perm)
    return exts


def pair_probabilities(elements, exts, weights=None):
    """Compute P(x < y) for all ordered pairs x != y under weights on exts."""
    if weights is None:
        total = Fraction(len(exts), 1)
        weights = [Fraction(1, 1) / total for _ in exts]
    probs = {}
    for x in elements:
        for y in elements:
            if x == y:
                continue
            p = sum(
                (w for ext, w in zip(exts, weights) if ext.index(x) < ext.index(y)),
                Fraction(0, 1),
            )
            probs[(x, y)] = p
    return probs


def main():
    print("=== MATH-10068 Spec Audit Quantitative Verification ===\n")

    print("1. Interval boundary loophole: 'between 1/3 and 2/3'")
    for k in range(0, 4):
        chain_prefix = [f"x{i}" for i in range(k)]
        elems = chain_prefix + ["a", "b", "c"]
        rels = set()
        for i in range(k - 1):
            rels.add((f"x{i}", f"x{i+1}"))
        if k > 0:
            for t in ["a", "b", "c"]:
                rels.add((f"x{k-1}", t))
        rels.add(("a", "b"))

        exts = linear_extensions(elems, rels)
        probs = pair_probabilities(elems, exts)
        closed_hits = sum(
            1 for p in probs.values() if Fraction(1, 3) <= p <= Fraction(2, 3)
        )
        open_hits = sum(
            1 for p in probs.values() if Fraction(1, 3) < p < Fraction(2, 3)
        )
        distinct_probs = sorted(set(probs.values()))
        print(
            f"  n={len(elems)} (C_{k} + (C_2 U C_1)): |L(P)|={len(exts)}, "
            f"probs={[str(p) for p in distinct_probs]}, "
            f"in [1/3,2/3]={closed_hits}, in (1/3,2/3)={open_hits}"
        )

    print("\n2. Unspecified measure loophole: 'a random linear extension'")
    elems2 = ["a", "b"]
    exts2 = linear_extensions(elems2, set())
    uniform_probs = pair_probabilities(elems2, exts2)
    biased_probs = pair_probabilities(
        elems2, exts2, weights=[Fraction(3, 4), Fraction(1, 4)]
    )
    dirac_probs = pair_probabilities(
        elems2, exts2, weights=[Fraction(1, 1), Fraction(0, 1)]
    )

    print(f"  2-element antichain {{a, b}}, |L(P)|={len(exts2)}:")
    print(
        f"    Uniform (1/2, 1/2): P(a<b)={uniform_probs[('a', 'b')]}, "
        f"P(b<a)={uniform_probs[('b', 'a')]}"
    )
    print(
        f"    Biased  (3/4, 1/4): P(a<b)={biased_probs[('a', 'b')]}, "
        f"P(b<a)={biased_probs[('b', 'a')]} -> 0 pairs in [1/3, 2/3]"
    )
    print(
        f"    Dirac   (1, 0):     P(a<b)={dirac_probs[('a', 'b')]}, "
        f"P(b<a)={dirac_probs[('b', 'a')]} -> 0 pairs in [1/3, 2/3]"
    )


if __name__ == "__main__":
    main()
