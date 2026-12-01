from functools import lru_cache
import itertools


def coords_to_idx(coords: tuple[int, ...], n: int) -> int:
    idx = 0
    for c in coords:
        idx = idx * n + c
    return idx


def hj_lines(n: int, d: int) -> list[int]:
    lines = []
    for active in range(1, 1 << d):
        fixed_axes = [k for k in range(d) if not ((active >> k) & 1)]
        for const_vals in itertools.product(range(n), repeat=len(fixed_axes)):
            const_map = dict(zip(fixed_axes, const_vals))
            mask = 0
            for t in range(n):
                pt = tuple(t if (active >> k) & 1 else const_map[k] for k in range(d))
                mask |= 1 << coords_to_idx(pt, n)
            lines.append(mask)
    return lines


def geom_lines(n: int, d: int) -> list[int]:
    lines = []
    specs_per_coord = [("c", v) for v in range(n)] + [("+",), ("-",)]
    for combo in itertools.product(specs_per_coord, repeat=d):
        dirs = [s[0] for s in combo if s[0] != "c"]
        if not dirs or dirs[0] != "+":
            continue
        mask = 0
        for t in range(n):
            pt = tuple(
                s[1] if s[0] == "c" else (t if s[0] == "+" else n - 1 - t)
                for s in combo
            )
            mask |= 1 << coords_to_idx(pt, n)
        lines.append(mask)
    return lines


def torus_lines(n: int, d: int) -> list[int]:
    seen = set()
    for p in itertools.product(range(n), repeat=d):
        for v in itertools.product(range(n), repeat=d):
            if not any(v):
                continue
            mask = 0
            for t in range(n):
                pt = tuple((p[k] + t * v[k]) % n for k in range(d))
                mask |= 1 << coords_to_idx(pt, n)
            if mask.bit_count() == n:
                seen.add(mask)
    return sorted(seen)


def solve_tic_tac_toe(n: int, d: int, lines: list[int]) -> int:
    total_cells = n ** d
    all_mask = (1 << total_cells) - 1

    @lru_cache(maxsize=None)
    def minimax(x_mask: int, o_mask: int, x_turn: bool) -> int:
        prev_mask = o_mask if x_turn else x_mask
        for line in lines:
            if (prev_mask & line) == line:
                return -1 if x_turn else 1
        used = x_mask | o_mask
        if used == all_mask:
            return 0
        avail = all_mask ^ used
        if x_turn:
            best = -1
            m = avail
            while m:
                lsb = m & -m
                m ^= lsb
                val = minimax(x_mask | lsb, o_mask, False)
                if val == 1:
                    return 1
                if val > best:
                    best = val
            return best
        else:
            best = 1
            m = avail
            while m:
                lsb = m & -m
                m ^= lsb
                val = minimax(x_mask, o_mask | lsb, True)
                if val == -1:
                    return -1
                if val < best:
                    best = val
            return best

    return minimax(0, 0, True)


def main() -> None:
    print("=== 1. Exact Game-Theoretic Divergence on Small Boards ===")
    for n, d in [(2, 1), (2, 2), (3, 2)]:
        hj = hj_lines(n, d)
        gm = geom_lines(n, d)
        tr = torus_lines(n, d)
        res_hj = solve_tic_tac_toe(n, d, hj)
        res_gm = solve_tic_tac_toe(n, d, gm)
        res_tr = solve_tic_tac_toe(n, d, tr)
        print(
            f"n={n}, d={d}: "
            f"HJ(lines={len(hj)}, outcome={res_hj:+d}) | "
            f"Geom(lines={len(gm)}, outcome={res_gm:+d}) | "
            f"Torus(lines={len(tr)}, outcome={res_tr:+d})"
        )

    print("\n=== 2. Hypergraph Divergence: Hales-Jewett vs. Geometric n^d ===")
    for n, d in [(3, 3), (4, 3), (5, 3), (5, 5), (5, 10), (8, 3)]:
        l_hj = (n + 1) ** d - n ** d
        l_gm = ((n + 2) ** d - n ** d) // 2
        deg_hj = 2 ** d - 1
        deg_gm = (3 ** d - 1) // 2 if (n % 2 == 1) else (2 ** d - 1)
        es_bound = 2 ** n
        print(
            f"n={n}, d={d}: L_HJ={l_hj:,}, L_geom={l_gm:,}, "
            f"ratio={l_hj / l_gm:.4f}, deg_HJ={deg_hj:,}, deg_geom={deg_gm:,}, "
            f"ES(L+deg < 2^n={es_bound}): HJ={l_hj + deg_hj < es_bound}, "
            f"Geom={l_gm + deg_gm < es_bound}"
        )

    print("\n=== 3. Free-Parameter Reward Hack on exact_numeric_verifier ===")
    print(
        "Without fixing width n (or requiring a universal proof for n >= 5), "
        "trivial known scalars satisfy exact_numeric_verifier: "
        "d(2)=2, d_geom(3)=3, d_torus(3)=2."
    )


if __name__ == "__main__":
    main()
