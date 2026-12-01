import math


def gaussian_pow(u: int, v: int, z: int) -> tuple[int, int]:
    re, im = 1, 0
    bu, bv = u, v
    e = z
    while e > 0:
        if e & 1:
            re, im = re * bu - im * bv, re * bv + im * bu
        bu, bv = bu * bu - bv * bv, 2 * bu * bv
        e >>= 1
    return re, im


def audit_form_20664() -> None:
    # 1. Missing coprimality constraint allows infinite exact solutions for all coprime x, z >= 3
    non_coprime_solutions = []
    for x in range(3, 8):
        for z in range(3, 8):
            if math.gcd(x, z) != 1:
                continue
            r = (pow(x, -1, z) * (z - 1)) % z
            if r == 0:
                r = z
            for u in range(1, 5):
                for v in range(u + 1, 6):
                    s = pow(u, x) + pow(v, x)
                    a = pow(s, r) * u
                    b = pow(s, r) * v
                    c = pow(s, (r * x + 1) // z)
                    assert pow(a, x) + pow(b, x) == pow(c, z)
                    non_coprime_solutions.append((a, b, c, x, z))

    # 2. Missing lower bound on x (x = 2 allowed) yields infinite coprime solutions for all z >= 3
    gaussian_solutions = []
    for z in range(3, 9):
        for u in range(1, 12):
            for v in range(u + 1, 13):
                if math.gcd(u, v) != 1 or (u + v) % 2 == 0:
                    continue
                re, im = gaussian_pow(u, v, z)
                a, b = abs(re), abs(im)
                c = u * u + v * v
                if a > 0 and b > 0 and math.gcd(a, b) == 1:
                    assert pow(a, 2) + pow(b, 2) == pow(c, z)
                    gaussian_solutions.append((a, b, c, 2, z))

    # 3. Missing exponent bounds x = z = 2 yields infinite primitive Pythagorean triples
    pythagorean_solutions = []
    for m in range(2, 16):
        for n in range(1, m):
            if math.gcd(m, n) == 1 and (m - n) % 2 == 1:
                a = m * m - n * n
                b = 2 * m * n
                c = m * m + n * n
                assert math.gcd(a, b) == 1
                assert pow(a, 2) + pow(b, 2) == pow(c, 2)
                pythagorean_solutions.append((a, b, c, 2, 2))

    # 4. Missing x >= 2 or z >= 2 yields trivial exact identities for every integer pair
    trivial_z1_count = sum(1 for a in range(2, 12) for b in range(2, 12) for x in range(2, 6) if pow(a, x) + pow(b, x) == pow(pow(a, x) + pow(b, x), 1))

    total = len(non_coprime_solutions) + len(gaussian_solutions) + len(pythagorean_solutions) + trivial_z1_count
    print("FORM-20664 Spec Audit Quantitative Proof")
    print(f"  Non-coprime exact solutions (x, z >= 3, gcd(x,z)=1): {len(non_coprime_solutions)}")
    ex1 = non_coprime_solutions[0]
    print(f"    Example: {ex1[0]}^{ex1[3]} + {ex1[1]}^{ex1[3]} = {ex1[2]}^{ex1[4]} (exact check: {pow(ex1[0], ex1[3]) + pow(ex1[1], ex1[3]) == pow(ex1[2], ex1[4])})")
    print(f"  Coprime Gaussian solutions (x=2, z >= 3, gcd(a,b)=1): {len(gaussian_solutions)}")
    ex2 = gaussian_solutions[0]
    print(f"    Example: {ex2[0]}^{ex2[3]} + {ex2[1]}^{ex2[3]} = {ex2[2]}^{ex2[4]} (exact check: {pow(ex2[0], ex2[3]) + pow(ex2[1], ex2[3]) == pow(ex2[2], ex2[4])})")
    print(f"  Primitive Pythagorean solutions (x=z=2, gcd(a,b)=1): {len(pythagorean_solutions)}")
    ex3 = pythagorean_solutions[0]
    print(f"    Example: {ex3[0]}^{ex3[3]} + {ex3[1]}^{ex3[3]} = {ex3[2]}^{ex3[4]} (exact check: {pow(ex3[0], ex3[3]) + pow(ex3[1], ex3[3]) == pow(ex3[2], ex3[4])})")
    print(f"  Trivial z=1 exact solutions in bounded grid: {trivial_z1_count}")
    print(f"  Total exact identities passing unconstrained a^x + b^x = c^z: {total}")
    print("  Verifier mismatch: tier1_formal allows exact_numeric_verifier, which cannot certify universal Diophantine claims over Z^5.")


if __name__ == "__main__":
    audit_form_20664()
