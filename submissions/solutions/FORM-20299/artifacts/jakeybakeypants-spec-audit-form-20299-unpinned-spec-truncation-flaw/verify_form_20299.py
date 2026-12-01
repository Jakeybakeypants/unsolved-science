from fractions import Fraction


def truncated_bergman_shift_commutator_diag(n_modes: int) -> list[Fraction]:
    """Exact diagonal of [P_N T_zbar P_N, P_N T_z P_N] in the monomial basis."""
    diag: list[Fraction] = []
    for n in range(n_modes):
        ba = Fraction(n + 1, n + 2) if n + 1 < n_modes else Fraction(0)
        ab = Fraction(n, n + 1) if n >= 1 else Fraction(0)
        diag.append(ba - ab)
    return diag


def infinite_commutator_diag(n_modes: int) -> list[Fraction]:
    """Exact leading n_modes diagonal entries of [T_zbar, T_z] on A^2(D)."""
    return [Fraction(1, (n + 1) * (n + 2)) for n in range(n_modes)]


def exact_product_diag(m_power: int, n_modes: int) -> list[Fraction]:
    """Exact leading n_modes diagonal entries of T_{z^M} T_{zbar^M} on A^2(D)."""
    diag: list[Fraction] = []
    for n in range(n_modes):
        if n < m_power:
            diag.append(Fraction(0))
        else:
            diag.append(Fraction(n - m_power + 1, n + 1))
    return diag


def main() -> None:
    print("FORM-20299 Spec Audit Quantitative Proof")
    print("=" * 60)

    true_norm = Fraction(1, 2)
    true_trace = Fraction(1, 1)
    print("\n1. Finite-truncation commutator artifacts [P_N T_zbar P_N, P_N T_z P_N]:")
    for n_modes in (2, 4, 8, 16, 64, 256):
        trunc_diag = truncated_bergman_shift_commutator_diag(n_modes)
        trunc_trace = sum(trunc_diag, Fraction(0))
        trunc_min = min(trunc_diag)
        trunc_norm = max(abs(x) for x in trunc_diag)
        expected_last = Fraction(-(n_modes - 1), n_modes)

        assert trunc_trace == Fraction(0)
        assert trunc_min == expected_last
        assert trunc_norm == (Fraction(1, 2) if n_modes == 2 else Fraction(n_modes - 1, n_modes))
        if n_modes >= 3:
            assert trunc_norm > true_norm

        inf_partial_trace = sum(infinite_commutator_diag(n_modes), Fraction(0))
        assert inf_partial_trace == Fraction(n_modes, n_modes + 1)

        print(
            f"  N={n_modes:3d}: tr_trunc={trunc_trace} (exact tr={true_trace}), "
            f"min_eig={trunc_min}, norm_trunc={trunc_norm} (exact norm={true_norm})"
        )

    print("\n2. Non-zero Toeplitz product T_{z^M} T_{zbar^M} vanishing on N x N cutoffs:")
    for cutoff in (4, 16, 64):
        m_power = cutoff
        leading = exact_product_diag(m_power, cutoff)
        assert all(val == Fraction(0) for val in leading)

        tail_entries = exact_product_diag(m_power, cutoff + 1000)
        tail_val = tail_entries[-1]
        assert tail_val == Fraction(1000, cutoff + 1000)
        assert tail_val > Fraction(9, 10)
        print(
            f"  Cutoff N={cutoff:2d}, M={m_power:2d}: max_entry(P_N T_{{z^M}} T_{{zbar^M}} P_N)=0, "
            f"but entry at n={cutoff + 999} is {tail_val} (exact ||T_{{z^M}} T_{{zbar^M}}|| = 1)"
        )

    print("\nConclusion: exact finite-N matrix verification cannot faithfully test")
    print("infinite-dimensional Bergman Toeplitz identities, traces, norms, or zero-product claims.")


if __name__ == "__main__":
    main()
