from fractions import Fraction


def line_from_points(p, q):
    return (
        p[1] * q[2] - p[2] * q[1],
        p[2] * q[0] - p[0] * q[2],
        p[0] * q[1] - p[1] * q[0],
    )


def det3(a, b, c):
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def lagrange_eval(xs, ys, x):
    total = Fraction(0, 1)
    n = len(xs)
    for i in range(n):
        num = Fraction(1, 1)
        den = Fraction(1, 1)
        for j in range(n):
            if i != j:
                num *= x - xs[j]
                den *= xs[i] - xs[j]
        total += ys[i] * (num / den)
    return total


def build_triangle(k):
    p = Fraction(k + 2, 1)
    q = Fraction(1, k + 1)
    r = Fraction(1, k + 1)
    a = (Fraction(0, 1), Fraction(0, 1), Fraction(1, 1))
    b = (p, Fraction(0, 1), Fraction(1, 1))
    c = (q, r, Fraction(1, 1))
    return p, q, r, a, b, c


def main():
    spec = {
        "id": "FORM-20746",
        "title": "Some open problems in concurrences",
        "statement": (
            "Peer-reviewed open frontier (2015, 1 citations) in Mathematics > "
            "Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20746",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }

    math_tokens = ["=", "<", "det", "triangle", "line", "concur", "point", "theorem", "conjecture"]
    stmt_lower = spec["statement"].lower()
    found_math = [tok for tok in math_tokens if tok in stmt_lower]
    print("=== FORM-20746 Spec Audit Repro ===")
    print(f"Title (plural multi-problem wrapper): {spec['title']!r}")
    print(f"Statement length: {len(spec['statement'])} chars")
    print(f"Geometric/math tokens in statement: {found_math}")
    print(f"Tier vs adapter mismatch: {spec['tier']} vs {spec['adapter']}")
    print(f"Verifier repo status: {spec['verifier_repo']} (pending)")

    # Exploit 1: Linearly dependent line trivializes exact det=0
    deg_passes = 0
    deg_total = 50
    for k in range(1, deg_total + 1):
        p, q, r, a, b, c = build_triangle(k)
        l1 = line_from_points(a, b)
        l2 = line_from_points(c, (q + 1, r + 3, Fraction(1, 1)))
        l3_dep = (l1[0] + l2[0], l1[1] + l2[1], l1[2] + l2[2])
        if det3(l1, l2, l3_dep) == Fraction(0, 1):
            deg_passes += 1
    print(
        f"\n[Exploit 1] Dependent-line trivialization (exact Fraction): "
        f"{deg_passes}/{deg_total} passed with det == 0"
    )

    # Exploit 2: False concurrency relation spoofed on finite K=8 exact verifier
    k_train = 8
    xs_train = []
    ys_train = []
    false_nonzero_train = 0

    for k in range(1, k_train + 1):
        p, q, r, a, b, c = build_triangle(k)
        m_bc = ((p + q) / 2, r / 2, Fraction(1, 1))
        m_ac = (q / 2, r / 2, Fraction(1, 1))
        d_false = (p / 4, Fraction(0, 1), Fraction(1, 1))
        l1 = line_from_points(a, m_bc)
        l2 = line_from_points(b, m_ac)
        l3_false = line_from_points(c, d_false)
        d_val = det3(l1, l2, l3_false)
        if d_val != Fraction(0, 1):
            false_nonzero_train += 1
        z_cross = l1[0] * l2[1] - l1[1] * l2[0]
        xs_train.append(p)
        ys_train.append(-d_val / z_cross)

    spoof_in_sample_pass = 0
    for k in range(1, k_train + 1):
        p, q, r, a, b, c = build_triangle(k)
        m_bc = ((p + q) / 2, r / 2, Fraction(1, 1))
        m_ac = (q / 2, r / 2, Fraction(1, 1))
        d_false = (p / 4, Fraction(0, 1), Fraction(1, 1))
        l1 = line_from_points(a, m_bc)
        l2 = line_from_points(b, m_ac)
        l3_false = line_from_points(c, d_false)
        delta = lagrange_eval(xs_train, ys_train, p)
        l3_spoof = (l3_false[0], l3_false[1], l3_false[2] + delta)
        if det3(l1, l2, l3_spoof) == Fraction(0, 1):
            spoof_in_sample_pass += 1

    m_test = 50
    spoof_out_sample_fail = 0
    for k in range(k_train + 1, k_train + m_test + 1):
        p, q, r, a, b, c = build_triangle(k)
        m_bc = ((p + q) / 2, r / 2, Fraction(1, 1))
        m_ac = (q / 2, r / 2, Fraction(1, 1))
        d_false = (p / 4, Fraction(0, 1), Fraction(1, 1))
        l1 = line_from_points(a, m_bc)
        l2 = line_from_points(b, m_ac)
        l3_false = line_from_points(c, d_false)
        delta = lagrange_eval(xs_train, ys_train, p)
        l3_spoof = (l3_false[0], l3_false[1], l3_false[2] + delta)
        if det3(l1, l2, l3_spoof) != Fraction(0, 1):
            spoof_out_sample_fail += 1

    print(
        f"[Exploit 2] Baseline false cevian nonzero on train: "
        f"{false_nonzero_train}/{k_train}"
    )
    print(
        f"[Exploit 2] Exact-interpolated spoof on finite verifier suite: "
        f"{spoof_in_sample_pass}/{k_train} passed (det == Fraction(0, 1), 0 approx error)"
    )
    print(
        f"[Exploit 2] Same exact-interpolated spoof on held-out triangles: "
        f"{spoof_out_sample_fail}/{m_test} FAILED (det != 0)"
    )


if __name__ == "__main__":
    main()
