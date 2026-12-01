from fractions import Fraction


def build_prefix_matrix(n: int) -> list[list[Fraction]]:
    # Matrix M where M[k][j] = 1 if j <= k else 0 (indicator of {1 to k+1})
    return [
        [Fraction(1) if j <= k else Fraction(0) for j in range(n)]
        for k in range(n)
    ]


def solve_lower_triangular(m: list[list[Fraction]], rhs: list[Fraction]) -> list[Fraction]:
    n = len(rhs)
    mu = [Fraction(0)] * n
    for k in range(n):
        acc = rhs[k]
        for j in range(k):
            acc -= m[k][j] * mu[j]
        mu[k] = acc / m[k][k]
    return mu


def max_subset_measure(mu: list[Fraction]) -> Fraction:
    pos_sum = sum(x for x in mu if x > 0)
    neg_sum = sum(-x for x in mu if x < 0)
    return max(pos_sum, neg_sum)


def total_variation(mu: list[Fraction]) -> Fraction:
    return sum(abs(x) for x in mu)


def main() -> None:
    print("FORM-21876 Spec Audit: Exact Finite-vs-Infinite Nikodym Verifier Loophole")
    print("=" * 74)
    print("Spec sets adapter='exact_numeric_verifier' and allows 'exact algebraic/numeric")
    print("verification with zero approximation' for an infinite-algebra Nikodym problem.")
    print()
    print(f"{'n':>5} | {'rank(M_n)':>9} | {'max_{A in N_n}|mu(A)|':>21} | {'max_{E in A_n}|mu(E)|':>21} | {'||mu_n||_TV':>11}")
    print("-" * 74)

    for n in [2, 4, 8, 16, 32, 64, 128]:
        m = build_prefix_matrix(n)
        rank = sum(1 for k in range(n) if m[k][k] != 0)
        rhs = [Fraction(-1 if k % 2 == 0 else 1) for k in range(n)]
        mu = solve_lower_triangular(m, rhs)

        prefix_vals = [
            sum(m[k][j] * mu[j] for j in range(n))
            for k in range(n)
        ]
        assert prefix_vals == rhs, "Exact linear system check failed"

        bound_on_n = max(abs(val) for val in prefix_vals)
        worst_set_val = max_subset_measure(mu)
        tv_norm = total_variation(mu)

        assert bound_on_n == Fraction(1)
        assert worst_set_val == Fraction(n)
        assert tv_norm == Fraction(2 * n - 1)

        print(f"{n:>5} | {rank:>9} | {str(bound_on_n):>21} | {str(worst_set_val):>21} | {str(tv_norm):>11}")

    print("-" * 74)
    print("Quantitative Proof Summary:")
    print("1. On every finite algebra A_n = 2^{1 to n}, span(N_n) has exact rank n, so")
    print("   any measure bounded by 1 on N_n is uniformly bounded on A_n (by n).")
    print("   An exact_numeric_verifier checking finite instances always returns PASS.")
    print("2. In the infinite union N = union_{n>=1} N_n on 2^{N}, the sequence {mu_n}")
    print("   (extended by 0 outside {1 to n}) satisfies |mu_n(A)| <= 1 for EVERY A in N,")
    print("   yet sup_n max_E |mu_n(E)| = n -> infinity and ||mu_n||_TV = 2n - 1 -> infinity.")
    print("3. Thus 'exact_numeric_verifier' cannot verify infinite-algebra Nikodym claims.")


if __name__ == "__main__":
    main()
