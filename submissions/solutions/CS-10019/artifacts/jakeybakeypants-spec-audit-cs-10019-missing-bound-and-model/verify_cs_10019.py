import math


def naive_dft_complex(a):
    n = len(a)
    adds = 0
    mults = 0
    out = []
    for k in range(n):
        acc = 0j
        for j in range(n):
            angle = -2.0 * math.pi * k * j / n
            w = complex(math.cos(angle), math.sin(angle))
            acc += a[j] * w
            mults += 1
            if j > 0:
                adds += 1
        out.append(acc)
    return out, adds, mults


def fft_complex(a):
    n = len(a)
    if n == 1:
        return [complex(a[0])], 0, 0
    even, adds_e, mults_e = fft_complex(a[0::2])
    odd, adds_o, mults_o = fft_complex(a[1::2])
    adds = adds_e + adds_o
    mults = mults_e + mults_o
    out = [0j] * n
    half = n // 2
    for k in range(half):
        angle = -2.0 * math.pi * k / n
        w = complex(math.cos(angle), math.sin(angle))
        t = w * odd[k]
        mults += 1
        out[k] = even[k] + t
        out[k + half] = even[k] - t
        adds += 2
    return out, adds, mults


def naive_ntt(a, p, omega):
    n = len(a)
    out = [0] * n
    for k in range(n):
        acc = 0
        w_k = pow(omega, k, p)
        w_kj = 1
        for j in range(n):
            acc = (acc + a[j] * w_kj) % p
            w_kj = (w_kj * w_k) % p
        out[k] = acc
    return out


def fast_ntt(a, p, omega):
    n = len(a)
    if n == 1:
        return [a[0] % p]
    omega_sq = (omega * omega) % p
    even = fast_ntt(a[0::2], p, omega_sq)
    odd = fast_ntt(a[1::2], p, omega_sq)
    out = [0] * n
    half = n // 2
    w = 1
    for k in range(half):
        t = (w * odd[k]) % p
        out[k] = (even[k] + t) % p
        out[k + half] = (even[k] - t) % p
        w = (w * omega) % p
    return out


def main():
    statement = "Can the fast Fourier transform be computed in time?"
    print("=== CS-10019 Specification Audit Proof ===")
    print(f"Catalog statement: {statement!r}")
    has_bound = any(tok in statement for tok in ["o(n", "O(n", "log n", "Omega"])
    print(f"Contains asymptotic time bound: {has_bound} (missing 'o(n log n)' stripped from Wikipedia)")
    print()

    p = 998244353  # 119 * 2^23 + 1
    g = 3
    print(f"{'n':>5} | {'DFT ops':>9} | {'FFT ops':>9} | {'Morgenstern LB':>14} | {'C float64 err':>14} | {'F_p NTT err':>11}")
    print("-" * 78)

    for n in (8, 32, 128, 512):
        a = [(i * 17 + 3) % 100 for i in range(n)]
        y_dft, d_adds, d_mults = naive_dft_complex(a)
        y_fft, f_adds, f_mults = fft_complex(a)
        c_err = max(abs(x - y) for x, y in zip(y_dft, y_fft))
        morgenstern_lb = 0.5 * n * math.log2(n)

        omega = pow(g, (p - 1) // n, p)
        assert pow(omega, n, p) == 1 and pow(omega, n // 2, p) == p - 1
        y_ntt_ref = naive_ntt(a, p, omega)
        y_ntt_fast = fast_ntt(a, p, omega)
        ntt_err = max(abs(x - y) for x, y in zip(y_ntt_ref, y_ntt_fast))

        print(
            f"{n:5d} | {d_adds + d_mults:9d} | {f_adds + f_mults:9d} | "
            f"{morgenstern_lb:14.1f} | {c_err:14.3e} | {ntt_err:11d}"
        )

    print()
    print("Summary of verified loopholes:")
    print("1. Stripped bound: Without 'o(n log n)', finite-time DFT & FFT trivially answer YES.")
    print("2. Missing model: Bounded-coeff linear circuits have an Omega(n log n) lower bound")
    print("   (Morgenstern 1973: >= 0.5 n log2 n ops), whereas general/RAM models remain open.")
    print("3. Verifier mismatch: IEEE-754 complex FFT has nonzero error (~1e-15..1e-13), violating")
    print("   'exact_numeric_verifier' zero-approximation, while finite checks cannot prove asymptotic bounds.")


if __name__ == "__main__":
    main()
