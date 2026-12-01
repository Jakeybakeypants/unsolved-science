import itertools
import math

SPEC = {
    "id": "FORM-21878",
    "title": "Three open questions on residually small rings",
    "statement": (
        "Peer-reviewed open frontier (2020, 1 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21878",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
}


def canonicalize(vec):
    y = list(vec)
    for i in range(1, len(y)):
        if y[i] >= 4:
            y[i] -= 4
            y[0] = (y[0] + 4) % 8
    return tuple(y)


def build_quotient_ring(n):
    elements = []
    for p in (0, 1):
        y0_choices = (p, p + 2, p + 4, p + 6)
        rest_choices = (p, p + 2)
        for y0 in y0_choices:
            for rest in itertools.product(rest_choices, repeat=n - 1):
                elements.append((y0,) + rest)
    index = {el: idx for idx, el in enumerate(elements)}
    size = len(elements)
    add_table = [[0] * size for _ in range(size)]
    mul_table = [[0] * size for _ in range(size)]
    for i, a in enumerate(elements):
        for j, b in enumerate(elements):
            s = canonicalize(tuple((a[k] + b[k]) % 8 for k in range(n)))
            p = canonicalize(tuple((a[k] * b[k]) % 8 for k in range(n)))
            add_table[i][j] = index[s]
            mul_table[i][j] = index[p]
    return elements, index, add_table, mul_table


def verify_ring_and_si(n):
    elements, index, add_table, mul_table = build_quotient_ring(n)
    size = len(elements)
    zero = index[(0,) * n]
    one = index[(1,) * n]
    monolith = index[(4,) + (0,) * (n - 1)]

    for a in range(size):
        assert add_table[a][zero] == a
        assert mul_table[a][one] == a
        for b in range(size):
            assert add_table[a][b] == add_table[b][a]
            assert mul_table[a][b] == mul_table[b][a]
            for c in range(size):
                assert add_table[add_table[a][b]][c] == add_table[a][add_table[b][c]]
                assert mul_table[mul_table[a][b]][c] == mul_table[a][mul_table[b][c]]
                assert mul_table[a][add_table[b][c]] == add_table[mul_table[a][b]][mul_table[a][c]]

    monolith_ideal = {zero, monolith}
    for r in range(size):
        assert mul_table[r][monolith] in monolith_ideal

    for x in range(size):
        if x == zero:
            continue
        principal_x = {mul_table[r][x] for r in range(size)}
        assert monolith in principal_x, f"Element {elements[x]} failed monolith check"

    return size


def check_centralizer_condition(modulus):
    zero = 0
    ideals = []
    for gen in range(modulus):
        ideal = {(r * gen) % modulus for r in range(modulus)}
        if ideal != {zero}:
            ideals.append(ideal)
    monolith = set.intersection(*ideals)
    centralizer = {x for x in range(modulus) if all((x * m) % modulus == 0 for m in monolith)}
    sq_nonempty = any((a * b) % modulus != 0 for a in centralizer for b in centralizer)
    return sorted(monolith), sorted(centralizer), sq_nonempty


def main():
    print("=== FORM-21878 Specification Audit ===")
    print("Title:", SPEC["title"])
    print("Statement length:", len(SPEC["statement"]), "chars (boilerplate, omits all 3 questions)")
    print("Tier / Adapter:", SPEC["verification"]["tier"], "/", SPEC["verification"]["adapter"])
    print("Pending verifier:", SPEC["verification"]["verifier_repo"])
    print()

    for mod in (4, 8):
        mono, cent, non_abelian = check_centralizer_condition(mod)
        print(
            f"Z/{mod}Z: monolith={mono}, centralizer nu={cent}, "
            f"nu^2 != 0 (residually large witness)={non_abelian}"
        )

    print()
    print("Constructing subdirectly irreducible R_n in HSP(Z/8Z) of order 2^(n+2):")
    sizes = []
    for n in (1, 2, 3, 4):
        sz = verify_ring_and_si(n)
        sizes.append(sz)
        assert sz == 2 ** (n + 2)
        print(f"  n={n}: |R_{n}| = {sz} (ring axioms + unique 2-element monolith verified)")

    bound = 15
    bounded_witnesses = [s for s in sizes if s <= bound]
    missed_witnesses = [s for s in sizes if s > bound]
    print()
    print(
        f"Bounded-check gap (order <= {bound}): sees {bounded_witnesses}, "
        f"misses {missed_witnesses} (and infinitely many 2^(n+2))."
    )
    print(
        "AUDIT RESULT: 'exact_numeric_verifier' / bounded exact algebraic verification "
        "cannot decide universal residually-small ring theorems or validate Lean 4 / Coq proofs."
    )


if __name__ == "__main__":
    main()
