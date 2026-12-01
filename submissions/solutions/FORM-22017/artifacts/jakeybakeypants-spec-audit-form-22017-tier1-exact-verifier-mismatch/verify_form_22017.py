import math
from fractions import Fraction


def build_liouville(n_max: int) -> list[int]:
    spf = list(range(n_max + 1))
    limit = math.isqrt(n_max)
    for i in range(2, limit + 1):
        if spf[i] == i:
            for j in range(i * i, n_max + 1, i):
                if spf[j] == j:
                    spf[j] = i
    lam = [0] * (n_max + 1)
    lam[1] = 1
    for n in range(2, n_max + 1):
        lam[n] = -lam[n // spf[n]]
    return lam


def exact_corr(seq: list[int], x: int, h1: int, h2: int) -> Fraction:
    total = sum(seq[n + h1] * seq[n + h2] for n in range(1, x + 1))
    return Fraction(total, x)


def exact_avg_chowla(seq: list[int], x: int, h_cap: int) -> Fraction:
    acc = Fraction(0, 1)
    for h1 in range(1, h_cap + 1):
        for h2 in range(1, h_cap + 1):
            acc += abs(exact_corr(seq, x, h1, h2))
    return acc / (h_cap * h_cap)


def main() -> None:
    x0 = 10000
    h_cap = 10
    x_tail = 200000
    lam = build_liouville(20050)

    print("=== FORM-22017 Spec Audit: Exact Numeric Verifier vs Asymptotic Conjecture ===")

    # 1. Unspecified diagonal shifts inflate averaged Chowla by >= 1/H
    a_h1 = exact_avg_chowla(lam, x0, 1)
    a_h10 = exact_avg_chowla(lam, x0, h_cap)
    print(f"[1] Diagonal floor: A_2(x={x0}, H=1) = {a_h1} (identically 1 for all x)")
    print(f"    A_2(x={x0}, H={h_cap}) = {float(a_h10):.6f} >= 1/H = {1.0 / h_cap:.6f}")
    assert a_h1 == Fraction(1, 1)
    assert a_h10 >= Fraction(1, h_cap)

    # 2. Finite exact evaluation of C_2(x; 0, 1) cannot certify lim_{x->inf} = 0
    print("[2] Finite exact two-point correlations C_2(x; 0, 1):")
    for x in (100, 500, 2000, 10000, 20000):
        c = exact_corr(lam, x, 0, 1)
        print(f"    x={x:5d}: C_2 = {c} ({float(c):+.6f})")

    # 3. Prefix-matching adversarial sequence fools any finite exact_numeric_verifier
    fake_lam = [0] * (x_tail + h_cap + 2)
    cutoff = x0 + h_cap
    for n in range(1, len(fake_lam)):
        fake_lam[n] = lam[n] if n <= cutoff else 1

    true_val_x0 = exact_avg_chowla(lam, x0, h_cap)
    fake_val_x0 = exact_avg_chowla(fake_lam, x0, h_cap)
    diff_x0 = abs(true_val_x0 - fake_val_x0)
    fake_val_tail = exact_avg_chowla(fake_lam, x_tail, h_cap)

    print(f"[3] Adversarial prefix-cloning attack (cutoff X0={x0}, H={h_cap}):")
    print(f"    True Liouville A_2(X0={x0}, H={h_cap}) = {float(true_val_x0):.8f}")
    print(f"    Rigged seq     A_2(X0={x0}, H={h_cap}) = {float(fake_val_x0):.8f}")
    print(f"    Exact rational difference at X0={x0}    = {diff_x0}")
    print(f"    Rigged seq     A_2(x={x_tail}, H={h_cap}) = {float(fake_val_tail):.8f} -> 1.0 as x -> inf")

    assert diff_x0 == Fraction(0, 1)
    assert fake_val_tail > Fraction(9, 10)
    print("PROOF COMPLETE: Finite exact_numeric_verifier cannot separate Chowla (lim=0) from rigged sequence (lim=1).")


if __name__ == "__main__":
    main()
