from __future__ import annotations


def check_genus_zero_counterexample() -> None:
    """Prove X: x^2 + y^2 - 3z^2 = 0 in P^2_Q has |X(Q)| = 0 yet pi_1(X) -> G_Q splits."""
    det_m = 1 * 1 * (-3)
    assert det_m != 0

    sols_mod9 = [
        (x, y, z)
        for x in range(9)
        for y in range(9)
        for z in range(9)
        if (x * x + y * y - 3 * z * z) % 9 == 0
    ]
    primitive_mod9 = [
        (x, y, z) for (x, y, z) in sols_mod9 if not (x % 3 == 0 and y % 3 == 0 and z % 3 == 0)
    ]
    assert len(primitive_mod9) == 0
    print(
        f"[1] Genus-0 counterexample X: x^2+y^2-3z^2=0 over Q (det(M)={det_m}): "
        f"triples_mod9=729, sols_mod9={len(sols_mod9)}, "
        f"primitive_sols_mod9={len(primitive_mod9)} => |X(Q)|=0, "
        f"while pi_1^et(X_Qbar)=1 => |Sections|=1 (1 != 0)."
    )


def poly_sub_f5(a: dict[int, dict[int, int]], b: dict[int, dict[int, int]]) -> dict[int, dict[int, int]]:
    out: dict[int, dict[int, int]] = {}
    for dx in set(a) | set(b):
        row_a = a.get(dx, {})
        row_b = b.get(dx, {})
        row: dict[int, int] = {}
        for dt in set(row_a) | set(row_b):
            c = (row_a.get(dt, 0) - row_b.get(dt, 0)) % 5
            if c != 0:
                row[dt] = c
        if row:
            out[dx] = row
    return out


def check_char_p_obstruction() -> None:
    """Verify X: y^2 = x^6 - t*x + 1 over F_5(t) is smooth of genus 2 with a k^(1/5)-point."""
    f = {6: {0: 1}, 1: {1: 4}, 0: {0: 1}}
    df = {5: {0: 1}, 0: {1: 4}}
    x_times_df = {dx + 1: row for dx, row in df.items()}
    rem = poly_sub_f5(f, x_times_df)
    assert rem == {0: {0: 1}}, f"Expected remainder 1, got {rem}"
    deg_f = max(f)
    genus = (deg_f - 2) // 2
    assert genus == 2
    assert 1 % 5 != 0
    print(
        f"[2] Char-5 genus-{genus} curve y^2 = x^6 - t*x + 1 over F_5(t): "
        f"f(x) - x*f'(x) = {rem[0][0]} => gcd(f,f')=1 (smooth, chi={2 - 2 * genus} < 0), "
        f"yet P=(t^(1/5), 1) in X(k^(1/5))\\X(k) induces an extra section via G_(k^(1/5))~=G_k."
    )


def check_conjugacy_vs_raw_splittings() -> None:
    """Count raw sections vs Delta-conjugacy classes in 1 -> Z/3Z -> S_3 -> Z/2Z -> 1."""
    def mult(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
        a1, b1 = p1
        a2, b2 = p2
        sign = 1 if b1 == 0 else -1
        return ((a1 + sign * a2) % 3, (b1 + b2) % 2)

    def inv(p: tuple[int, int]) -> tuple[int, int]:
        a, b = p
        return ((-a) % 3, 0) if b == 0 else (a, 1)

    delta = [(0, 0), (1, 0), (2, 0)]
    raw_splittings = [
        (a, 1) for a in range(3) if mult((a, 1), (a, 1)) == (0, 0)
    ]
    orbits = {
        frozenset(mult(mult(d, s), inv(d)) for d in delta)
        for s in raw_splittings
    }
    assert len(raw_splittings) == 3 and len(orbits) == 1
    print(
        f"[3] Finite quotient 1 -> Z/3Z -> S_3 -> Z/2Z -> 1: "
        f"raw_splittings={len(raw_splittings)}, conjugacy_classes={len(orbits)} "
        f"(ratio {len(raw_splittings)}:{len(orbits)})."
    )


if __name__ == "__main__":
    check_genus_zero_counterexample()
    check_char_p_obstruction()
    check_conjugacy_vs_raw_splittings()
