import math

SPEC = {
    "id": "FORM-21595",
    "title": "On two of John Leech's unsolved problems concerning Rational cuboids",
    "statement": "Peer-reviewed open frontier (2015, 2 citations) in Mathematics > Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21595",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
}


def is_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def cuboid_residuals(a: int, b: int, c: int) -> tuple[int, int, int, int]:
    pairs = [a * a + b * b, b * b + c * c, c * c + a * a, a * a + b * b + c * c]
    return tuple(val - math.isqrt(val) ** 2 for val in pairs)


def main() -> None:
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "^", "forall", "exists", "cuboid", "diagonal", "rational"]
    present_tokens = [tok for tok in math_tokens if tok in stmt.lower()]

    print("=== FORM-21595 Specification Audit ===")
    print(f"Statement length: {len(stmt)} chars")
    print(f"Mathematical/domain tokens found in statement: {len(present_tokens)} ({present_tokens})")
    print(f"Title references multiple problems ('two'): {'two' in SPEC['title'].lower()}")
    print(f"Tier/adapter pairing: {SPEC['tier']} + {SPEC['adapter']}")
    print(f"Verifier repo pending: {'pending' in SPEC['verifier_repo']} ({SPEC['verifier_repo']})")
    print(f"Execution environment: {SPEC['compute_runs_on']}")
    print(f"Criteria contains disjunctive 'or' branch: {' or ' in SPEC['criteria'].lower()}")

    degenerate_solutions = []
    for m in range(2, 12):
        for n in range(1, m):
            if (m - n) % 2 == 1 and math.gcd(m, n) == 1:
                p = m * m - n * n
                q = 2 * m * n
                res = cuboid_residuals(p, q, 0)
                if res == (0, 0, 0, 0):
                    degenerate_solutions.append((p, q, 0))

    euler_bricks = []
    for m in range(2, 8):
        for n in range(1, m):
            if (m - n) % 2 == 1 and math.gcd(m, n) == 1:
                u = m * m - n * n
                v = 2 * m * n
                w = m * m + n * n
                a = u * abs(4 * v * v - w * w)
                b = v * abs(4 * u * u - w * w)
                c = 4 * u * v * w
                g = math.gcd(a, math.gcd(b, c))
                a, b, c = a // g, b // g, c // g
                res = cuboid_residuals(a, b, c)
                if res[:3] == (0, 0, 0) and a > 0 and b > 0 and c > 0:
                    euler_bricks.append((tuple(sorted((a, b, c))), res[3]))

    print("\n=== Quantitative Diophantine Loophole Demo ===")
    print(f"Degenerate exact cuboid solutions (c=0) with zero residual on all 4 equations: {len(degenerate_solutions)}")
    print(f"Example degenerate solutions: {degenerate_solutions[:3]}")
    print(f"Primitive Sounderson Euler bricks with zero residual on all 3 face diagonals: {len(euler_bricks)}")
    smallest_brick, space_res = min(euler_bricks, key=lambda item: item[0][2])
    print(f"Smallest primitive Euler brick: edges={smallest_brick}, face_residuals=(0, 0, 0), space_residual={space_res}")
    scaled = tuple(7 * x for x in smallest_brick)
    print(f"Unrestricted scaling multiplicity example (7x): edges={scaled}, face_residuals={cuboid_residuals(*scaled)[:3]}")
    print("Conclusion: exact_numeric_verifier cannot validate universal non-existence claims and admits degenerate/ambiguous targets without explicit equations and non-degeneracy constraints.")


if __name__ == "__main__":
    main()
