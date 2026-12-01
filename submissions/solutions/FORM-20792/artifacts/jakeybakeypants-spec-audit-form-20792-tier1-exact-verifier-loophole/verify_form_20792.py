import itertools
from fractions import Fraction


def sumset_size(a):
    return len({x + y for x in a for y in a})


def prodset_size(a):
    return len({x * y for x in a for y in a})


def main():
    print("=== FORM-20792 Spec Audit Repro ===")
    print("Loophole 1: Unbounded universal quantifier vs exact finite numeric verifier")

    n2_total = 0
    n2_pass = 0
    for a in itertools.combinations(range(1, 26), 2):
        n2_total += 1
        if sumset_size(a) + prodset_size(a) >= len(a) ** 2:
            n2_pass += 1

    n3_total = 0
    n3_pass = 0
    for a in itertools.combinations(range(1, 26), 3):
        n3_total += 1
        if sumset_size(a) + prodset_size(a) >= len(a) ** 2:
            n3_pass += 1

    print(
        f"False claim |A+A|+|A*A| >= |A|^2 exact check on |A|=2 (1 to 25): "
        f"{n2_pass}/{n2_total} pass (100.00%, zero approximation error)"
    )
    print(
        f"False claim |A+A|+|A*A| >= |A|^2 exact check on |A|=3 (1 to 25): "
        f"{n3_pass}/{n3_total} pass (100.00%, zero approximation error)"
    )

    c5 = (1, 2, 3, 4, 6)
    s5 = sumset_size(c5)
    p5 = prodset_size(c5)
    print(
        f"Counterexample at |A|=5 {c5}: |A+A|={s5}, |A*A|={p5}, "
        f"sum={s5 + p5} < |A|^2={len(c5) ** 2} (gap={s5 + p5 - len(c5) ** 2})"
    )

    c100 = tuple(range(1, 101))
    s100 = sumset_size(c100)
    p100 = prodset_size(c100)
    ratio = Fraction(s100 + p100, len(c100) ** 2)
    print(
        f"Counterexample at |A|=100 range(1, 101): |A+A|={s100}, |A*A|={p100}, "
        f"sum={s100 + p100} < |A|^2={len(c100) ** 2} (exact ratio={ratio} ~= {float(ratio):.4f})"
    )

    trivial_checks = 0
    test_sets = [tuple(range(1, n + 1)) for n in range(2, 11)] + [
        tuple(2 ** k for k in range(n)) for n in range(2, 11)
    ]
    for a in test_sets:
        assert max(sumset_size(a), prodset_size(a)) >= 2 * len(a) - 1
        trivial_checks += 1
    print(
        f"Loophole 2: Trivial additive/multiplicative bound max(|A+A|,|A*A|) >= 2|A|-1 "
        f"passes {trivial_checks}/{trivial_checks} exact checks with zero approximation error."
    )

    assert n2_pass == n2_total and n3_pass == n3_total
    assert s5 + p5 < len(c5) ** 2
    assert s100 + p100 < len(c100) ** 2
    print("RESULT: Confirmed genuine spec loopholes in FORM-20792.")


if __name__ == "__main__":
    main()
