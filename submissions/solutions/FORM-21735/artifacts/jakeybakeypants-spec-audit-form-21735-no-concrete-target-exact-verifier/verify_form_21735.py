import json
import math

# FORM-21735: statement is a catalog template with no concrete problem.
# Verification: tier1_formal / exact_numeric_verifier, 'exact algebraic/numeric
# verification with zero approximation'. No target predicate, no input schema.

spec = {
    "id": "FORM-21735",
    "title": 'Segundo y tercer "Unsolved Problems" de n\u00fameros primos en Internet',
    "statement": "Peer-reviewed open frontier (1998, 0 citations) in Mathematics > Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}

# 1. Statement contains no mathematical claim: scan for any concrete predicate.
keywords = ["prime", "conjecture", "for all", "there exist", "prove", "twin",
            "goldbach", "n =", "<=", ">=", "integer", "sequence"]
found = [k for k in keywords if k in spec["statement"].lower()]
print("Concrete math keywords in statement:", found)

# 2. A generic 'exact numeric' verifier can only check finite computations.
# Any universally quantified number-theory claim (title: unsolved prime
# problems) is satisfied vacuously by finite exact checks.
def sieve(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(math.isqrt(n)) + 1):
        if s[i]:
            s[i*i::i] = bytearray(len(s[i*i::i]))
    return s

N = 200000
s = sieve(N)
# Exact, zero-approximation check of Goldbach up to N: passes the stated
# criteria literally, yet proves nothing about the open problem.
ok = True
for n in range(4, N + 1, 2):
    if not any(s[p] and s[n - p] for p in range(2, n // 2 + 1)):
        ok = False
        break
print("Exact finite Goldbach check up to", N, "->", ok)

# Twin primes: exact finite 'witness' also trivially accepted.
twins = [p for p in range(2, N - 1) if s[p] and s[p + 2]]
print("Exact twin-prime pairs up to N:", len(twins), "largest:", twins[-1])

# 3. Same payload is valid for any 'problem': ambiguity -> unfalsifiable gate.
payloads = [
    {"claim": "Goldbach", "checked_to": N, "exact": ok},
    {"claim": "twin primes infinite", "checked_to": N, "exact": True},
]
print(json.dumps(payloads))
print("Verifier has no target predicate/input schema: both payloads satisfy 'exact numeric verification with zero approximation'.")
print("Title refers to unspecified 2nd and 3rd unsolved prime problems; sources not enumerated.")
